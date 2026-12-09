"""
Non-regression tests for homogeneous editorial rendering in SANL V1.1.
"""

from sanl.enums import NodeType
from sanl.model import Configuration, Document, Node
from sanl.renderer.story_text_renderer import StoryTextRenderer
from sanl.renderer.text_renderer import TextRenderer


EDITORIAL_CASES = (
    (
        NodeType.FIGURE,
        "Architecture",
        "Figure 1 — Architecture",
        "Figure 2.3 — Architecture",
        "Figure",
    ),
    (
        NodeType.TABLE,
        "Résultats",
        "Tableau 1 — Résultats",
        "Tableau 2.3 — Résultats",
        "Tableau",
    ),
    (
        NodeType.EQUATION,
        "Fonction de perte",
        "Équation 1 — Fonction de perte",
        "Équation 2.3 — Fonction de perte",
        "Équation",
    ),
    (
        NodeType.BOX,
        "Attention",
        "Encadré 1 — Attention",
        "Encadré 2.3 — Attention",
        "Encadré",
    ),
)


def make_document(
    language: str,
    node: Node,
) -> Document:
    """
    Build a document containing one editorial node.
    """

    return Document(
        nodes=[node],
        configuration=Configuration(
            language=language,
        ),
    )


def make_node(
    node_type: NodeType,
    caption: str,
    number: int | str | None = 1,
) -> Node:
    """
    Build one editorial node with stable semantic attributes.
    """

    return Node(
        kind=node_type,
        attributes={
            "label": f"label-{node_type.value}",
            "caption": caption,
        },
        number=number,
    )


def test_text_renderer_uses_homogeneous_editorial_format():
    """Verify the normative rendering of all editorial element types."""

    for node_type, caption, expected, _, _ in EDITORIAL_CASES:
        document = make_document(
            "fr",
            make_node(node_type, caption),
        )

        assert TextRenderer().render(document) == expected


def test_story_text_renderer_matches_text_renderer():
    """Verify that StoryText rendering matches TextRenderer semantics."""

    for node_type, caption, expected, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, caption)
        document = make_document("fr", node)

        text_result = TextRenderer().render(document)
        story_result = StoryTextRenderer("fr").render(node)

        assert text_result == expected
        assert story_result == expected
        assert story_result == text_result


def test_empty_caption_renders_only_type_and_number():
    """Verify the empty-caption form for all editorial element types."""

    expected = {
        NodeType.FIGURE: "Figure 1",
        NodeType.TABLE: "Tableau 1",
        NodeType.EQUATION: "Équation 1",
        NodeType.BOX: "Encadré 1",
    }

    for node_type, _, _, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, "")
        document = make_document("fr", node)

        assert TextRenderer().render(document) == expected[node_type]
        assert StoryTextRenderer("fr").render(node) == expected[node_type]


def test_missing_number_renders_type_and_caption():
    """Verify the rendering of an editorial element without a number."""

    expected = {
        NodeType.FIGURE: "Figure — Architecture",
        NodeType.TABLE: "Tableau — Résultats",
        NodeType.EQUATION: "Équation — Fonction de perte",
        NodeType.BOX: "Encadré — Attention",
    }

    for node_type, caption, _, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, caption, number=None)
        document = make_document("fr", node)

        assert TextRenderer().render(document) == expected[node_type]
        assert StoryTextRenderer("fr").render(node) == expected[node_type]


def test_missing_number_and_empty_caption_render_only_type():
    """Verify the rendering of an unnumbered editorial element without a caption."""

    expected = {
        NodeType.FIGURE: "Figure",
        NodeType.TABLE: "Tableau",
        NodeType.EQUATION: "Équation",
        NodeType.BOX: "Encadré",
    }

    for node_type, _, _, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, "", number=None)
        document = make_document("fr", node)

        assert TextRenderer().render(document) == expected[node_type]
        assert StoryTextRenderer("fr").render(node) == expected[node_type]


def test_chapter_number_is_rendered_without_modification():
    """Verify that a chapter-aware number is preserved by both renderers."""

    for node_type, caption, _, expected, _ in EDITORIAL_CASES:
        node = make_node(node_type, caption, number="2.3")
        document = make_document("fr", node)

        assert TextRenderer().render(document) == expected
        assert StoryTextRenderer("fr").render(node) == expected


def test_english_translation_is_homogeneous():
    """Verify the English type names while preserving number and caption."""

    expected = {
        NodeType.FIGURE: "Figure 1 — Architecture",
        NodeType.TABLE: "Table 1 — Results",
        NodeType.EQUATION: "Equation 1 — Loss function",
        NodeType.BOX: "Box 1 — Attention",
    }

    captions = {
        NodeType.FIGURE: "Architecture",
        NodeType.TABLE: "Results",
        NodeType.EQUATION: "Loss function",
        NodeType.BOX: "Attention",
    }

    for node_type, _, _, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, captions[node_type])
        document = make_document("en", node)

        assert TextRenderer().render(document) == expected[node_type]
        assert StoryTextRenderer("en").render(node) == expected[node_type]


def test_number_and_caption_are_preserved_across_languages():
    """Verify that only the editorial type name changes with language."""

    for node_type, caption, _, _, _ in EDITORIAL_CASES:
        node = make_node(node_type, caption, number="3.4")

        french_document = make_document("fr", node)
        french = TextRenderer().render(french_document)
        english = StoryTextRenderer("en").render(node)

        assert "3.4" in french
        assert "3.4" in english
        assert caption in french
        assert caption in english


def test_all_editorial_types_use_the_same_structural_pattern():
    """Verify type, number, separator, and caption consistency."""

    for node_type, caption, _, _, prefix in EDITORIAL_CASES:
        node = make_node(node_type, caption, number="4.2")
        document = make_document("fr", node)

        text_result = TextRenderer().render(document)
        story_result = StoryTextRenderer("fr").render(node)

        expected = f"{prefix} 4.2 — {caption}"

        assert text_result == expected
        assert story_result == expected