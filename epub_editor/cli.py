from __future__ import annotations

import argparse
from pathlib import Path

from .epub import EpubMetadataError, read_epub_metadata
from .gui import launch_app
from .markdown import default_markdown_path, render_metadata_markdown, write_metadata_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="epub-editor",
        description="Read EPUB metadata and export title/author data to Markdown.",
    )
    parser.add_argument("epub_path", nargs="?", help="Path to the EPUB file to inspect.")
    parser.add_argument(
        "-o",
        "--output",
        help="Where to write the Markdown output. Defaults to <epub>.metadata.md.",
    )
    parser.add_argument(
        "--print-markdown",
        action="store_true",
        help="Print the generated Markdown to stdout after writing it to disk.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the desktop UI instead of running the CLI extraction flow.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui or args.epub_path is None:
        launch_app(args.epub_path)
        return 0

    try:
        metadata = read_epub_metadata(args.epub_path)
    except (FileNotFoundError, OSError, EpubMetadataError) as exc:
        raise SystemExit(str(exc)) from exc

    output_path = Path(args.output) if args.output else default_markdown_path(args.epub_path)
    written_path = write_metadata_markdown(metadata, output_path)

    if args.print_markdown:
        print(render_metadata_markdown(metadata), end="")

    print(f"Markdown written to {written_path}")
    return 0
