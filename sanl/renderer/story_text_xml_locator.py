"""
SANL - Scribus StoryText XML Locator

Maps a logical StoryTextLocation back to the actual XML nodes
inside a Scribus <StoryText> element.

This component does not modify the XML document.
"""

from __future__ import annotations

from dataclasses import dataclass
from xml.etree.ElementTree import Element

from .story_text_locator import StoryTextLocation


@dataclass(slots=True)
class StoryTextXMLLocation:
    """
    XML location corresponding to a logical StoryText location.
    """

    start_node: Element
    end_node: Element

    start_node_index: int
    end_node_index: int

    start_offset: int
    end_offset: int

    nodes: list[Element]


class StoryTextXMLLocator:
    """
    Maps a StoryTextLocation to XML nodes inside <StoryText>.
    """

    def locate(
        self,
        story_text_element: Element,
        location: StoryTextLocation,
    ) -> StoryTextXMLLocation | None:
        """
        Locate the XML nodes corresponding to a logical location.

        Only ITEXT nodes are mapped to StoryText segments.
        PARA nodes remain part of the XML node range because they
        represent characters in the logical text.
        """

        children = list(story_text_element)

        itext_nodes: list[Element] = []

        for child in children:

            if child.tag == "ITEXT":

                if not child.get("CH", ""):
                    continue

                itext_nodes.append(child)

        if not itext_nodes:
            return None

        #
        # Validate the segment indexes.
        #

        if location.start_segment >= len(itext_nodes):
            return None

        if location.end_segment >= len(itext_nodes):
            return None

        start_node = itext_nodes[location.start_segment]
        end_node = itext_nodes[location.end_segment]

        #
        # Find the actual XML indexes of the two ITEXT nodes.
        #

        start_node_index = children.index(start_node)
        end_node_index = children.index(end_node)

        #
        # Include every XML node between the first and last ITEXT.
        #
        # This intentionally includes <para> elements.
        #

        nodes = children[
            start_node_index:end_node_index + 1
        ]

        return StoryTextXMLLocation(
            start_node=start_node,
            end_node=end_node,
            start_node_index=start_node_index,
            end_node_index=end_node_index,
            start_offset=location.start_offset,
            end_offset=location.end_offset,
            nodes=nodes,
        )