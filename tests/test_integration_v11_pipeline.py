"""
SANL - V1.1 integration pipeline tests.

Validate the complete semantic pipeline from document analysis
through numbering, references, automatic lists, and text rendering.
"""

from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.text_renderer import TextRenderer
from sanl.renderer.story_text_renderer import StoryTextRenderer
from sanl.semantic.analyzer import SemanticAnalyzer
from sanl.semantic.list_generator import ListGenerator


def build_document() -> Document:
    """
    Build a representative V1.1 document.
    """

    chapter_1 = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "title": "Architecture",
        },
    )

    figure_1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture générale",
        },
    )

    table_1 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
            "shortcaption": "Résultats",
        },
    )

    equation_1 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "loss",
            "caption": "Fonction de perte",
        },
    )

    box_1 = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "warning",
            "caption": "Attention",
        },
    )

    reference_figure = Node(
        kind=NodeType.REF,
        attributes={
            "label": "architecture",
        },
    )

    reference_table = Node(
        kind=NodeType.REF,
        attributes={
            "label": "results",
        },
    )

    reference_equation = Node(
        kind=NodeType.REF,
        attributes={
            "label": "loss",
        },
    )

    reference_box = Node(
        kind=NodeType.REF,
        attributes={
            "label": "warning",
        },
    )

    chapter_2 = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "title": "Déploiement",
        },
    )

    figure_2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "deployment",
            "caption": "Chaîne de déploiement",
        },
    )

    figure_list = Node(
        kind=NodeType.LIST_OF_FIGURES,
    )

    table_list = Node(
        kind=NodeType.LIST_OF_TABLES,
    )

    equation_list = Node(
        kind=NodeType.LIST_OF_EQUATIONS,
    )

    document = Document(
        nodes=[
            chapter_1,
            figure_1,
            table_1,
            equation_1,
            box_1,
            reference_figure,
            reference_table,
            reference_equation,
            reference_box,
            chapter_2,
            figure_2,
            figure_list,
            table_list,
            equation_list,
        ]
    )

    document.configuration.numbering_strategy = "chapter"

    return document


def analyze_document(document: Document) -> None:
    """
    Run the complete semantic processing required by V1.1.
    """

    SemanticAnalyzer().analyze(document)
    ListGenerator().process(document)


def test_complete_v11_pipeline_preserves_editorial_numbers():
    """
    Verify chapter-aware numbering for all editorial element types.
    """

    document = build_document()

    analyze_document(document)

    figures = [
        node
        for node in document.nodes
        if node.kind == NodeType.FIGURE
    ]

    tables = [
        node
        for node in document.nodes
        if node.kind == NodeType.TABLE
    ]

    equations = [
        node
        for node in document.nodes
        if node.kind == NodeType.EQUATION
    ]

    boxes = [
        node
        for node in document.nodes
        if node.kind == NodeType.BOX
    ]

    assert [node.number for node in figures] == ["1.1", "2.1"]
    assert [node.number for node in tables] == ["1.1"]
    assert [node.number for node in equations] == ["1.1"]
    assert [node.number for node in boxes] == ["1.1"]


def test_complete_v11_pipeline_resolves_all_references():
    """
    Verify that all editorial references resolve to their targets.
    """

    document = build_document()

    analyze_document(document)

    references = [
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    assert len(references) == 4

    assert references[0].target is document.nodes[1]
    assert references[1].target is document.nodes[2]
    assert references[2].target is document.nodes[3]
    assert references[3].target is document.nodes[4]


def test_complete_v11_pipeline_generates_automatic_lists():
    """
    Verify that automatic lists contain the expected editorial elements.
    """

    document = build_document()

    analyze_document(document)

    figure_list = next(
        node
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_FIGURES
    )

    table_list = next(
        node
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_TABLES
    )

    equation_list = next(
        node
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_EQUATIONS
    )

    assert [
        entry.number
        for entry in figure_list.attributes["entries"]
    ] == ["1.1", "2.1"]

    assert [
        entry.caption
        for entry in table_list.attributes["entries"]
    ] == ["Résultats"]

    assert [
        entry.caption
        for entry in equation_list.attributes["entries"]
    ] == ["Fonction de perte"]


def test_complete_v11_pipeline_renders_text_consistently():
    """
    Verify that the final TextRenderer output contains
    all expected editorial renderings and references.
    """

    document = build_document()

    analyze_document(document)

    rendered = TextRenderer().render(document)

    assert "Figure 1.1 — Architecture générale" in rendered
    assert "Tableau 1.1 — Résultats" in rendered
    assert "Équation 1.1 — Fonction de perte" in rendered
    assert "Encadré 1.1 — Attention" in rendered

    assert "Figure 1.1" in rendered
    assert "Tableau 1.1" in rendered
    assert "Équation 1.1" in rendered
    assert "Encadré 1.1" in rendered


def test_complete_v11_pipeline_story_text_matches_editorial_semantics():
    """
    Verify StoryTextRenderer produces the same editorial semantics
    as TextRenderer for the representative elements.
    """

    document = build_document()

    analyze_document(document)

    renderer = StoryTextRenderer("fr")

    figures = [
        node
        for node in document.nodes
        if node.kind == NodeType.FIGURE
    ]

    tables = [
        node
        for node in document.nodes
        if node.kind == NodeType.TABLE
    ]

    equations = [
        node
        for node in document.nodes
        if node.kind == NodeType.EQUATION
    ]

    boxes = [
        node
        for node in document.nodes
        if node.kind == NodeType.BOX
    ]

    assert renderer.render(figures[0]) == (
        "Figure 1.1 — Architecture générale"
    )

    assert renderer.render(figures[1]) == (
        "Figure 2.1 — Chaîne de déploiement"
    )

    assert renderer.render(tables[0]) == (
        "Tableau 1.1 — Résultats"
    )

    assert renderer.render(equations[0]) == (
        "Équation 1.1 — Fonction de perte"
    )

    assert renderer.render(boxes[0]) == (
        "Encadré 1.1 — Attention"
    )


def test_complete_v11_pipeline_is_idempotent():
    """
    Verify that running the complete semantic pipeline twice
    does not change the semantic result.
    """

    document = build_document()

    analyze_document(document)

    first_numbers = [
        node.number
        for node in document.nodes
        if node.kind in {
            NodeType.FIGURE,
            NodeType.TABLE,
            NodeType.EQUATION,
            NodeType.BOX,
        }
    ]

    first_targets = [
        node.target
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    first_figure_entries = [
        (
            entry.number,
            entry.label,
            entry.caption,
        )
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_FIGURES
        for entry in node.attributes["entries"]
    ]

    analyze_document(document)

    second_numbers = [
        node.number
        for node in document.nodes
        if node.kind in {
            NodeType.FIGURE,
            NodeType.TABLE,
            NodeType.EQUATION,
            NodeType.BOX,
        }
    ]

    second_targets = [
        node.target
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    second_figure_entries = [
        (
            entry.number,
            entry.label,
            entry.caption,
        )
        for node in document.nodes
        if node.kind == NodeType.LIST_OF_FIGURES
        for entry in node.attributes["entries"]
    ]

    assert second_numbers == first_numbers
    assert second_targets == first_targets
    assert second_figure_entries == first_figure_entries
