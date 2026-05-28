from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yaml
import sys
import os

# Make sure core/ is importable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.retrieval import load_chunks, build_index, retrieve
from core.profile_loader import load_profile, list_characters
from core.switcher import generate_handoff

# ── CONFIG ──
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

OLLAMA_URL    = os.environ.get("OLLAMA_URL", config["ollama_url"])
MODEL         = config["model"]
KNOWLEDGE_DIR = config["knowledge_dir"]
PROFILES_DIR  = config["profiles_dir"]
TOP_N         = config.get("retrieval_top_n", 2)

# ── KNOWLEDGE INDEX (built once on startup) ──
chunks = load_chunks(KNOWLEDGE_DIR)
vectorizer, matrix = build_index(chunks)

# ── APP ──
app = FastAPI(title="Crew Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── MODELS ──
class ChatRequest(BaseModel):
    character: str
    message: str
    history: list[dict] = []

class SwitchRequest(BaseModel):
    from_character: str
    history: list[dict] = []

# ── ROUTES ──

@app.get("/characters")
def get_characters():
    """Return all available character profiles for the UI roster."""
    characters = {}
    for char_id in list_characters(PROFILES_DIR):
        profile = load_profile(PROFILES_DIR, char_id)
        if not profile:
            continue
        meta = profile["meta"]
        characters[char_id] = {
            "name":         meta.get("name", char_id),
            "emoji":        meta.get("emoji", ""),
            "color":        meta.get("color", "white"),
            "triggerNames": meta.get("trigger_names", [char_id]),
            "greeting":     meta.get("greeting", f"Hi! I'm {meta.get('name', char_id)}!"),
            "farewell":     meta.get("farewell", "Bye!"),
        }
    return characters


@app.post("/chat")
async def chat(req: ChatRequest):
    """Send a message to a character. Returns the reply."""
    profile = load_profile(PROFILES_DIR, req.character)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Character '{req.character}' not found")

    # RAG — retrieve relevant knowledge
    results = retrieve(req.message, chunks, vectorizer, matrix, top_n=TOP_N)
    context = "\n\n".join(
        f"[{r['source']} — {r['title']}]\n{r['content']}" for r in results
    )

    system_prompt = profile["prompt"]
    if context:
        system_prompt += "\n\n## RELEVANT KNOWLEDGE\n" + context

    messages = [{"role": "system", "content": system_prompt}] + req.history

    import requests
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": messages, "stream": False},
            timeout=60
        )
        response.raise_for_status()
        reply = response.json()["message"]["content"].strip()
        return {"reply": reply}
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Ollama is not reachable")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/switch")
async def switch(req: SwitchRequest):
    """Generate a handoff summary from the current character before switching."""
    profile = load_profile(PROFILES_DIR, req.from_character)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Character '{req.from_character}' not found")

    summary = generate_handoff(
        req.history,
        profile["meta"].get("name", req.from_character),
        OLLAMA_URL,
        MODEL
    )
    return {"summary": summary}


@app.get("/health")
def health():
    return {"status": "ok"}