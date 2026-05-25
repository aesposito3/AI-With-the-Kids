import yaml
import sys
import os
from rich.console import Console

from core.retrieval import load_chunks, build_index
from core.profile_loader import load_profile, list_characters
from core.switcher import detect_switch, generate_handoff
from core.chat import run_turn

# ── LOAD CONFIG ──────────────────────────────────────────────────────────────
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

OLLAMA_URL   = config["ollama_url"]
MODEL        = config["model"]
KNOWLEDGE_DIR = config["knowledge_dir"]
PROFILES_DIR  = config["profiles_dir"]
DEFAULT_CHAR  = config["default_character"]
TOP_N         = config.get("retrieval_top_n", 2)

# ── BOOT ─────────────────────────────────────────────────────────────────────
console = Console()

# Load shared knowledge once — all characters use this
chunks = load_chunks(KNOWLEDGE_DIR)
vectorizer, matrix = build_index(chunks)


def start_session(character_name, handoff_summary=""):
    """
    Run a full conversation session with one character.
    Returns when the user quits or requests a switch.
    Returns: ("switch", target_name) or ("quit", None)
    """
    profile = load_profile(PROFILES_DIR, character_name)
    if not profile:
        console.print(f"[red]No profile found for '{character_name}'. Available: {list_characters(PROFILES_DIR)}[/red]")
        return ("quit", None)

    meta    = profile["meta"]
    name    = meta.get("name", character_name)
    emoji   = meta.get("emoji", "")
    color   = meta.get("color", "white")
    greeting = meta.get("greeting", f"Hi! I'm {name}!")
    farewell = meta.get("farewell", f"Bye! 👋")

    history = []

    # Inject handoff context if switching from another character
    if handoff_summary:
        handoff_note = (
            f"[Handoff from previous character: {handoff_summary} "
            f"Pick up naturally — be warm and welcoming.]"
        )
        profile = {
            "meta": profile["meta"],
            "prompt": profile["prompt"] + "\n\n## HANDOFF CONTEXT\n" + handoff_note,
        }

    console.print(f"\n[bold {color}]{emoji}  {greeting}  {emoji}[/bold {color}]")
    console.print(f"[dim]Type 'bye' to quit. Say 'I want to talk to [name]' to switch characters.[/dim]")
    available = list_characters(PROFILES_DIR)
    console.print(f"[dim]Characters available: {', '.join(available)}[/dim]\n")
    console.print("-" * 45)

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print(f"\n[bold {color}]{name}:[/bold {color}] {farewell}\n")
            return ("quit", None)

        if not user_input:
            continue

        if user_input.lower() in ("bye", "quit", "exit"):
            console.print(f"\n[bold {color}]{name}:[/bold {color}] {farewell}\n")
            return ("quit", None)

        # Check for character switch intent
        target = detect_switch(user_input, PROFILES_DIR)
        if target and target != character_name.lower():
            console.print(f"\n[dim]Switching to {target}...[/dim]")
            summary = generate_handoff(history, name, OLLAMA_URL, MODEL)
            return ("switch", target, summary)

        # Normal conversation turn
        run_turn(
            user_input=user_input,
            history=history,
            profile=profile,
            chunks=chunks,
            vectorizer=vectorizer,
            matrix=matrix,
            ollama_url=OLLAMA_URL,
            model=MODEL,
            top_n=TOP_N,
            console=console,
        )


# ── MAIN LOOP ────────────────────────────────────────────────────────────────
def main():
    current_character = DEFAULT_CHAR
    handoff = ""

    while True:
        result = start_session(current_character, handoff_summary=handoff)

        if result[0] == "quit":
            break
        elif result[0] == "switch":
            _, current_character, handoff = result


if __name__ == "__main__":
    main()
