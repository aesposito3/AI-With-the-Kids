from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import os, requests
from rich.console import Console
from rich.spinner import Spinner
from rich import print as rprint
# ── CONFIG ──────────────────────────────────────────────────────────────────
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL      = "gemma3:4b"   # update if your exact model name differs
with open("brother_profile.md", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read().strip()



def parse_chunks(content, filename):
    """
    Parses raw chunk data into a format suitable for the system prompt.
    Each chunk is expected to have a 'title' and 'content'.
    Returns a list of dictionaries, where each dictionary represents a parsed chunk.
    """
    sections = content.split("## ")
    parsed = []
    for section in sections[1:]: 
        lines = section.split("\n", 1)  # split into max 2 pieces
        title = lines[0].strip()        # first line is the heading
        body = lines[1].strip() if len(lines) > 1 else ""  # rest is content
        parsed.append({"title": title, "content": body, "source": filename})
    return parsed

def load_chunks(knowledge_dir):
    """
    Loads knowledge chunks from the specified directory. Each file is expected to contain multiple chunks.
    Returns list of chunks, where each chunk is a dictionary with 'title' and 'content' keys.
    """
    chunks = []
    for filename in os.listdir(knowledge_dir):
        if filename.endswith(".md"):
            file_path = os.path.join(knowledge_dir, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                chunks.extend(parse_chunks(content, filename))
    return chunks


def retrieve(query, chunks, vectorizer, matrix, top_n=2):
 
    query_vec = vectorizer.transform([query])         # shape: (1, vocab_size)
    
    scores = cosine_similarity(query_vec, matrix)[0] # score per chunk
    top_indices = np.argsort(scores)[::-1][:top_n]   # top_n sorted by score
    
    return [chunks[i] for i in top_indices]

# ── CHAT LOOP ────────────────────────────────────────────────────────────────
def chat():
    history = []
    console = Console()
    chunks = load_chunks("knowledge")
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform([c["title"] + " " + c["content"] for c in chunks])
    print("\n⚽  Hey! I'm Brother!  ⚽")
    print("Type anything to talk to me. Type 'bye' to quit.\n")
    print("-" * 45)

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("bye", "quit", "exit"):
            print("\nBrother: NOOOOO don't go!! ...okay fine. BYE BYE! ⚽💙\n")
            break

        history.append({"role": "user", "content": user_input})
        results = retrieve(user_input, chunks,vectorizer, matrix)
        context = "\n\n".join(f"[{r['source']} — {r['title']}]\n{r['content']}" for r in results)


        payload = {
            "model": MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT + "\n\n## RELEVANT KNOWLEDGE\n" + context}] + history,
            "stream": False
        }

        try:
            with console.status("[bold green]Brother is thinking...[/bold green]", spinner="dots"):
                response = requests.post(OLLAMA_URL, json=payload, timeout=60)
                response.raise_for_status()
                data = response.json()
                reply = data["message"]["content"].strip()
            console.print(f"[bold yellow]Brother:[/bold yellow] {reply}\n")
            history.append({"role": "assistant", "content": reply})
        except requests.exceptions.ConnectionError:
            console.print("[red](Brother's brain is napping... is Ollama running?)[/red]")
        except requests.exceptions.Timeout:
            console.print("[red](Brother is thinking really hard... try again!)[/red]")
        except Exception as e:
            console.print(f"[red](Uh oh, something broke: {e})[/red]")


if __name__ == "__main__":
    chat()