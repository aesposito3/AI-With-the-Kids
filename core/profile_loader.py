import os
import yaml


def load_profile(profiles_dir, character_name):
    """
    Load a character profile by name.
    Returns a dict with:
      - meta: parsed YAML front matter (name, trigger_names, emoji, etc.)
      - prompt: the markdown body used as the system prompt
    Returns None if no matching profile is found.
    """
    filename = f"{character_name.lower()}.md"
    file_path = os.path.join(profiles_dir, filename)

    if not os.path.exists(file_path):
        return None

    with open(file_path, "r", encoding="utf-8") as f:
        raw = f.read().strip()

    # Parse YAML front matter between --- markers
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            meta = yaml.safe_load(parts[1])
            prompt = parts[2].strip()
            return {"meta": meta, "prompt": prompt}

    # No front matter — treat the whole file as the prompt
    return {"meta": {"name": character_name}, "prompt": raw}


def list_characters(profiles_dir):
    """Return a list of available character names (from filenames)."""
    names = []
    for filename in os.listdir(profiles_dir):
        if filename.endswith(".md"):
            names.append(filename[:-3])  # strip .md
    return names


def find_character_by_trigger(profiles_dir, text):
    """
    Scan all profiles and return the first character whose trigger_names
    appear in the given text. Returns the character name string or None.
    """
    text_lower = text.lower()
    for filename in os.listdir(profiles_dir):
        if not filename.endswith(".md"):
            continue
        char_name = filename[:-3]
        profile = load_profile(profiles_dir, char_name)
        if not profile:
            continue
        triggers = profile["meta"].get("trigger_names", [char_name])
        for trigger in triggers:
            if trigger.lower() in text_lower:
                return char_name
    return None
