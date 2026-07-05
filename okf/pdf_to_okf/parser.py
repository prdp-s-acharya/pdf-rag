import sys
from pathlib import Path
from datetime import datetime, timezone

from .scanner import is_scanned_pdf, extract_text
from .okf_generator import generate_concept


BUNDLE_DIR_NAME = "okf_bundle"


def create_index(output_dir: Path, concept_files: list[Path]):
    index_path = output_dir / "index.md"
    lines = ["# Documents\n"]
    for cf in concept_files:
        name = cf.stem
        rel = cf.relative_to(output_dir)
        lines.append(f"* [{name}]({rel})\n")
    index_path.write_text("".join(lines), encoding="utf-8")


def create_log(output_dir: Path):
    log_path = output_dir / "log.md"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log_path.write_text(
        f"# Update Log\n\n## {now}\n* **Creation**: Generated OKF bundle from PDFs.\n",
        encoding="utf-8",
    )


def run(input_dir: str, output_dir: str | None = None):
    input_path = Path(input_dir)
    if not input_path.is_dir():
        print(f"Error: '{input_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    pdf_files = sorted(input_path.glob("*.pdf"))
    if not pdf_files:
        print("No PDF files found.", file=sys.stderr)
        sys.exit(1)

    if output_dir:
        output_path = Path(output_dir)
        if not output_path.is_absolute():
            output_path = Path.cwd() / output_path
    else:
        output_path = input_path / BUNDLE_DIR_NAME
    try:
        output_path.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        print(f"Error: Permission denied creating output directory '{output_path}'. Choose a writable path.", file=sys.stderr)
        sys.exit(1)

    concept_files = []
    warnings = []

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")

        if is_scanned_pdf(str(pdf_path)):
            warnings.append(pdf_path.name)
            continue

        text = extract_text(str(pdf_path))
        if not text.strip():
            warnings.append(pdf_path.name)
            continue

        out = generate_concept(pdf_path, text, output_path)
        concept_files.append(out)
        print(f"  -> Generated: {out.relative_to(output_path)}")

    if concept_files:
        create_index(output_path, concept_files)
        create_log(output_path)
        print(f"\nOKF bundle created at: {output_path}")

    if warnings:
        print("\nWARNING: The following PDFs appear to be scanned/image-only and were skipped:")
        for w in warnings:
            print(f"  - {w}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python -m {__package__} <path-to-folder-with-pdfs> [output-directory]", file=sys.stderr)
        sys.exit(1)
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
