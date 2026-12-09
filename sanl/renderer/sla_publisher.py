"""
SANL - Scribus SLA Publisher

Creates a published Scribus document from a SANL source document.

The source SLA file is never modified.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET

from ..diagnostics.factory import DiagnosticFactory
from ..enums import NodeType, Severity
from ..model import Document, Node

from .story_text_locator import StoryTextLocator
from .story_text_marker_parser import (
    MarkerParseError,
    ParsedMarker,
    StoryTextMarkerParser,
)
from .story_text_reader import StoryTextReader
from .story_text_replacer import StoryTextReplacer
from .story_text_renderer import StoryTextRenderer
from .story_text_xml_locator import StoryTextXMLLocator
from .story_text_position import (
    location_from_logical_position,
)


class SLAPublisher:
    """
    Publish a SANL document into a Scribus SLA file.
    """

    SUPPORTED_MARKERS = {
        "CHAPTER", "FIGURE", "TABLE", "EQUATION", "BOX",
        "REF", "LIST_OF_FIGURES", "LIST_OF_TABLES",
        "LIST_OF_EQUATIONS",
    }

    def __init__(
        self,
        list_style: str = "user",
        list_leader: str | None = None,
    ) -> None:
        self.list_style = list_style
        self.list_leader = list_leader
        self._validate_list_options()
        self.reader = StoryTextReader()
        self.locator = StoryTextLocator()
        self.xml_locator = StoryTextXMLLocator()
        self.replacer = StoryTextReplacer()
        self.renderer = StoryTextRenderer()
        self.marker_parser = StoryTextMarkerParser()

    def _validate_list_options(self) -> None:
        """Validate list publication options."""

        if self.list_style not in {"user", "sanl"}:
            raise ValueError(
                "Invalid list style: expected 'user' or 'sanl'."
            )

        if self.list_leader not in {
            None,
            "dot",
            "space",
            "underscore",
            "none",
        }:
            raise ValueError(
                "Invalid list leader: expected 'dot', 'space', "
                "'underscore', or 'none'."
            )

        if self.list_style == "user" and self.list_leader is not None:
            raise ValueError(
                "--list-leader can only be used with --list-style sanl."
            )

        if self.list_style == "sanl" and self.list_leader is None:
            self.list_leader = "dot"

    def publish(
        self,
        source_path: str | Path,
        destination_path: str | Path,
        document: Document,
    ) -> Path:
        """
        Publish source_path into destination_path.

        The source file is copied first and only the destination
        file is subsequently modified.

        Publication is refused when the document already contains
        at least one ERROR diagnostic.
        """

        source = Path(source_path)
        destination = Path(destination_path)

        if not source.exists():
            raise FileNotFoundError(source)

        #
        # Collect diagnostics from the original StoryText before any
        # publication replacement can mutate the source text.
        # This also ensures unknown markers are reported even when
        # semantic errors already exist in the document.
        #

        self._collect_source_diagnostics(
            source,
            document,
        )
        self._sort_diagnostics(document)

        #
        # ----------------------------------------------------------
        # Validation before publication
        # ----------------------------------------------------------
        #
        # Publication must never start with an invalid semantic
        # document. This check deliberately happens before the
        # destination file is created.
        #

        self._validate_document_for_publication(
            document
        )

        #
        # The document configuration is the source of truth for
        # publication language.
        #

        self.renderer = StoryTextRenderer(
            document.configuration.language
        )

        if source.resolve() == destination.resolve():
            raise ValueError(
                "Source and destination must be different files"
            )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        shutil.copy(
            source,
            destination,
        )

        tree = ET.parse(destination)
        root = tree.getroot()

        #
        # Resolve Scribus page numbers before rendering automatic lists.
        #

        self._populate_list_entry_pages(
            root,
            document,
        )

        #
        # Publication of a Scribus SLA is a concrete rendering step.
        #

        unknown_markers = self._process_story_texts(
            root,
            document,
        )

        if unknown_markers:
            destination.unlink(missing_ok=True)
            raise ValueError(
                "Cannot publish document containing "
                f"{unknown_markers} error diagnostic(s)."
            )

        tree.write(
            destination,
            encoding="UTF-8",
            xml_declaration=True,
        )

        return destination

    def _collect_source_diagnostics(
        self,
        source_path: Path,
        document: Document,
    ) -> None:
        """Collect diagnostics that can only be determined from the SLA source."""

        tree = ET.parse(source_path)
        root = tree.getroot()

        processed_story_texts: set[int] = set()

        for page_object in root.iter("PAGEOBJECT"):
            for story_text_element in page_object.findall("StoryText"):
                processed_story_texts.add(id(story_text_element))
                self._collect_story_text_unknown_markers(
                    story_text_element,
                    page_object,
                    document,
                )

        for story_text_element in root.iter("StoryText"):
            if id(story_text_element) in processed_story_texts:
                continue

            self._collect_story_text_unknown_markers(
                story_text_element,
                None,
                document,
            )

    def _collect_story_text_unknown_markers(
        self,
        story_text_element: ET.Element,
        page_object: ET.Element | None,
        document: Document,
    ) -> None:
        """Collect unknown markers from one immutable StoryText."""

        story_text = self.reader.read(story_text_element)
        text = story_text.text
        search_position = 0

        while search_position < len(text):
            result = self.marker_parser.find_first_with_error(
                text[search_position:]
            )

            if result is None:
                break

            marker, parsed_result = result
            relative_position = text[search_position:].find(marker)

            if relative_position < 0:
                break

            absolute_position = search_position + relative_position
            search_position = absolute_position + len(marker)

            if isinstance(parsed_result, MarkerParseError):
                continue

            if parsed_result.tag in self.SUPPORTED_MARKERS:
                continue

            location = self._diagnostic_location(
                text,
                absolute_position,
                page_object,
                marker,
            )

            diagnostic = DiagnosticFactory.unknown_marker(
                parsed_result.tag,
                location,
                document.configuration.language,
            )

            if not self._has_diagnostic(
                document,
                diagnostic,
            ):
                document.diagnostics.append(diagnostic)

    @staticmethod
    def _has_diagnostic(
        document: Document,
        candidate,
    ) -> bool:
        """Return whether an equivalent diagnostic is already present."""

        return any(
            diagnostic.code == candidate.code
            and diagnostic.message == candidate.message
            and diagnostic.location.page == candidate.location.page
            and diagnostic.location.line == candidate.location.line
            and diagnostic.location.column == candidate.location.column
            and diagnostic.location.frame == candidate.location.frame
            for diagnostic in document.diagnostics
        )

    @staticmethod
    def _sort_diagnostics(
        document: Document,
    ) -> None:
        """Sort diagnostics deterministically by source location."""

        document.diagnostics.sort(
            key=lambda diagnostic: (
                diagnostic.location.page,
                diagnostic.location.line,
                diagnostic.location.column,
                diagnostic.code,
            )
        )

    def _validate_document_for_publication(
        self,
        document: Document,
    ) -> None:
        """
        Refuse publication when the document contains an ERROR
        diagnostic.

        Warnings do not prevent publication.

        This validation is performed before the destination SLA
        is created, so a failed publication cannot leave behind
        a partially published file.
        """

        errors = [
            diagnostic
            for diagnostic in document.diagnostics
            if diagnostic.severity == Severity.ERROR
        ]

        if not errors:
            return

        raise ValueError(
            "Cannot publish document containing "
            f"{len(errors)} error diagnostic(s)."
        )

    def _populate_list_entry_pages(
        self,
        root: ET.Element,
        document: Document,
    ) -> None:
        """Populate automatic list entries with Scribus page numbers."""

        list_nodes = [
            node
            for node in document.nodes
            if node.kind in (
                NodeType.LIST_OF_FIGURES,
                NodeType.LIST_OF_TABLES,
                NodeType.LIST_OF_EQUATIONS,
            )
        ]

        if not list_nodes:
            return

        for page_object in root.iter("PAGEOBJECT"):
            own_page = page_object.get("OwnPage")

            if own_page is None:
                continue

            try:
                page_number = str(int(own_page) + 1)
            except ValueError:
                continue

            for story_text_element in page_object.findall("StoryText"):
                self._collect_story_text_pages(
                    story_text_element,
                    page_number,
                    document,
                    list_nodes,
                )

    def _collect_story_text_pages(
        self,
        story_text_element: ET.Element,
        page_number: str,
        document: Document,
        list_nodes: list[Node],
    ) -> None:
        """Associate editorial markers with their Scribus page."""

        story_text = self.reader.read(story_text_element)
        remaining = story_text.text

        while remaining:
            result = self.marker_parser.find_first_with_error(remaining)

            if result is None:
                return

            marker, parsed_result = result
            marker_position = remaining.find(marker)

            if marker_position < 0:
                return

            remaining = remaining[marker_position + len(marker):]

            if isinstance(parsed_result, MarkerParseError):
                continue

            parsed_marker = parsed_result

            if parsed_marker.tag not in {
                "FIGURE",
                "TABLE",
                "EQUATION",
            }:
                continue

            node = self._find_node_from_parsed_marker(
                parsed_marker,
                document,
            )

            if node is None:
                continue

            for list_node in list_nodes:
                entries = list_node.attributes.get("entries", [])

                for entry in entries:
                    if entry.target is node:
                        entry.page = page_number


    def _process_story_texts(
        self,
        root: ET.Element,
        document: Document,
    ) -> None:
        """
        Process every StoryText element.

        Publication numbering is shared by all StoryText elements
        belonging to the same Scribus document.
        """

        published_numbers = {
            NodeType.FIGURE: 0,
            NodeType.TABLE: 0,
            NodeType.EQUATION: 0,
            NodeType.BOX: 0,
        }

        unknown_markers = 0

        processed_story_texts: set[int] = set()

        for page_object in root.iter("PAGEOBJECT"):
            for story_text_element in page_object.findall("StoryText"):
                processed_story_texts.add(id(story_text_element))
                unknown_markers += self._process_story_text(
                    root,
                    page_object,
                    story_text_element,
                    document,
                    published_numbers,
                )

        for story_text_element in root.iter("StoryText"):
            if id(story_text_element) in processed_story_texts:
                continue

            unknown_markers += self._process_story_text(
                root,
                None,
                story_text_element,
                document,
                published_numbers,
            )

        return unknown_markers

    def _prepare_list_style(
        self,
        root: ET.Element,
        page_object: ET.Element,
        base_style: str,
    ) -> str:
        """Create a dedicated SANL list style inheriting from a marker style."""

        width = self._list_tab_position(page_object)
        style_name = self._list_style_name(
            base_style,
            width,
            self.list_leader or "dot",
        )

        document_element = root.find("DOCUMENT")
        if document_element is None:
            document_element = root

        existing = next(
            (
                style
                for style in document_element.findall("STYLE")
                if style.get("NAME") == style_name
            ),
            None,
        )

        if existing is None:
            style = ET.Element(
                "STYLE",
                {"NAME": style_name, "PARENT": base_style},
            )

            # Scribus reads tab stops as explicit style-owned values
            # from child <Tabs> elements. Keep the generated style
            # self-contained so it does not depend on document defaults.
            self._set_list_style_tabs(
                style,
                width,
            )

            style_index = len(document_element)

            for index, child in enumerate(document_element):
                if child.tag == "STYLE" and child.get("NAME") == base_style:
                    style_index = index + 1

            document_element.insert(style_index, style)
        else:
            # Reassert the generated parent and tab definition when
            # republishing a previously published SLA.
            existing.set("PARENT", base_style)
            tabs = list(existing.findall("Tabs"))
            for tab in tabs:
                existing.remove(tab)
            self._set_list_style_tabs(
                existing,
                width,
            )

        return style_name

    def _set_list_style_tabs(
        self,
        style: ET.Element,
        tab_position: float,
    ) -> None:
        """Configure the generated style's tab leader."""

        if self.list_leader == "none":
            return

        fill = {
            "dot": ".",
            "space": " ",
            "underscore": "_",
        }[self.list_leader or "dot"]

        ET.SubElement(
            style,
            "Tabs",
            {
                "Type": "1",
                "Pos": self._format_float(tab_position),
                "Fill": fill,
            },
        )

    @staticmethod
    def _paragraph_style_at_location(
        story_text_element: ET.Element,
        location,
        page_object: ET.Element,
    ) -> str:
        """Return the paragraph style of the paragraph containing a marker."""

        children = list(story_text_element)
        try:
            start_index = children.index(location.start_node)
            end_index = children.index(location.end_node)
        except ValueError:
            return SLAPublisher._base_paragraph_style(
                page_object,
                story_text_element,
            )

        # In Scribus SLA, the paragraph style is stored on the <para>
        # element that terminates the paragraph. Therefore the first
        # <para> or <trail> after the marker carries the marker's style.
        for child in children[end_index + 1:]:
            if child.tag in {"para", "trail"}:
                parent = child.get("PARENT")
                if parent:
                    return parent
                break

        # If the marker is at the end of the story, fall back to the
        # style of the first character-bearing element in the paragraph.
        for child in reversed(children[:start_index + 1]):
            parent = child.get("PSTYLE")
            if parent:
                return parent

        return SLAPublisher._base_paragraph_style(
            page_object,
            story_text_element,
        )

    @staticmethod
    def _base_paragraph_style(
        page_object: ET.Element,
        story_text_element: ET.Element,
    ) -> str:
        """Determine the existing paragraph style to inherit."""

        page_style = page_object.get("PSTYLE")
        if page_style:
            return page_style

        default_style = story_text_element.find("DefaultStyle")
        if default_style is not None:
            parent = default_style.get("PARENT")
            if parent:
                return parent

        return "Default Paragraph Style"

    @staticmethod
    def _list_tab_position(page_object: ET.Element) -> float:
        """Return the right edge of the usable text column in points."""

        width = float(page_object.get("WIDTH", "0"))
        left = float(page_object.get("EXTRA", "0"))
        right = float(page_object.get("REXTRA", "0"))
        columns = max(1, int(page_object.get("COLUMNS", "1")))
        gap = float(page_object.get("COLGAP", "0"))

        usable_width = width - left - right
        column_width = (
            usable_width - ((columns - 1) * gap)
        ) / columns
        return max(0.0, column_width - 2.0)

    @staticmethod
    def _format_float(value: float) -> str:
        """Format a Scribus numeric attribute deterministically."""

        return f"{value:.6f}".rstrip("0").rstrip(".")

    @staticmethod
    def _list_style_name(
        base_style: str,
        tab_position: float,
        list_leader: str,
    ) -> str:
        """Build a deterministic, collision-resistant style name."""

        digest = hashlib.sha1(
            f"{base_style}|{tab_position:.6f}|{list_leader}".encode("utf-8")
        ).hexdigest()[:10]
        return f"SANL_Automatic_List_{digest}"

    def _process_story_text(
        self,
        root: ET.Element,
        page_object: ET.Element | None,
        story_text_element: ET.Element,
        document: Document,
        published_numbers: dict[NodeType, int],
    ) -> int:
        """
        Replace every SANL marker in one StoryText.

        Automatically numbered nodes receive a sequential publication
        number based on the valid markers actually published across
        the complete Scribus document.

        Nodes with an explicitly supplied number retain that number.

        Invalid markers do not consume a publication number.
        """

        unknown_markers = 0

        while True:
            story_text = self.reader.read(
                story_text_element
            )

            result = self.marker_parser.find_first_with_error(
                story_text.text
            )

            if result is None:
                return unknown_markers

            marker, parsed_result = result

            #
            # Locate the marker in the logical StoryText.
            #

            logical_location = self.locator.locate(
                story_text,
                marker,
            )

            if logical_location is None:
                raise ValueError(
                    f"Cannot locate SANL marker: {marker!r}"
                )

            #
            # Convert the logical location to the actual
            # Scribus XML location.
            #

            xml_location = self.xml_locator.locate(
                story_text_element,
                logical_location,
            )

            if xml_location is None:
                raise ValueError(
                    f"Cannot locate XML marker: {marker!r}"
                )

            #
            # ------------------------------------------------------
            # Syntax error
            # ------------------------------------------------------
            #

            if isinstance(
                parsed_result,
                MarkerParseError,
            ):
                diagnostic_position = (
                    logical_location.start
                    + parsed_result.position
                )

                diagnostic_location = self._diagnostic_location(
                    story_text.text,
                    diagnostic_position,
                    page_object,
                    marker,
                )

                document.diagnostics.append(
                    DiagnosticFactory.marker_parse_error(
                        parsed_result,
                        diagnostic_location,
                        document.configuration.language,
                    )
                )

                #
                # Remove the invalid marker only.
                #
                # It must NOT consume a publication number.
                #

                self.replacer.replace(
                    story_text_element,
                    xml_location,
                    "",
                )

                continue

            #
            # ------------------------------------------------------
            # Valid marker
            # ------------------------------------------------------
            #

            parsed_marker = parsed_result

            if parsed_marker.tag not in self.SUPPORTED_MARKERS:
                unknown_markers += 1

                # The diagnostic was collected from the immutable source
                # StoryText before publication started. Only remove the
                # marker from the destination here.

                self.replacer.replace(
                    story_text_element,
                    xml_location,
                    "",
                )

                continue

            node = self._find_node_from_parsed_marker(
                parsed_marker,
                document,
            )

            if node is None:
                raise ValueError(
                    f"Cannot resolve SANL marker: {marker!r}"
                )

            #
            # ------------------------------------------------------
            # Render the valid node.
            # ------------------------------------------------------
            #

            if node.kind in published_numbers:
                #
                # Nodes created with an explicit number keep that
                # number.
                #

                if node.number_explicit:
                    replacement = self.renderer.render(
                        node
                    )

                else:
                    if document.configuration.numbering_strategy == "chapter":
                        replacement = self.renderer.render(
                            node,
                            node.number,
                        )
                    else:
                        published_numbers[node.kind] += 1

                        replacement = self.renderer.render(
                            node,
                            published_numbers[node.kind],
                        )

            else:
                #
                # REF nodes are not numbered themselves.
                # Their renderer uses node.target.number.
                #

                replacement = self.renderer.render(
                    node
                )

            paragraph_style = None
            tab_position = None
            list_leader = None

            if node.kind in (
                NodeType.LIST_OF_FIGURES,
                NodeType.LIST_OF_TABLES,
                NodeType.LIST_OF_EQUATIONS,
            ) and page_object is not None:
                marker_style = self._paragraph_style_at_location(
                    story_text_element,
                    xml_location,
                    page_object,
                )

                if self.list_style == "sanl":
                    paragraph_style = self._prepare_list_style(
                        root,
                        page_object,
                        marker_style,
                    )
                    tab_position = self._list_tab_position(page_object)
                    list_leader = self.list_leader
                else:
                    paragraph_style = marker_style
                    list_leader = "none"

            if node.kind in (
                NodeType.LIST_OF_FIGURES,
                NodeType.LIST_OF_TABLES,
                NodeType.LIST_OF_EQUATIONS,
            ):
                replacement = self.renderer.render(
                    node,
                    list_leader=list_leader,
                )

            self.replacer.replace(
                story_text_element,
                xml_location,
                replacement,
                paragraph_style=paragraph_style,
                tab_position=tab_position,
            )

    @staticmethod
    def _diagnostic_location(
        text: str,
        position: int,
        page_object: ET.Element | None,
        marker: str,
    ):
        """Build a complete source location for a StoryText diagnostic."""

        location = location_from_logical_position(
            text,
            position,
            frame=(
                page_object.get("ItemID", "")
                if page_object is not None
                else ""
            ),
        )

        if page_object is not None:
            own_page = page_object.get("OwnPage")
            if own_page is not None:
                try:
                    page_value = int(own_page)
                except ValueError:
                    page_value = -1

                if page_value >= 0:
                    location.page = page_value + 1

        start = max(0, position - 50)
        end = min(
            len(text),
            position + len(marker) + 50,
        )

        context = text[start:end].replace(
            "\r",
            " ",
        ).replace(
            "\n",
            " ",
        ).strip()

        if start > 0:
            context = "... " + context

        if end < len(text):
            context += " ..."

        location.context = context

        return location

    def _find_node_from_parsed_marker(
        self,
        parsed_marker: ParsedMarker,
        document: Document,
    ) -> Node | None:
        """
        Find the semantic node corresponding to a parsed marker.

        Attribute order is irrelevant.
        """

        expected_kind: NodeType | None = None

        if parsed_marker.tag == "CHAPTER":
            expected_kind = NodeType.CHAPTER

        elif parsed_marker.tag == "FIGURE":
            expected_kind = NodeType.FIGURE

        elif parsed_marker.tag == "TABLE":
            expected_kind = NodeType.TABLE

        elif parsed_marker.tag == "EQUATION":
            expected_kind = NodeType.EQUATION

        elif parsed_marker.tag == "BOX":
            expected_kind = NodeType.BOX

        elif parsed_marker.tag == "REF":
            expected_kind = NodeType.REF

        elif parsed_marker.tag == "LIST_OF_FIGURES":
            expected_kind = NodeType.LIST_OF_FIGURES

        elif parsed_marker.tag == "LIST_OF_TABLES":
            expected_kind = NodeType.LIST_OF_TABLES

        elif parsed_marker.tag == "LIST_OF_EQUATIONS":
            expected_kind = NodeType.LIST_OF_EQUATIONS

        if expected_kind is None:
            return None

        for node in document.nodes:
            if node.kind != expected_kind:
                continue

            if expected_kind in (
                NodeType.LIST_OF_FIGURES,
                NodeType.LIST_OF_TABLES,
                NodeType.LIST_OF_EQUATIONS,
            ):
                return node

            if node.attributes == parsed_marker.attributes:
                return node

        return None