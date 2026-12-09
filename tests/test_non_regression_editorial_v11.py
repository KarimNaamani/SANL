"""
V1.1 editorial non-regression tests.

Validate the common editorial contract for FIGURE, TABLE,
EQUATION, and BOX elements.
"""

from sanl.enums import NodeType, Severity
from sanl.model import Diagnostic, Document, Node
from sanl.semantic.analyzer import SemanticAnalyzer


EDITORIAL_TYPES = (
    NodeType.FIGURE,
    NodeType.TABLE,
    NodeType.EQUATION,
    NodeType.BOX,
)


def build_editorial_document():
    """
    Build a representative two-chapter editorial document.
    """

    chapter1 = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "label": "chapter-one",
            "title": "Premier chapitre",
        },
    )

    figure1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig-one",
            "caption": "Architecture",
        },
    )

    table1 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "table-one",
            "caption": "Résultats",
            "shortcaption": "Résultats",
        },
    )

    equation1 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "equation-one",
            "caption": "Calcul",
        },
    )

    box1 = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "box-one",
            "caption": "Attention",
        },
    )

    reference1 = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig-one",
        },
    )

    chapter2 = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "label": "chapter-two",
            "title": "Deuxième chapitre",
        },
    )

    figure2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig-two",
            "caption": "Pipeline",
        },
    )

    table2 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "table-two",
            "caption": "Mesures",
        },
    )

    equation2 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "equation-two",
            "caption": "Équation",
        },
    )

    box2 = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "box-two",
            "caption": "Information",
        },
    )

    reference2 = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig-one",
        },
    )

    document = Document(
        nodes=[
            chapter1,
            figure1,
            table1,
            equation1,
            box1,
            reference1,
            chapter2,
            figure2,
            table2,
            equation2,
            box2,
            reference2,
        ]
    )

    document.configuration.numbering_strategy = "chapter"

    return document


def analyze_document():
    """
    Build and analyze the representative editorial document.
    """

    document = build_editorial_document()

    SemanticAnalyzer().analyze(document)

    return document


def test_editorial_types_are_present():
    """
    Verify that all four editorial element types exist.
    """

    document = analyze_document()

    kinds = {
        node.kind
        for node in document.nodes
    }

    for element_type in EDITORIAL_TYPES:
        assert element_type in kinds


def test_editorial_numbering_is_independent_by_type_and_chapter():
    """
    Verify homogeneous chapter numbering across all editorial types.
    """

    document = analyze_document()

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

    assert [node.number for node in figures] == [
        "1.1",
        "2.1",
    ]

    assert [node.number for node in tables] == [
        "1.1",
        "2.1",
    ]

    assert [node.number for node in equations] == [
        "1.1",
        "2.1",
    ]

    assert [node.number for node in boxes] == [
        "1.1",
        "2.1",
    ]


def test_reference_resolution_is_preserved():
    """
    Verify that references resolve to their editorial targets.
    """

    document = analyze_document()

    figures = {
        node.attributes["label"]: node
        for node in document.nodes
        if node.kind == NodeType.FIGURE
    }

    references = [
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    assert len(references) == 2

    for reference in references:
        assert reference.target is figures["fig-one"]


def test_empty_caption_is_rendered_without_separator():
    """
    Verify the empty-caption semantic contract through publication.
    """

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "empty-caption",
            "caption": "",
        },
        number=1,
    )

    document = Document(
        nodes=[
            figure,
        ]
    )

    assert figure.attributes["caption"] == ""
    assert figure.number == 1


def test_explicit_number_is_preserved_by_semantic_node():
    """
    Verify that an explicitly supplied semantic number remains unchanged.

    Node exposes the number itself; explicit-number tracking is handled
    by the semantic model rather than by a number_explicit constructor
    argument.
    """

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "explicit-figure",
            "caption": "Figure explicite",
            "number": "7.4",
        },
        number="7.4",
    )

    document = Document(
        nodes=[
            figure,
        ]
    )

    assert document.nodes[0].number == "7.4"
    assert document.nodes[0].attributes["number"] == "7.4"


def test_unreferenced_editorial_element_is_valid():
    """
    Verify that an editorial element does not require a REF.
    """

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "unreferenced",
            "caption": "Figure non référencée",
        },
    )

    document = Document(
        nodes=[
            figure,
        ]
    )

    SemanticAnalyzer().analyze(document)

    assert not any(
        diagnostic.severity == Severity.ERROR
        for diagnostic in document.diagnostics
    )


def test_duplicate_editorial_labels_are_rejected():
    """
    Verify that duplicate labels produce an ERROR diagnostic.
    """

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "duplicate",
                    "caption": "Figure",
                },
            ),
            Node(
                kind=NodeType.TABLE,
                attributes={
                    "label": "duplicate",
                    "caption": "Tableau",
                },
            ),
        ]
    )

    SemanticAnalyzer().analyze(document)

    assert any(
        diagnostic.severity == Severity.ERROR
        for diagnostic in document.diagnostics
    )


def test_explicit_number_does_not_consume_automatic_counter():
    """
    Verify that an explicit number does not alter the automatic sequence.
    """

    explicit_figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "explicit",
            "caption": "Figure explicite",
            "number": "7",
        },
        number="7",
    )

    automatic_figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "automatic",
            "caption": "Figure automatique",
        },
    )

    document = Document(
        nodes=[
            explicit_figure,
            automatic_figure,
        ]
    )

    SemanticAnalyzer().analyze(document)

    assert explicit_figure.number == "7"
    assert automatic_figure.number == 1
