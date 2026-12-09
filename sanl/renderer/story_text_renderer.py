"""
SANL - Scribus StoryText renderer.

Renders semantic SANL nodes into text suitable for insertion
into Scribus StoryText objects.
"""

from __future__ import annotations

from ..enums import NodeType
from ..i18n.keys import TranslationKey
from ..i18n.translator import Translator
from ..model import ListEntry, Node


class StoryTextRenderer:
    """
    Render SANL semantic nodes for Scribus StoryText.
    """

    LIST_TITLES = {
        NodeType.LIST_OF_FIGURES: TranslationKey.LIST_OF_FIGURES,
        NodeType.LIST_OF_TABLES: TranslationKey.LIST_OF_TABLES,
        NodeType.LIST_OF_EQUATIONS: TranslationKey.LIST_OF_EQUATIONS,
    }

    def __init__(self, language: str = "fr") -> None:
        """
        Create a StoryText renderer for the requested language.
        """

        self.translator = Translator(language)

    def render(
        self,
        node: Node,
        number: int | str | None = None,
        list_leader: str | None = "dot",
    ) -> str:
        """
        Render a semantic node.

        When number is supplied, it is used as the publication number
        for automatically numbered editorial elements.
        """

        if node.kind == NodeType.FIGURE:
            return self._render_element(node, NodeType.FIGURE, number)

        if node.kind == NodeType.TABLE:
            return self._render_element(node, NodeType.TABLE, number)

        if node.kind == NodeType.EQUATION:
            return self._render_element(node, NodeType.EQUATION, number)

        if node.kind == NodeType.BOX:
            return self._render_element(node, NodeType.BOX, number)

        if node.kind == NodeType.REF:
            return self._render_reference(node)

        if node.kind in self.LIST_TITLES:
            return self._render_list(node, list_leader)

        return ""

    def _render_element(
        self,
        node: Node,
        element_type: NodeType,
        number: int | str | None = None,
    ) -> str:
        """
        Render one numbered editorial element.
        """

        display_number = (
            node.number
            if number is None
            else number
        )

        prefix = self.translator.element_name(
            element_type
        )

        caption = node.attributes.get(
            "caption",
            "",
        )

        if display_number is None:
            if caption:
                return f"{prefix} — {caption}"
            return prefix

        if caption:
            return (
                f"{prefix} {display_number} — "
                f"{caption}"
            )

        return f"{prefix} {display_number}"

    def _render_reference(
        self,
        node: Node,
    ) -> str:
        """
        Render a reference to another semantic node.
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

    def _render_list(
        self,
        node: Node,
        list_leader: str | None = "dot",
    ) -> str:
        """
        Render an automatically generated list.
        """

        title = self.translator.get(
            self.LIST_TITLES[node.kind]
        )

        entries = node.attributes.get(
            "entries",
            [],
        )

        lines = [title]

        for entry in entries:
            lines.append(
                self._render_list_entry(entry, list_leader)
            )

        return "\n".join(lines)

    def _render_list_entry(
        self,
        entry: ListEntry,
        list_leader: str | None = "dot",
    ) -> str:
        """
        Render one list entry.
        """

        if entry.page is None:
            return f"{entry.number}. {entry.caption}"

        if list_leader == "none" or list_leader is None:
            return f"{entry.number}. {entry.caption} {entry.page}"

        return (
            f"{entry.number}. {entry.caption}"
            f" \t{entry.page}"
        )
