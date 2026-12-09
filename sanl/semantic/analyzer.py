"""
SANL - Semantic Analyzer

Perform semantic analysis of a document.
"""

from __future__ import annotations

from ..diagnostics.factory import DiagnosticFactory
from ..enums import NodeType

from .list_generator import ListGenerator
from .numbering import Numbering
from .reference_resolver import ReferenceResolver
from .symbol_table import SymbolTable
from .validator import Validator


class SemanticAnalyzer:
    """
    Perform semantic analysis of a document.
    """

    def analyze(self, document):
        """
        Execute the complete semantic analysis pipeline.
        """

        symbols = SymbolTable()
        language = document.configuration.language

        #
        # Build the symbol table
        #

        for node in document.nodes:

            if node.kind not in (
                NodeType.FIGURE,
                NodeType.TABLE,
                NodeType.EQUATION,
                NodeType.BOX,
            ):
                continue

            label = node.attributes.get("label")

            #
            # Invalid element already reported by Validator
            #

            if label is None:
                continue

            if symbols.exists(label):

                document.diagnostics.append(
                    DiagnosticFactory.duplicate_label(
                        label,
                        node.location,
                        language,
                    )
                )

                continue

            symbols.add(label, node)

        #
        # Validate document
        #

        Validator().validate(document)

        #
        # Assign automatic numbering
        #

        Numbering().process(document)

        #
        # Resolve symbolic references
        #

        ReferenceResolver().process(
            document,
            symbols,
        )

        #
        # Generate automatic lists
        #

        ListGenerator().process(document)

        return symbols