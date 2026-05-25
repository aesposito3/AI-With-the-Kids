# core

`core/` contains the application logic for the chat CLI.

This package ties together persona profiles, knowledge retrieval, intent detection, and single-turn conversation flow.

Files:
- `chat.py` - builds and sends a single chat turn to Ollama, including retrieval context.
- `profile_loader.py` - loads character profile files from `profiles/`.
- `retrieval.py` - reads `knowledge/`, builds a vector index, and returns top-matching docs.
- `switcher.py` - detects user requests to switch characters and generates handoff summaries.

How it is used:
- `main.py` imports `core/` and runs each conversation session.
- The main loop loads shared knowledge once and then starts persona sessions.
