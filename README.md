# Brother

A Python CLI chatbot that runs persona-driven conversations using Ollama and local retrieval.

The app loads character profiles from `profiles/`, knowledge documents from `knowledge/`, and a model endpoint from `config.yaml`.

## Quick Start

### Prerequisites
- Python 3.8 or higher
- A working Ollama API endpoint (default: `http://localhost:11434/api/chat`)

### 1. Create a Virtual Environment
```bash
python -m venv venv
```

### 2. Activate the Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Chat Application
```bash
python main.py
```

## Usage

- Type any message to talk with the active character.
- Use `bye`, `quit`, or `exit` to end the session.
- To switch personas, say something like `I want to talk to brother`.
- Character profiles are loaded from `profiles/`, and knowledge context is loaded from `knowledge/`.

## Project Layout

```
.
├── main.py            # application entrypoint and session loop
├── config.yaml        # Ollama endpoint, model, and folder settings
├── requirements.txt   # Python dependencies
├── core/              # application logic (chat, retrieval, switching)
│   ├── chat.py
│   ├── profile_loader.py
│   ├── retrieval.py
│   └── switcher.py
├── knowledge/         # retrieval documents used to augment responses
├── profiles/          # persona definitions for available characters
└── README.md
```

## OpenSpec Notes

`openspec/config.yaml` contains repository context used by OpenSpec for generating proposals and specs. It is not required to run the chatbot, but it documents the project intent for change artifacts.

## Development Notes

- Keep `venv/` out of source control.
- Add new personas by creating files in `profiles/`.
- Add or update factual context in `knowledge/`.
- Update `requirements.txt` after installing new packages.

