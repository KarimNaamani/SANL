"""
SANL - Validator

Validate semantic constraints.
"""

from __future__ import annotations

from ..diagnostics.factory import DiagnosticFactory
from ..enums import NodeType
from ..model import SourceLocation


class Validator:
    """
    Validate semantic constraints.
    """

    def validate(self, document):
        """
        Validate all supported document elements.
        """

        self._validate_configuration(document)

        for node in document.nodes:

            if node.kind == NodeType.FIGURE:
                self._validate_figure(node, document)

            elif node.kind == NodeType.TABLE:
                self._validate_table(node, document)

            elif node.kind == NodeType.EQUATION:
                self._validate_equation(node, document)

            elif node.kind == NodeType.BOX:
                self._validate_box(node, document)

            elif node.kind == NodeType.CHAPTER:
                self._validate_chapter(node, document)

    def _validate_figure(self, node, document):
        """
        Validate a figure node.
        """

        language = document.configuration.language

        if "label" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.figure_label_required(
                    node.location,
                    language,
                )
            )

        if "caption" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.figure_caption_required(
                    node.location,
                    language,
                )
            )

    def _validate_table(self, node, document):
        """
        Validate a table node.
        """

        language = document.configuration.language

        if "label" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.table_label_required(
                    node.location,
                    language,
                )
            )

        if "caption" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.table_caption_required(
                    node.location,
                    language,
                )
            )

    def _validate_equation(self, node, document):
        """
        Validate an equation node.
        """

        language = document.configuration.language

        if "label" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.equation_label_required(
                    node.location,
                    language,
                )
            )

        if "caption" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.equation_caption_required(
                    node.location,
                    language,
                )
            )

    def _validate_box(self, node, document):
        """
        Validate a box node.
        """

        language = document.configuration.language

        if "label" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.box_label_required(
                    node.location,
                    language,
                )
            )

        if "caption" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.box_caption_required(
                    node.location,
                    language,
                )
            )

    def _validate_chapter(self, node, document):
        """
        Validate a chapter node.
        """

        language = document.configuration.language

        if "label" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.chapter_label_required(
                    node.location,
                    language,
                )
            )

        if "title" not in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.chapter_title_required(
                    node.location,
                    language,
                )
            )

        if "number" in node.attributes:
            document.diagnostics.append(
                DiagnosticFactory.chapter_number_forbidden(
                    node.location,
                    language,
                )
            )

    def _validate_configuration(self, document):
        """
        Validate document configuration.
        """

        strategy = document.configuration.numbering_strategy
        language = document.configuration.language

        if strategy not in ("global", "chapter"):

            document.diagnostics.append(
                DiagnosticFactory.invalid_numbering_strategy(
                    strategy,
                    SourceLocation(),
                    language,
                )
            )