# Agent Guide: pdf_to_okf

This document provides operational context, architectural details, and development conventions for AI agents and developers working on the `okf` project.

---

## 1. Project Overview

The `pdf_to_okf` project converts PDF documents and Excel workbooks into an **Open Knowledge Format (OKF)** bundle. It extracts text and structural elements as Markdown (using `pymupdf4llm` for PDFs and `openpyxl` + `tabulate` for Excel spreadsheets), wraps each document in structured YAML frontmatter, and generates index and audit log files to enable easy integration with Retrieval-Augmented Generation (RAG) pipelines and LLM knowledge graphs.

### Key Capabilities
- **Batch Processing**: Scans a target directory for all supported document files (`.pdf`, `.xlsx`, `.xlsm`, `.xltx`).
- **Ingestion Guardrail**: Automatically detects if a document has already been ingested into the output directory (`concepts/<name>.md`). Skips extraction and processing for existing files to save compute and time, with an optional `--force` flag to re-process.
- **Scanned PDF Detection**: Identifies image-only or scanned PDFs with insufficient extractable text (< 50 characters) and flags them with warnings.
- **Empty Excel Detection**: Identifies workbooks with empty sheets or no tabular data and flags them with warnings.
- **Markdown Conversion**:
  - PDFs: Retains document hierarchy, tables, and formatting via `pymupdf4llm`.
  - Excel: Converts each sheet into a GitHub-flavored Markdown table with formula evaluation (`data_only=True`) and character escaping.
- **OKF Bundling**: Standardizes documents into concept markdown files with frontmatter, incremental index cataloging, and update logging.

---

## 2. Directory & File Structure

```
okf/
├── agent.md                  # This agent documentation file
├── requirements.txt          # Python dependencies (pymupdf4llm, openpyxl, tabulate)
├── run.sh                    # Automated setup and execution shell script (Linux / macOS)
├── run.bat                   # Automated setup and execution batch script (Windows)
├── pdf_to_okf/               # Core Python package
│   ├── __init__.py           # Package marker
│   ├── parser.py             # CLI entry point, guardrail, batch pipeline, index/log generators
│   ├── scanner.py            # PDF text extraction and scan/OCR detection
│   ├── excel_scanner.py      # Excel workbook extraction and table formatting
│   └── okf_generator.py      # Filename sanitization, YAML frontmatter, concept generation
└── output/                   # Default/example output directory for OKF bundles
    ├── index.md              # Document index with links to concepts
    ├── log.md                # Bundle creation and update audit log
    └── concepts/             # Generated concept markdown files
        └── <document_name>.md
```

---

## 3. Component Details

### `pdf_to_okf/parser.py`
- **Role**: Primary orchestrator, CLI entry point, and guardrail enforcement.
- **Key Functions**:
  - `run(input_dir: str, output_dir: str | None = None, force: bool = False)`:
    - Validates input directory and gathers supported documents (`.pdf`, `.xlsx`, `.xlsm`, `.xltx`).
    - **Guardrail Check**: Checks if `<output_path>/concepts/<sanitized_name>.md` already exists. If present and `force=False`, skips parsing and marks as skipped.
    - Routes unskipped files to their respective extractors (`scanner.py` for PDFs, `excel_scanner.py` for Excel).
    - Writes new concept files, rebuilds index, and records updates in the log.
  - `create_index(output_dir: Path)`: Scans all `.md` files present in `<output_dir>/concepts/` and generates `index.md`, ensuring all documents (both existing and newly added) are indexed.
  - `record_log(output_dir: Path, new_count: int, skipped_count: int)`: Creates `log.md` on initial run or appends update logs on subsequent incremental runs.
  - `main()`: Uses `argparse` to handle CLI arguments (`input_dir`, optional `output_dir`, and `-f`/`--force` flag).
- **Default Output**: If `output_dir` is not provided, defaults to `<input_dir>/okf_bundle`.

### `pdf_to_okf/scanner.py`
- **Role**: PDF text extraction and heuristics.
- **Key Functions**:
  - `extract_text(pdf_path: str) -> str`: Converts PDF content to markdown using `pymupdf4llm.to_markdown(..., show_progress=False)`.
  - `is_scanned_pdf(pdf_path: str) -> bool`: Returns `True` if extracted markdown length is less than 50 characters.

### `pdf_to_okf/excel_scanner.py`
- **Role**: Excel spreadsheet extraction and markdown table formatting.
- **Key Functions**:
  - `extract_excel(excel_path: str | Path) -> str`: Opens the workbook with `data_only=True` (reading evaluated formula results) and converts each non-empty worksheet into a GitHub-flavored Markdown table.
  - `is_empty_excel(excel_path: str | Path) -> bool`: Returns `True` if no extractable tabular data is found across all sheets.

### `pdf_to_okf/okf_generator.py`
- **Role**: Standardized OKF concept document generation.
- **Key Functions**:
  - `sanitize_name(name: str) -> str`: Replaces spaces with underscores, strips non-alphanumeric characters (preserving `_` and `-`), and converts to lowercase.
  - `generate_concept(doc_path: Path, text: str, output_dir: Path, tags: list[str] | None = None) -> Path`: Writes `<output_dir>/concepts/<sanitized_name>.md` with YAML frontmatter and markdown body. Automatically assigns `tags: [pdf]` for PDFs and `tags: [excel]` for Excel spreadsheets.

---

## 4. Open Knowledge Format (OKF) Specification

Each generated bundle adheres to the following layout and metadata structure:

### Bundle Structure
```
<output_bundle>/
├── index.md
├── log.md
└── concepts/
    └── <sanitized_filename>.md
```

### Concept File Schema (`concepts/<name>.md`)
```markdown
---
type: Document
title: <Original Document Stem>
description: <First 120 characters of extracted text, single line...>
resource: file://<Absolute path to original document>
tags: [pdf] # or [excel]
timestamp: <ISO 8601 UTC timestamp, e.g., 2026-09-14T12:00:00Z>
---

# Content

Extracted from: [<Original Document Name>](file://<Absolute path to original document>)

---

<Extracted Markdown Text from PDF or Excel>
```

### Index File Schema (`index.md`)
```markdown
# Documents
* [<concept_name>](concepts/<concept_name>.md)
```

### Log File Schema (`log.md`)
```markdown
# Update Log

## YYYY-MM-DD
* **Creation**: Generated OKF bundle from documents (N ingested).
* **Update**: Ingested N new document(s) (M skipped - already ingested).
```

---

## 5. Setup & Execution

### Prerequisites
- Python 3.10+
- Linux / macOS / Windows / WSL

### Automated Execution

**On Linux / macOS:**
```bash
./run.sh <path-to-folder-with-documents> [output-directory] [--force]
```

**On Windows:**
```cmd
run.bat <path-to-folder-with-documents> [output-directory] [--force]
```

### Manual Execution
```bash
# 1. Activate virtual environment
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run parser module
export PYTHONPATH=".:$PYTHONPATH"

# Normal execution (skips already ingested files):
python3 -m pdf_to_okf.parser <path-to-folder-with-documents> [output-directory]

# Force re-ingestion of all files:
python3 -m pdf_to_okf.parser <path-to-folder-with-documents> [output-directory] --force
```

---

## 6. Development & Agent Conventions

When modifying or extending this codebase, adhere to the following principles:

1. **Ingestion Guardrails**:
   - Always verify if a concept file already exists prior to running expensive document extractors, unless overridden with `force=True`.
   - Ensure `create_index` indexes the full set of concepts currently in `<output_dir>/concepts/`, preserving previously ingested documents.
2. **Maintain Minimal Dependencies**:
   - The core extraction relies on `pymupdf4llm`, `openpyxl`, and `tabulate`. Avoid introducing heavyweight dependencies unless necessary.
3. **Type Annotations**:
   - Use standard Python type hinting (e.g., `str | None`, `Path`, `list[Path]`, `bool`).
4. **Preserve Frontmatter Schema**:
   - Any modifications to `generate_concept` must maintain valid YAML frontmatter delimiters (`---`) and preserve the core fields (`type`, `title`, `description`, `resource`, `tags`, `timestamp`).
5. **Handling Unreadable/Scanned Documents**:
   - Scanned PDFs and empty spreadsheets are flagged with distinct warnings and skipped so bundles contain only valid, searchable knowledge.
6. **Path Resilience**:
   - Always resolve paths safely with `pathlib.Path` and handle relative/absolute path conversions properly.
