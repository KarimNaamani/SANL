"""
SANL - Numbering

Assign sequential numbers to document elements.
"""

from __future__ import annotations

from ..enums import NodeType


class Numbering:
    """
    Assign sequential numbers to numbered document elements.
    """

    NUMBERED_TYPES = {
        NodeType.FIGURE,
        NodeType.TABLE,
        NodeType.EQUATION,
        NodeType.BOX,
    }

    def process(self, document):
        """
        Number all valid supported document elements.
        """

        counters = {
            NodeType.FIGURE: 1,
            NodeType.TABLE: 1,
            NodeType.EQUATION: 1,
            NodeType.BOX: 1,
        }

        chapter = 0

        for node in document.nodes:

            #
            # Chapter handling
            #

            if node.kind == NodeType.CHAPTER:

                if document.configuration.numbering_strategy == "chapter":
                    chapter += 1

                    counters = {
                        NodeType.FIGURE: 1,
                        NodeType.TABLE: 1,
                        NodeType.EQUATION: 1,
                        NodeType.BOX: 1,
                    }

                continue

            #
            # Skip unsupported nodes
            #

            if node.kind not in self.NUMBERED_TYPES:
                continue

            #
            # Invalid elements do not receive or consume
            # an automatic number.
            #

            if not self._is_numberable(node):
                continue

            #
            # Explicit numbers are preserved and do not affect
            # automatic numbering.
            #

            if node.number_explicit:
                continue

            #
            # Global numbering
            #

            if document.configuration.numbering_strategy == "global":

                node.number = counters[node.kind]

            #
            # Chapter numbering
            #

            elif document.configuration.numbering_strategy == "chapter":

                current_chapter = chapter if chapter > 0 else 1

                node.number = (
                    f"{current_chapter}.{counters[node.kind]}"
                )

            counters[node.kind] += 1

    def _is_numberable(self, node) -> bool:
        """
        Return whether a document element contains the attributes
        required for publication numbering.
        """

        return (
            "label" in node.attributes
            and "caption" in node.attributes
        )