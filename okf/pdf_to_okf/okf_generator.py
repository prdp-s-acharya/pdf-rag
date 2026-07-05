from datetime import datetime, timezone
from pathlib import Path
import textwrap


def sanitize_name(name: str) -> str:
    name = name.replace(" ", "_")
    name = "".join(c for c in name if c.isalnum() or c in "_-")
    return name.lower() if name else "untitled"


def generate_concept(pdf_path: Path, text: str, output_dir: Path) -> Path:
    name = sanitize_name(pdf_path.stem)
    concept_dir = output_dir / "concepts"
    concept_dir.mkdir(parents=True, exist_ok=True)
    out_file = concept_dir / f"{name}.md"

    title = pdf_path.stem
    description = (text.strip()[:120] + "...") if len(text.strip()) > 120 else text.strip()
    description = description.replace("\n", " ")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    frontmatter = f"""---
type: Document
title: {title}
description: {description}
resource: file://{pdf_path.resolve()}
tags: [pdf]
timestamp: {now}
---"""

    body = textwrap.dedent(f"""
    # Content

    Extracted from: [{pdf_path.name}](file://{pdf_path.resolve()})

    ---

    {text.strip()}
    """).strip()

    content = frontmatter + "\n\n" + body + "\n"
    out_file.write_text(content, encoding="utf-8")
    return out_file
