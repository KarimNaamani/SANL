from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.semantic.analyzer import SemanticAnalyzer


def build_document():
    figure_1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
    )

    table_1 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
    )

    equation_1 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "calculation",
            "caption": "Calcul",
        },
    )

    box_1 = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "warning",
            "caption": "Attention",
        },
    )

    figure_2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture-2",
            "caption": "Architecture détaillée",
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
            "label": "calculation",
        },
    )

    reference_box = Node(
        kind=NodeType.REF,
        attributes={
            "label": "warning",
        },
    )

    document = Document(
        nodes=[
            figure_1,
            table_1,
            equation_1,
            box_1,
            figure_2,
            reference_figure,
            reference_table,
            reference_equation,
            reference_box,
        ]
    )

    document.configuration.numbering_strategy = "chapter"

    SemanticAnalyzer().analyze(document)

    return document


def test_editorial_elements_keep_independent_numbers():
    document = build_document()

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
        "1.2",
    ]

    assert [node.number for node in tables] == [
        "1.1",
    ]

    assert [node.number for node in equations] == [
        "1.1",
    ]

    assert [node.number for node in boxes] == [
        "1.1",
    ]


def test_references_resolve_to_the_correct_editorial_elements():
    document = build_document()

    references = [
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    assert len(references) == 4

    assert references[0].target is document.nodes[0]
    assert references[1].target is document.nodes[1]
    assert references[2].target is document.nodes[2]
    assert references[3].target is document.nodes[3]


def test_references_preserve_the_target_number():
    document = build_document()

    references = [
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    assert references[0].target.number == "1.1"
    assert references[1].target.number == "1.1"
    assert references[2].target.number == "1.1"
    assert references[3].target.number == "1.1"


def test_reference_resolution_is_independent_of_editorial_type():
    document = build_document()

    references = [
        node
        for node in document.nodes
        if node.kind == NodeType.REF
    ]

    target_types = [
        reference.target.kind
        for reference in references
    ]

    assert target_types == [
        NodeType.FIGURE,
        NodeType.TABLE,
        NodeType.EQUATION,
        NodeType.BOX,
    ]


def test_semantic_analysis_is_idempotent_for_references_and_numbers():
    document = build_document()

    first_numbers = [
        (
            node.kind,
            node.number,
        )
        for node in document.nodes
        if node.kind
        in {
            NodeType.FIGURE,
            NodeType.TABLE,
            NodeType.EQUATION,
            NodeType.BOX,
        }
    ]

    first_targets = [
        reference.target
        for reference in document.nodes
        if reference.kind == NodeType.REF
    ]

    SemanticAnalyzer().analyze(document)

    second_numbers = [
        (
            node.kind,
            node.number,
        )
        for node in document.nodes
        if node.kind
        in {
            NodeType.FIGURE,
            NodeType.TABLE,
            NodeType.EQUATION,
            NodeType.BOX,
        }
    ]

    second_targets = [
        reference.target
        for reference in document.nodes
        if reference.kind == NodeType.REF
    ]

    assert second_numbers == first_numbers
    assert second_targets == first_targets