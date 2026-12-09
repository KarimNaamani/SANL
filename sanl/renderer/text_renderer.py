"""
SANL - Text renderer.

Renders the semantic SANL document into textual output.
"""

from __future__ import annotations

from ..enums import NodeType
from ..i18n.keys import TranslationKey
from ..i18n.translator import Translator
from ..model import Document, ListEntry, Node

class TextRenderer:
    """
    Render a SANL document as text.
    """

    LIST_TITLES = {
        NodeType.LIST_OF_FIGURES:
            TranslationKey.LIST_OF_FIGURES,
        NodeType.LIST_OF_TABLES:
            TranslationKey.LIST_OF_TABLES,
        NodeType.LIST_OF_EQUATIONS:
            TranslationKey.LIST_OF_EQUATIONS,
    }

    ELEMENT_TYPES = {
        NodeType.FIGURE: TranslationKey.FIGURE,
        NodeType.TABLE: TranslationKey.TABLE,
        NodeType.EQUATION: TranslationKey.EQUATION,
        NodeType.BOX: TranslationKey.BOX,
    }

    def __init__(self, language: str = "fr") -> None:
        """
        Create a text renderer.

        The default language is French. When rendering a Document,
        the document configuration language takes precedence.
        """

        self.translator = Translator(language)

    def render(self, document: Document) -> str:
        """
        Render the complete document as text.

        The language configured on the document is the source of truth.
        """

        self.translator = Translator(
            document.configuration.language
        )

        output: list[str] = []

        for node in document.nodes:
            rendered = self._render_node(node)

            if rendered:
                output.append(rendered)

        return "".join(output)

    def _render_node(self, node: Node) -> str:
        """
        Render a single semantic node.
        """

        if node.kind == NodeType.TEXT:
            return node.attributes.get("text", "")

        if node.kind == NodeType.REF:
            return self._render_reference(node)

        if node.kind in self.ELEMENT_TYPES:
            return self._render_element(node)

        if node.kind in self.LIST_TITLES:
            return self._render_list(node)

        if node.kind == NodeType.CHAPTER:
            return node.attributes.get("title", "")

        return ""

    def _render_element(self, node: Node) -> str:
        """
        Render a numbered editorial element.
        """

        prefix = self.translator.get(
            self.ELEMENT_TYPES[node.kind]
        )

        number = node.number
        caption = node.attributes.get(
            "caption",
            "",
        )

        if number is None:
            if caption:
                return f"{prefix} — {caption}"
            return prefix

        if caption:
            return f"{prefix} {number} — {caption}"

        return f"{prefix} {number}"

    def _render_reference(self, node: Node) -> str:
        """
        Render a reference to another editorial element.
        """

        target = node.target

        if target is None:
            return ""

        prefix = self.translator.element_name(
            target.kind
        )

        if target.number is None:
            return prefix

        return f"{prefix} {target.number}"

    def _render_list(self, node: Node) -> str:
        """
        Render an automatically generated list.
        """

        title_key = self.LIST_TITLES[node.kind]
        title = self.translator.get(title_key)

        entries = node.attributes.get(
            "entries",
            [],
        )

        lines = [title]

        for entry in entries:
            lines.append(
                self._render_list_entry(entry)
            )

        return "\n".join(lines)

    def _render_list_entry(
        self,
        entry: ListEntry,
    ) -> str:
        """
        Render one list entry.
        """

        if entry.page is None:
            return f"{entry.number}. {entry.caption}"

        return (
            f"{entry.number}. {entry.caption} "
            f"........ {entry.page}"
        )
