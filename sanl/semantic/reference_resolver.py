"""
SANL - Reference Resolver

Resolve symbolic references.
"""

from __future__ import annotations

from ..diagnostics.factory import DiagnosticFactory
from ..enums import NodeType


class ReferenceResolver:
    """
    Resolve symbolic references.
    """

    def process(self, document, symbols):
        """
        Resolve all document references.
        """

        language = document.configuration.language

        for node in document.nodes:

            if node.kind != NodeType.REF:
                continue

            label = node.attributes.get("label")

            #
            # Invalid reference already reported by Validator
            #

            if label is None:
                continue

            if symbols.exists(label):

                node.target = symbols.get(label)

            else:

                document.diagnostics.append(
                    DiagnosticFactory.unknown_reference(
                        label,
                        node.location,
                        language,
                    )
                )