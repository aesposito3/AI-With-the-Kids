import re
import requests
from core.profile_loader import find_character_by_trigger

# Patterns that suggest the user wants to switch characters
SWITCH_PATTERNS = [
    r"^/switch\s+(\w+)",                          # /switch name
    r"\bcan i (?:talk|speak) to (\w+)\b",
    r"\bi want to (?:talk|speak) to (\w+)\b",
    r"\blet me (?:talk|speak) to (\w+)\b",
    r"\bget (\w+)\b",
    r"\bcall (\w+)\b",
    r"\bwhere(?:'s| is) (\w+)\b",
]


def detect_switch(text, profiles_dir):
    """
    Check if the user is requesting a character switch.
    Returns the target character name string if detected, else None.
    Checks explicit /switch command first, then natural language patterns,
    then falls back to trigger_names in profiles.
    """
    text_stripped = text.strip()

    # 1. Hard command: /switch name
    cmd_match = re.match(r"^/switch\s+(\w+)", text_stripped, re.IGNORECASE)
    if cmd_match:
        return cmd_match.group(1).lower()

    # 2. Natural language patterns
    for pattern in SWITCH_PATTERNS[1:]:
        match = re.search(pattern, text_stripped, re.IGNORECASE)
        if match:
            candidate = match.group(1).lower()
            # Verify a profile exists for this name
            char = find_character_by_trigger(profiles_dir, candidate)
            if char:
                return char

    # 3. Fallback: any trigger_name appears anywhere in the message
    # Only fires if the message is short (likely a direct request, not casual mention)
    if len(text_stripped.split()) <= 8:
        char = find_character_by_trigger(profiles_dir, text_stripped)
        if char:
            return char

    return None


def generate_handoff(history, current_character, ollama_url, model):
    """
    Ask the current character to produce a 1-sentence handoff summary
    of the conversation so far, to pass to the next character.
    Returns a summary string, or empty string if history is too short.
    """
    if len(history) < 2:
        return ""

    recent = history[-6:]  # last 3 turns max
    convo_text = "\n".join(
        f"{m['role'].capitalize()}: {m['content']}" for m in recent
    )

    prompt = (
        f"You are {current_character}. In one short sentence, summarize "
        f"what was just happening in this conversation so another character "
        f"can pick up smoothly. Be warm and brief.\n\n{convo_text}"
    )

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    try:
        response = requests.post(ollama_url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except Exception:
        return ""
