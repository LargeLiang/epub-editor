from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

CONTAINER_FILE = "META-INF/container.xml"


class EpubMetadataError(ValueError):
    """Raised when an EPUB package cannot be parsed for metadata."""


@dataclass(frozen=True, slots=True)
class EpubMetadata:
    source_path: Path
    package_path: PurePosixPath
    title: str | None
    authors: tuple[str, ...]


def read_epub_metadata(epub_path: str | Path) -> EpubMetadata:
    source_path = Path(epub_path)
    if not source_path.is_file():
        raise FileNotFoundError(f"EPUB not found: {source_path}")

    try:
        with ZipFile(source_path) as archive:
            try:
                container_xml = archive.read(CONTAINER_FILE)
            except KeyError as exc:
                raise EpubMetadataError("EPUB is missing META-INF/container.xml.") from exc

            package_path = _resolve_package_path(container_xml)

            try:
                package_xml = archive.read(package_path.as_posix())
            except KeyError as exc:
                raise EpubMetadataError(
                    f"EPUB package document '{package_path.as_posix()}' was not found."
                ) from exc
    except BadZipFile as exc:
        raise EpubMetadataError(f"{source_path.name} is not a valid EPUB archive.") from exc

    title, authors = _parse_package_metadata(package_xml)
    return EpubMetadata(
        source_path=source_path.resolve(),
        package_path=package_path,
        title=title,
        authors=authors,
    )


def _resolve_package_path(container_xml: bytes) -> PurePosixPath:
    try:
        root = ET.fromstring(container_xml)
    except ET.ParseError as exc:
        raise EpubMetadataError("container.xml is not valid XML.") from exc

    for element in root.iter():
        if _local_name(element.tag) != "rootfile":
            continue

        full_path = element.attrib.get("full-path")
        if full_path:
            return PurePosixPath(full_path)

    raise EpubMetadataError("container.xml does not declare a package document.")


def _parse_package_metadata(package_xml: bytes) -> tuple[str | None, tuple[str, ...]]:
    try:
        root = ET.fromstring(package_xml)
    except ET.ParseError as exc:
        raise EpubMetadataError("The OPF package document is not valid XML.") from exc

    metadata_element = next(
        (element for element in root.iter() if _local_name(element.tag) == "metadata"),
        None,
    )
    if metadata_element is None:
        raise EpubMetadataError("The OPF package document does not contain a metadata section.")

    titles: list[str] = []
    creators: list[str] = []

    for element in metadata_element.iter():
        text = _normalize_text(element.text)
        if not text:
            continue

        element_name = _local_name(element.tag)
        if element_name == "title":
            titles.append(text)
        elif element_name == "creator":
            creators.append(text)

    title = titles[0] if titles else None
    authors = tuple(dict.fromkeys(creators))
    return title, authors


def _local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    if ":" in tag:
        return tag.rsplit(":", 1)[1]
    return tag


def _normalize_text(value: str | None) -> str | None:
    if value is None:
        return None

    normalized = " ".join(value.split())
    return normalized or None
