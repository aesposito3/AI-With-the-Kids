import requests
from rich.console import Console
from core.retrieval import retrieve


def build_payload(model, system_prompt, history, context):
    """Assemble the Ollama API payload."""
    full_system = system_prompt
    if context:
        full_system += "\n\n## RELEVANT KNOWLEDGE\n" + context
    return {
        "model": model,
        "messages": [{"role": "system", "content": full_system}] + history,
        "stream": False,
    }


def send_message(payload, ollama_url, console, character_name, color):
    """
    Post a payload to Ollama and return the reply string.
    Handles connection errors gracefully with character-flavored messages.
    Returns None on failure.
    """
    try:
        with console.status(
            f"[bold {color}]{character_name} is thinking...[/bold {color}]",
            spinner="dots",
        ):
            response = requests.post(ollama_url, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"].strip()
    except requests.exceptions.ConnectionError:
        console.print(f"[red]({character_name}'s brain is napping... is Ollama running?)[/red]")
    except requests.exceptions.Timeout:
        console.print(f"[red]({character_name} is thinking really hard... try again!)[/red]")
    except Exception as e:
        console.print(f"[red](Uh oh, something broke: {e})[/red]")
    return None


def run_turn(
    user_input,
    history,
    profile,
    chunks,
    vectorizer,
    matrix,
    ollama_url,
    model,
    top_n,
    console,
):
    """
    Run a single conversation turn.
    Retrieves relevant knowledge, builds payload, sends to Ollama,
    prints the reply, and appends both sides to history.
    Returns the reply string or None on failure.
    """
    meta = profile["meta"]
    name = meta.get("name", "Character")
    color = meta.get("color", "white")

    # Retrieve relevant knowledge chunks
    results = retrieve(user_input, chunks, vectorizer, matrix, top_n=top_n)
    context = "\n\n".join(
        f"[{r['source']} — {r['title']}]\n{r['content']}" for r in results
    )

    history.append({"role": "user", "content": user_input})

    payload = build_payload(model, profile["prompt"], history, context)
    reply = send_message(payload, ollama_url, console, name, color)

    if reply:
        console.print(f"[bold {color}]{name}:[/bold {color}] {reply}\n")
        history.append({"role": "assistant", "content": reply})

    return reply
