# Python Project with Virtual Environment

A Python application using venv for dependency management with the `requests` library.

## Project Structure

```
.
├── venv/              # Virtual environment (created with python -m venv)
├── main.py            # Main application file
├── requirements.txt   # Project dependencies
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip package manager

### 1. Clone or Navigate to Project Directory
```bash
cd /path/to/Brother
```

### 2. Create Virtual Environment
```bash
python -m venv venv
```

### 3. Activate Virtual Environment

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

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Application
```bash
python main.py
```

## Dependencies

- **requests** (2.31.0) - HTTP library for Python

All dependencies are listed in `requirements.txt`.

## Development

To add new dependencies:
1. Install the package: `pip install package_name`
2. Update requirements.txt: `pip freeze > requirements.txt`
3. Commit the changes

## Deactivating Virtual Environment

```bash
deactivate
```

## Notes

- The `venv/` directory is ignored in git to keep the repository lightweight
- Each developer should create their own virtual environment
- Always activate the virtual environment before running or developing

