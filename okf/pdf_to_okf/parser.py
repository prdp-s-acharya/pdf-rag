import argparse
import sys
from pathlib import Path
from datetime import datetime, timezone

from .scanner import is_scanned_pdf, extract_text
from .excel_scanner import extract_excel
from .okf_generator import generate_concept, sanitize_name


BUNDLE_DIR_NAME = "okf_bundle"
SUPPORTED_EXTENSIONS = {".pdf", ".xlsx", ".xlsm", ".xltx"}


def create_index(output_dir: Path):
    concept_dir = output_dir / "concepts"
    if not concept_dir.is_dir():
        return
    concept_files = sorted(concept_dir.glob("*.md"))
    if not concept_files:
        return
    index_path = output_dir / "index.md"
    lines = ["# Documents\n"]
    for cf in concept_files:
        name = cf.stem
        rel = cf.relative_to(output_dir)
        lines.append(f"* [{name}]({rel})\n")
    index_path.write_text("".join(lines), encoding="utf-8")


def record_log(output_dir: Path, new_count: int, skipped_count: int = 0):
    log_path = output_dir / "log.md"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if not log_path.exists():
        entry = f"# Update Log\n\n## {now}\n* **Creation**: Generated OKF bundle from documents ({new_count} ingested).\n"
        log_path.write_text(entry, encoding="utf-8")
    elif new_count > 0:
        existing = log_path.read_text(encoding="utf-8")
        entry = f"* **Update**: Ingested {new_count} new document(s)"
        if skipped_count > 0:
            entry += f" ({skipped_count} skipped - already ingested)"
        entry += ".\n"

        if f"## {now}" in existing:
            idx = existing.find(f"## {now}\n") + len(f"## {now}\n")
            updated = existing[:idx] + entry + existing[idx:]
        else:
            updated = existing.rstrip() + f"\n\n## {now}\n" + entry
        log_path.write_text(updated, encoding="utf-8")


def run(input_dir: str, output_dir: str | None = None, force: bool = False):
    input_path = Path(input_dir)
    if not input_path.is_dir():
        print(f"Error: '{input_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    doc_files = sorted(
        [p for p in input_path.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]
    )
    if not doc_files:
        print("No supported documents (PDF, Excel) found.", file=sys.stderr)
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
    skipped_existing = []
    scanned_pdf_warnings = []
    empty_excel_warnings = []
    error_warnings = []

    for doc_path in doc_files:
        ext = doc_path.suffix.lower()
        name = sanitize_name(doc_path.stem)
        target_concept = output_path / "concepts" / f"{name}.md"

        print(f"Processing: {doc_path.name}")

        # Guardrail: check if document has already been ingested into output
        if target_concept.exists() and not force:
            print(f"  -> Skipped: already ingested ({target_concept.relative_to(output_path)})")
            skipped_existing.append(doc_path.name)
            continue

        try:
            if ext == ".pdf":
                if is_scanned_pdf(str(doc_path)):
                    scanned_pdf_warnings.append(doc_path.name)
                    continue

                text = extract_text(str(doc_path))
                if not text.strip():
                    scanned_pdf_warnings.append(doc_path.name)
                    continue

                out = generate_concept(doc_path, text, output_path)
            elif ext in {".xlsx", ".xlsm", ".xltx"}:
                text = extract_excel(doc_path)
                if not text.strip():
                    empty_excel_warnings.append(doc_path.name)
                    continue

                out = generate_concept(doc_path, text, output_path)
            else:
                continue

            concept_files.append(out)
            print(f"  -> Generated: {out.relative_to(output_path)}")
        except Exception as err:
            error_warnings.append(f"{doc_path.name} ({err})")
            print(f"  -> Error processing {doc_path.name}: {err}", file=sys.stderr)

    # Rebuild index to guarantee it reflects all concept documents in the bundle
    create_index(output_path)
    record_log(output_path, len(concept_files), len(skipped_existing))

    print(f"\nOKF bundle at: {output_path}")
    print(f"Summary: {len(concept_files)} newly ingested, {len(skipped_existing)} skipped (already ingested).")

    if scanned_pdf_warnings:
        print("\nWARNING: The following PDFs appear to be scanned/image-only and were skipped:")
        for w in scanned_pdf_warnings:
            print(f"  - {w}")

    if empty_excel_warnings:
        print("\nWARNING: The following Excel spreadsheets appear to be empty and were skipped:")
        for w in empty_excel_warnings:
            print(f"  - {w}")

    if error_warnings:
        print("\nWARNING: The following files failed to process:")
        for w in error_warnings:
            print(f"  - {w}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF and Excel documents into an Open Knowledge Format (OKF) bundle."
    )
    parser.add_argument("input_dir", help="Path to folder containing documents.")
    parser.add_argument("output_dir", nargs="?", default=None, help="Optional output directory for OKF bundle.")
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Force re-ingestion of documents even if they already exist in the output.",
    )
    args = parser.parse_args()
    run(args.input_dir, args.output_dir, force=args.force)


if __name__ == "__main__":
    main()
