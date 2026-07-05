#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <path-to-folder-with-pdfs> [output-directory]"
    exit 1
fi

INPUT_DIR="$1"
OUTPUT_DIR="${2:-}"

if [ ! -d "$INPUT_DIR" ]; then
    echo "Error: '$INPUT_DIR' is not a directory."
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ ! -d "$SCRIPT_DIR/pdf_to_okf" ]; then
    echo "Error: python package 'pdf_to_okf' not found alongside run.sh"
    exit 1
fi

VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

pip install -q -r "$SCRIPT_DIR/requirements.txt"

export PYTHONPATH="$SCRIPT_DIR${PYTHONPATH:+:$PYTHONPATH}"
python3 -m pdf_to_okf.parser "$INPUT_DIR" ${OUTPUT_DIR:+"$OUTPUT_DIR"}
