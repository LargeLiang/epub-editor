from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from epub_editor.epub import EpubMetadataError, read_epub_metadata
from epub_editor.markdown import render_metadata_markdown

CONTAINER_XML = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml" />
  </rootfiles>
</container>
"""

PACKAGE_XML = """<?xml version="1.0" encoding="utf-8"?>
<package version="3.0" xmlns="http://www.idpf.org/2007/opf" unique-identifier="book-id">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>{title}</dc:title>
    {creators}
  </metadata>
</package>
"""


def create_test_epub(epub_path: Path, title: str, authors: tuple[str, ...]) -> None:
    creators_xml = "\n    ".join(f"<dc:creator>{author}</dc:creator>" for author in authors)
    with ZipFile(epub_path, "w") as archive:
        archive.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        archive.writestr("META-INF/container.xml", CONTAINER_XML)
        archive.writestr(
            "OEBPS/content.opf",
            PACKAGE_XML.format(title=title, creators=creators_xml),
        )


class ReadEpubMetadataTests(unittest.TestCase):
    def test_reads_title_and_multiple_authors(self) -> None:
        with TemporaryDirectory() as temp_dir:
            epub_path = Path(temp_dir) / "sample.epub"
            create_test_epub(
                epub_path,
                title="Example Book",
                authors=("Ada Lovelace", "Grace Hopper"),
            )

            metadata = read_epub_metadata(epub_path)

        self.assertEqual(metadata.title, "Example Book")
        self.assertEqual(metadata.authors, ("Ada Lovelace", "Grace Hopper"))
        self.assertEqual(metadata.package_path.as_posix(), "OEBPS/content.opf")

    def test_missing_container_raises_clear_error(self) -> None:
        with TemporaryDirectory() as temp_dir:
            epub_path = Path(temp_dir) / "missing-container.epub"
            with ZipFile(epub_path, "w") as archive:
                archive.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)

            with self.assertRaises(EpubMetadataError) as error:
                read_epub_metadata(epub_path)

        self.assertIn("META-INF/container.xml", str(error.exception))

    def test_markdown_renderer_lists_authors(self) -> None:
        with TemporaryDirectory() as temp_dir:
            epub_path = Path(temp_dir) / "sample.epub"
            create_test_epub(
                epub_path,
                title="Compiler Design",
                authors=("Donald Knuth", "Edsger Dijkstra"),
            )

            metadata = read_epub_metadata(epub_path)

        markdown = render_metadata_markdown(metadata)
        self.assertIn("- Title: Compiler Design", markdown)
        self.assertIn("  - Donald Knuth", markdown)
        self.assertIn("  - Edsger Dijkstra", markdown)


if __name__ == "__main__":
    unittest.main()
