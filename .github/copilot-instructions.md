# Copilot instructions for `epub-editor`

## Commands

- Launch the desktop metadata UI: `python -m epub_editor --gui`
- Run CLI metadata extraction: `python -m epub_editor .\path\to\book.epub --output .\book.metadata.md`
- Run the full test suite: `python -m unittest discover -s tests`
- Run a single test: `python -m unittest tests.test_epub_metadata.ReadEpubMetadataTests.test_reads_title_and_multiple_authors`

## Architecture

- `epub_editor/epub.py` is the shared EPUB parsing core. It opens the EPUB as a ZIP archive, reads `META-INF/container.xml`, resolves the OPF package path, parses the OPF metadata section, and returns a frozen `EpubMetadata` object.
- `epub_editor/markdown.py` is the serialization layer for the current milestone. It turns `EpubMetadata` into deterministic Markdown and uses a sibling `*.metadata.md` path by default.
- `epub_editor/cli.py` and `epub_editor/gui.py` are thin entrypoints over the same core. New EPUB parsing or transformation logic should go into shared modules first, then be reused from both the CLI and the GUI.
- `epub_editor/gui.py` is the current MVP shell built with Tkinter. The README documents this as an offline-capable stopgap; the long-term desktop target is still Electron + React, so keep core logic UI-agnostic.
- Tests in `tests/test_epub_metadata.py` build synthetic EPUB archives in temporary directories instead of relying on committed fixture files.

## Conventions

- Treat paths inside the EPUB archive as POSIX paths. The parser stores the OPF location as `PurePosixPath` and converts it with `.as_posix()` when reading from the ZIP.
- Surface EPUB parsing problems through `EpubMetadataError` with explicit messages. Do not add silent fallbacks for missing container files, missing OPF files, or invalid XML.
- Preserve creator order while deduplicating repeated authors. The current parser keeps the first occurrence of each creator.
- Keep the Markdown export deterministic. The existing format includes source EPUB name, package document path, title, and an author list in a stable order.
- The current codebase is intentionally standard-library-first because package installation is not assumed to be available. Avoid introducing dependency-heavy scaffolding into the current Python path unless the project explicitly switches environments.
