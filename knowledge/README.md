# knowledge

`knowledge/` holds reference documents used for retrieval-augmented responses.

Purpose:
- provide factual context to the chat assistant
- support answers about the project domain and characters
- improve consistency when persona profiles need external information

Usage:
- Each file is a markdown document containing facts or topic notes.
- `core/retrieval.py` reads these files and builds a vector index.
- The top matching documents are injected into prompts as context.

Guidelines:
- Keep each file focused on one subject.
- Prefer plain text or markdown with short, factual sections.
- Avoid private or environment-specific secrets in these files.
