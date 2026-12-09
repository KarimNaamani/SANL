"""
SANL - Automatic Lists

Generate automatic document lists.
"""

from __future__ import annotations

from ..enums import NodeType
from ..model import ListEntry


class ListGenerator:
    """
    Generate automatic lists for document elements.
    """

    LIST_MAPPING = {

        NodeType.LIST_OF_FIGURES: NodeType.FIGURE,

        NodeType.LIST_OF_TABLES: NodeType.TABLE,

        NodeType.LIST_OF_EQUATIONS: NodeType.EQUATION,

    }

    def process(self, document):
        """
        Generate all automatic lists.
        """

        #
        # Process each supported list type
        #

        for list_type, element_type in self.LIST_MAPPING.items():

            entries = []

            #
            # Collect matching document elements
            #

            for node in document.nodes:

                if node.kind != element_type:
                    continue

                label = node.attributes.get("label")
                caption = node.attributes.get(
                    "shortcaption",
                    node.attributes.get("caption")
                )

                #
                # Invalid element already reported by Validator
                #

                if label is None or caption is None:
                    continue

                entries.append(

                    ListEntry(

                        element_type=node.kind,

                        number=node.number,

                        label=label,

                        caption=caption,

                        target=node,

                        page=node.attributes.get("page"),

                    )

                )

            #
            # Populate automatic list nodes
            #

            for node in document.nodes:

                if node.kind != list_type:
                    continue

                node.attributes["entries"] = entries