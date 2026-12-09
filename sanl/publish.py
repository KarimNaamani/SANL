"""
SANL - Scribus publisher entry point.

Publishes SANL markers embedded in a Scribus .sla document.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from .lexer import Lexer
from .model import Configuration, Diagnostic, Document, Node
from .parser import Parser
from .renderer.sla_publisher import SLAPublisher
from .renderer.story_text_reader import StoryTextReader
from .semantic.analyzer import SemanticAnalyzer
from .enums import NodeType
from .renderer.story_text_marker_parser import StoryTextMarkerParser, MarkerParseError
from .i18n.translator import Translator
from .i18n.keys import TranslationKey


class PublicationError(ValueError):
    """
    Raised when publication cannot produce a valid Scribus document.
    """

    def __init__(
        self,
        message: str,
        diagnostics: list[Diagnostic] | None = None,
        language: str = "fr",
    ) -> None:
        super().__init__(message)
        self.diagnostics = diagnostics or []
        self.language = language


def load_document_from_sla(
    path: Path,
    configuration: Configuration | None = None,
) -> Document:
    """
    Load and analyze SANL markers embedded in a Scribus SLA file.

    Each StoryText is parsed independently so semantic nodes retain
    their Scribus page, line, column, and source context.
    """

    tree = ET.parse(path)
    root = tree.getroot()

    if configuration is None:
        configuration = Configuration()

    parser = Parser()
    lexer = Lexer()
    marker_parser = StoryTextMarkerParser()
    reader = StoryTextReader()

    document = Document(
        configuration=configuration,
    )

    for page_object in root.iter("PAGEOBJECT"):
        page_number = _page_number(page_object)
        frame = page_object.get("ItemID", "")

        for story_text_element in page_object.findall("StoryText"):
            story_text = reader.read(story_text_element)

            if not story_text.text:
                continue

            story_document = parser.parse(
                lexer.tokenize(story_text.text)
            )

            _annotate_story_nodes(
                story_document.nodes,
                story_text.text,
                page_number,
                frame,
                marker_parser,
            )

            document.nodes.extend(
                story_document.nodes
            )

    SemanticAnalyzer().analyze(document)

    return document


def _page_number(page_object: ET.Element) -> int:
    """Return the human-readable Scribus page number."""

    own_page = page_object.get("OwnPage")

    if own_page is None:
        return 0

    try:
        value = int(own_page)
    except ValueError:
        return 0

    return value + 1 if value >= 0 else 0


def _annotate_story_nodes(
    nodes: list[Node],
    text: str,
    page_number: int,
    frame: str,
    marker_parser: StoryTextMarkerParser,
) -> None:
    """Attach Scribus source locations to parsed SANL nodes."""

    marker_nodes = [
        node
        for node in nodes
        if node.kind != NodeType.TEXT
    ]

    marker_index = 0
    remaining = text
    consumed = 0

    while remaining and marker_index < len(marker_nodes):
        result = marker_parser.find_first_with_error(
            remaining
        )

        if result is None:
            break

        marker, parsed_result = result
        relative_position = remaining.find(marker)

        if relative_position < 0:
            break

        absolute_position = consumed + relative_position

        if not isinstance(
            parsed_result,
            MarkerParseError,
        ):
            node = marker_nodes[marker_index]

            node.location = _location_for_text(
                text,
                absolute_position,
                page_number,
                frame,
                marker,
            )

            marker_index += 1

        advance = relative_position + len(marker)
        consumed += advance
        remaining = remaining[advance:]


def _location_for_text(
    text: str,
    position: int,
    page_number: int,
    frame: str,
    marker: str,
):
    """Build a complete source location for a SANL marker."""

    from .renderer.story_text_position import (
        location_from_logical_position,
    )

    location = location_from_logical_position(
        text,
        position,
        frame=frame,
    )

    location.page = page_number
    location.context = _context_excerpt(
        text,
        position,
        len(marker),
    )

    return location


def _context_excerpt(
    text: str,
    position: int,
    length: int,
    radius: int = 50,
) -> str:
    """Return a compact one-line excerpt around a marker."""

    start = max(0, position - radius)
    end = min(
        len(text),
        position + length + radius,
    )

    excerpt = text[start:end].replace(
        "\r",
        " ",
    ).replace(
        "\n",
        " ",
    ).strip()

    if start > 0:
        excerpt = "... " + excerpt

    if end < len(text):
        excerpt += " ..."

    return excerpt


def default_output_path(
    input_sla: Path,
) -> Path:
    """
    Create a timestamped Scribus output filename.
    """

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    return input_sla.with_name(
        f"{input_sla.stem}_{timestamp}.sla"
    )



def _load_publication_configuration(
    input_sla: Path,
    config_path: Path | None,
) -> Configuration:
    """Load the configuration used by SLA publication."""

    if config_path is not None:
        return Configuration.from_toml(
            config_path
        )

    local_path = input_sla.parent / "sanl.toml"

    if local_path.exists():
        return Configuration.from_toml(
            local_path
        )

    project_path = Path.cwd() / "sanl.toml"

    if project_path.exists():
        return Configuration.from_toml(
            project_path
        )

    return Configuration()

def publish_sla(
    input_sla: Path,
    output_sla: Path | None = None,
    list_style: str = "user",
    list_leader: str | None = None,
    config_path: Path | None = None,
) -> Path:
    """
    Publish SANL markers embedded in a Scribus SLA document.
    """

    if not input_sla.exists():
        raise FileNotFoundError(
            f"Scribus file not found: {input_sla}"
        )

    configuration = _load_publication_configuration(
        input_sla,
        config_path,
    )

    document = load_document_from_sla(
        input_sla,
        configuration,
    )

    publisher = SLAPublisher(
        list_style=list_style,
        list_leader=list_leader,
    )

    publisher._collect_source_diagnostics(
        input_sla,
        document,
    )
    publisher._sort_diagnostics(document)

    translator = Translator(
        configuration.language
    )

    errors = [
        diagnostic
        for diagnostic in document.diagnostics
        if diagnostic.severity.name == "ERROR"
    ]

    if errors:
        raise PublicationError(
            translator.get(
                TranslationKey.PUBLICATION_ABORTED
            ),
            diagnostics=errors,
            language=configuration.language,
        )

    if output_sla is None:
        output_sla = default_output_path(
            input_sla
        )

    try:
        return publisher.publish(
            source_path=input_sla,
            destination_path=output_sla,
            document=document,
        )
    except ValueError as error:
        if document.diagnostics:
            raise PublicationError(
                translator.get(
                    TranslationKey.PUBLICATION_ABORTED
                ),
                diagnostics=[
                    diagnostic
                    for diagnostic in document.diagnostics
                    if diagnostic.severity.name == "ERROR"
                ],
                language=configuration.language,
            ) from error
        raise
