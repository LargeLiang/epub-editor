from __future__ import annotations

from pathlib import Path

from .epub import EpubMetadata


def default_markdown_path(epub_path: str | Path) -> Path:
    return Path(epub_path).with_suffix(".metadata.md")


def render_metadata_markdown(metadata: EpubMetadata) -> str:
    lines = [
        "# EPUB Metadata",
        "",
        f"- Source EPUB: `{metadata.source_path.name}`",
        f"- Package document: `{metadata.package_path.as_posix()}`",
        f"- Title: {metadata.title or '(missing)'}",
        "- Authors:",
    ]

    if metadata.authors:
        lines.extend(f"  - {author}" for author in metadata.authors)
    else:
        lines.append("  - (none found)")

    return "\n".join(lines) + "\n"


def write_metadata_markdown(metadata: EpubMetadata, output_path: str | Path) -> Path:
    target_path = Path(output_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(render_metadata_markdown(metadata), encoding="utf-8")
    return target_path.resolve()
