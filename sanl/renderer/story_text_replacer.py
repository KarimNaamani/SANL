"""
SANL - StoryText Replacer

Replaces a located SANL marker inside a Scribus <StoryText> XML
structure.
"""

from __future__ import annotations

from copy import deepcopy
from xml.etree.ElementTree import Element

from .story_text_xml_locator import StoryTextXMLLocation


class StoryTextReplacer:
    """Replace SANL markers inside Scribus StoryText XML."""

    def replace(
        self,
        story_text_element: Element,
        location: StoryTextXMLLocation,
        replacement: str,
        paragraph_style: str | None = None,
        tab_position: float | None = None,
    ) -> None:
        """
        Replace the located SANL marker.

        Newline and tab characters in generated content are converted
        to Scribus paragraph and tab XML nodes.
        """

        start_node = location.start_node
        end_node = location.end_node

        start_text = start_node.get("CH", "")
        end_text = end_node.get("CH", "")

        prefix = start_text[:location.start_offset]
        suffix = end_text[location.end_offset:]

        if not any(char in replacement for char in ("\n", "\t")):
            self._replace_plain(
                story_text_element,
                location,
                prefix,
                replacement,
                suffix,
            )
            return

        parent = story_text_element
        children = list(parent)
        start_index = children.index(start_node)
        end_index = children.index(end_node)

        template = deepcopy(start_node)
        template.attrib.pop("CH", None)

        for child in children[start_index:end_index + 1]:
            parent.remove(child)

        insertion_index = start_index
        lines = replacement.split("\n")

        # The existing <para>/<trail> after the marker terminates the
        # marker paragraph. Reuse it for the final generated line instead
        # of inserting an extra paragraph terminator.
        terminator = None
        for child in children[end_index + 1:]:
            if child.tag in {"para", "trail"}:
                terminator = child
                break

        for line_index, line in enumerate(lines):
            parts = line.split("\t")

            for part_index, part in enumerate(parts):
                text = part

                if part_index == 0 and line_index == 0:
                    text = prefix + text

                if text:
                    node = deepcopy(template)
                    node.set("CH", text)
                    node.attrib.pop("PSTYLE", None)
                    parent.insert(insertion_index, node)
                    insertion_index += 1

                if part_index < len(parts) - 1:
                    tab = Element("tab")
                    parent.insert(insertion_index, tab)
                    insertion_index += 1

            if line_index < len(lines) - 1:
                para = Element("para")
                if paragraph_style:
                    para.set("PARENT", paragraph_style)
                parent.insert(insertion_index, para)
                insertion_index += 1

        suffix_starts_new_paragraph = suffix.startswith("\n")

        if suffix_starts_new_paragraph:
            para = Element("para")
            if paragraph_style:
                para.set("PARENT", paragraph_style)
            parent.insert(insertion_index, para)
            insertion_index += 1
        elif paragraph_style and terminator is not None:
            terminator.set("PARENT", paragraph_style)

        if suffix:
            self._insert_plain_fragment(
                parent,
                insertion_index,
                template,
                suffix[1:] if suffix_starts_new_paragraph else suffix,
            )

    @staticmethod
    def _insert_plain_fragment(
        parent: Element,
        insertion_index: int,
        template: Element,
        text: str,
    ) -> None:
        """Insert a plain text fragment while preserving tabs and paragraphs."""

        lines = text.split("\n")
        index = insertion_index

        for line_index, line in enumerate(lines):
            parts = line.split("\t")

            for part_index, part in enumerate(parts):
                if part:
                    node = deepcopy(template)
                    node.set("CH", part)
                    node.attrib.pop("PSTYLE", None)
                    parent.insert(index, node)
                    index += 1

                if part_index < len(parts) - 1:
                    parent.insert(index, Element("tab"))
                    index += 1

            if line_index < len(lines) - 1:
                parent.insert(index, Element("para"))
                index += 1

    def _replace_plain(
        self,
        story_text_element: Element,
        location: StoryTextXMLLocation,
        prefix: str,
        replacement: str,
        suffix: str,
    ) -> None:
        """Replace a marker without introducing structural XML nodes."""

        start_node = location.start_node
        end_node = location.end_node

        if start_node is end_node:
            start_node.set(
                "CH",
                prefix + replacement + suffix,
            )
            return

        parent = story_text_element
        children = list(parent)
        start_index = children.index(start_node)
        end_index = children.index(end_node)

        start_node.set(
            "CH",
            prefix + replacement,
        )

        if suffix:
            end_node.set(
                "CH",
                suffix,
            )

        first_node_to_remove = start_index + 1
        last_node_to_remove = (
            end_index - 1 if suffix else end_index
        )

        for child in children[
            first_node_to_remove:last_node_to_remove + 1
        ]:
            parent.remove(child)
