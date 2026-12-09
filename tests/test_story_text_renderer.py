"""
Tests for the Scribus StoryText renderer.
"""

import pytest

from sanl.enums import NodeType
from sanl.renderer.story_text_renderer import StoryTextRenderer
from sanl.model import Node


def test_figure_rendering_in_french():
    node = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(
        node,
        1,
    ) == "Figure 1 — Architecture"


def test_figure_rendering_in_english():
    node = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
    )

    renderer = StoryTextRenderer("en")

    assert renderer.render(
        node,
        1,
    ) == "Figure 1 — Architecture"


def test_table_rendering_in_french():
    node = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(
        node,
        1,
    ) == "Tableau 1 — Résultats"


def test_table_rendering_in_english():
    node = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Results",
        },
    )

    renderer = StoryTextRenderer("en")

    assert renderer.render(
        node,
        1,
    ) == "Table 1 — Results"


def test_equation_rendering_in_french():
    node = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formule",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(
        node,
        1,
    ) == "Équation 1 — Formule"


def test_equation_rendering_in_english():
    node = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formula",
        },
    )

    renderer = StoryTextRenderer("en")

    assert renderer.render(
        node,
        1,
    ) == "Equation 1 — Formula"


def test_figure_reference_in_french():
    target = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "architecture",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("fr")

    assert renderer.render(node) == "Figure 1"


def test_figure_reference_in_english():
    target = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "architecture",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("en")

    assert renderer.render(node) == "Figure 1"


def test_table_reference_in_french():
    target = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "results",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("fr")

    assert renderer.render(node) == "Tableau 1"


def test_table_reference_in_english():
    target = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Results",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "results",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("en")

    assert renderer.render(node) == "Table 1"


def test_equation_reference_in_french():
    target = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formule",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "formula",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("fr")

    assert renderer.render(node) == "Équation 1"


def test_equation_reference_in_english():
    target = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formula",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "formula",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("en")

    assert renderer.render(node) == "Equation 1"


def test_default_story_text_language_is_french():
    renderer = StoryTextRenderer()

    node = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
    )

    assert renderer.render(
        node,
        1,
    ) == "Tableau 1 — Résultats"


def test_unknown_story_text_language_is_rejected():
    with pytest.raises(
        ValueError,
        match="Unsupported language",
    ):
        StoryTextRenderer("xx")

def test_box_rendering_in_french():
    node = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(
        node,
        1,
    ) == "Encadré 1 — Informations importantes"


def test_box_rendering_in_english():
    node = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Important information",
        },
    )

    renderer = StoryTextRenderer("en")

    assert renderer.render(
        node,
        1,
    ) == "Box 1 — Important information"


def test_box_rendering_with_explicit_chapter_number():
    node = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(
        node,
        "2.3",
    ) == "Encadré 2.3 — Informations importantes"


def test_box_rendering_without_number():
    node = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(node) == (
        "Encadré — Informations importantes"
    )


def test_box_reference_in_french():
    target = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "important",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("fr")

    assert renderer.render(node) == "Encadré 1"


def test_box_reference_in_english():
    target = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Important information",
        },
        number="1",
    )

    node = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "important",
        },
    )
    node.target = target

    renderer = StoryTextRenderer("en")

    assert renderer.render(node) == "Box 1"

def test_editorial_elements_render_without_separator_when_caption_is_empty():
    expected = {
        NodeType.FIGURE: "Figure 1",
        NodeType.TABLE: "Tableau 1",
        NodeType.EQUATION: "Équation 1",
        NodeType.BOX: "Encadré 1",
    }

    renderer = StoryTextRenderer("fr")

    for node_type, expected_text in expected.items():
        node = Node(
            kind=node_type,
            attributes={
                "label": f"test:{node_type.name.lower()}",
                "caption": "",
            },
        )

        assert renderer.render(
            node,
            1,
        ) == expected_text

def test_list_of_figures_rendering_matches_text_list_format():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture complète",
        },
        number="1.1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_FIGURES,
        attributes={
            "entries": [],
        },
    )

    from sanl.model import ListEntry

    list_node.attributes["entries"] = [
        ListEntry(
            element_type=NodeType.FIGURE,
            number="1.1",
            label="architecture",
            caption="Architecture complète",
            target=figure,
        )
    ]

    renderer = StoryTextRenderer("fr")

    assert renderer.render(list_node) == (
        "Liste des figures\n"
        "1.1. Architecture complète"
    )


def test_list_of_tables_rendering_uses_page_when_present():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
        number="2.1",
    )

    from sanl.model import ListEntry

    list_node = Node(
        kind=NodeType.LIST_OF_TABLES,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.TABLE,
                    number="2.1",
                    label="results",
                    caption="Résultats",
                    target=table,
                    page="12",
                )
            ],
        },
    )

    renderer = StoryTextRenderer("fr")

    assert renderer.render(list_node) == (
        "Liste des tableaux\n"
        "2.1. Résultats \t12"
    )
