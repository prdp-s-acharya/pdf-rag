# PDF retrieval-Augmented Generation (RAG) System

This repository contains two parallel implementations of a Document-based Retrieval-Augmented Generation (RAG) pipeline to query PDF documents:
1. **Google Gemini Pipeline** (`gemini/`)
2. **OpenAI Pipeline** (`openai/`)

---

## 🛠️ Step-by-Step Setup Guide

Follow these instructions to set up your local development environment and run the pipelines.

### 1. Create a Python Virtual Environment
It is highly recommended to use a virtual environment (`.venv`) to isolate your dependencies.

**On Linux / macOS:**
```bash
python3 -m venv .venv
```

**On Windows:**
```cmd
python -m venv .venv
```

---

### 2. Activate the Virtual Environment
Before installing packages or running scripts, you must activate the environment.

**On Linux / macOS:**
```bash
source .venv/bin/activate
```

**On Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**On Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

*(You will know it is active when you see `(.venv)` prepended to your command prompt.)*

---

### 3. Install Dependencies from `requirements.txt`
With the virtual environment active, run the following command to install all required libraries:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### 4. Set Up your Environment Variables (`.env`)
Create a file named `.env` in the root directory of this project:

```bash
touch .env
```

Open the `.env` file in your text editor and add your API keys:

```ini
# Google Gemini API Key (Required for the Gemini pipeline)
GEMINI_API_KEY="your-gemini-api-key-here"

# OpenAI API Key (Required for the OpenAI pipeline)
OPENAI_API_KEY="your-openai-api-key-here"
```

> [!WARNING]
> Keep your API keys private. Never commit the `.env` file to version control. The `.gitignore` in this repository is already configured to exclude it.

---

## 🚀 Running the Pipelines

Both pipelines require an **Ingestion** step (to parse the PDF, split it into chunks, embed it, and store it in a vector database) and a **RAG** step (to query the database interactively).

### Option A: Google Gemini Pipeline

The Gemini pipeline is configured to look for the PDF at `../data/cv.pdf` relative to the `gemini` directory.

1. **Ingest your PDF Document:**
   Navigate into the `gemini` folder and run `ingest.py`:
   ```bash
   cd gemini
   python ingest.py
   ```
   *This creates a local database directory under `gemini/chroma_db`.*

2. **Run the Interactive RAG Session:**
   ```bash
   python rag.py
   ```
   Now you can type questions about the document directly in your terminal. Type `exit` to quit.

---

### Option B: OpenAI Pipeline

The OpenAI pipeline is configured to look for the PDF file in its current working directory as `cv.pdf`.

1. **Prepare the PDF Document:**
   Copy the PDF document you want to index (e.g., `data/cv.pdf`) into the `openai/` folder:
   ```bash
   cp data/cv.pdf openai/cv.pdf
   ```

2. **Ingest your PDF Document:**
   Navigate into the `openai` folder and run `ingest.py`:
   ```bash
   cd openai
   python ingest.py
   ```
   *This creates a local database directory under `openai/chroma_db_openai`.*

3. **Run the Interactive RAG Session:**
   ```bash
   python rag.py
   ```
   Type your questions about the document in the interactive prompt. Type `exit` to quit.

---

## 📁 Project Structure

```text
├── data/
│   └── cv.pdf                  # Sample PDF document
├── gemini/
│   ├── ingest.py               # Gemini Document ingestion script
│   └── rag.py                  # Gemini Interactive querying CLI
├── openai/
│   ├── ingest.py               # OpenAI Document ingestion script
│   └── rag.py                  # OpenAI Interactive querying CLI
├── .env                        # Local secret configurations (Ignored by Git)
├── .gitignore                  # Git ignored files configuration
├── requirements.txt            # Package dependencies manifest
└── README.md                   # Setup and execution guide (this file)
```
