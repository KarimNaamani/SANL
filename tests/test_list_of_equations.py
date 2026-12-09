from sanl.model import Document, Node, NodeType
from sanl.semantic.list_generator import ListGenerator


def test_list_of_equations_contains_valid_equations():
    equation_1 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq1",
            "caption": "Équation principale",
        },
        number=1,
    )
    equation_2 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq2",
            "caption": "Équation secondaire",
        },
        number=2,
    )

    list_node = Node(kind=NodeType.LIST_OF_EQUATIONS)

    document = Document(
        nodes=[equation_1, equation_2, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 2

    assert entries[0].element_type == NodeType.EQUATION
    assert entries[0].number == 1
    assert entries[0].label == "eq1"
    assert entries[0].caption == "Équation principale"
    assert entries[0].target is equation_1

    assert entries[1].element_type == NodeType.EQUATION
    assert entries[1].number == 2
    assert entries[1].label == "eq2"
    assert entries[1].caption == "Équation secondaire"
    assert entries[1].target is equation_2


def test_list_of_equations_uses_shortcaption_when_present():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq1",
            "caption": "Équation complète du calcul",
            "shortcaption": "Calcul principal",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_EQUATIONS)

    document = Document(
        nodes=[equation, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Calcul principal"


def test_list_of_equations_falls_back_to_caption():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq1",
            "caption": "Équation complète du calcul",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_EQUATIONS)

    document = Document(
        nodes=[equation, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Équation complète du calcul"


def test_list_of_equations_skips_invalid_equations():
    valid_equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq1",
            "caption": "Équation principale",
        },
        number=1,
    )

    invalid_equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq2",
        },
    )

    list_node = Node(kind=NodeType.LIST_OF_EQUATIONS)

    document = Document(
        nodes=[valid_equation, invalid_equation, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].label == "eq1"


def test_multiple_list_of_equations_nodes_receive_same_entries():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "eq1",
            "caption": "Équation principale",
        },
        number=1,
    )

    list_1 = Node(kind=NodeType.LIST_OF_EQUATIONS)
    list_2 = Node(kind=NodeType.LIST_OF_EQUATIONS)

    document = Document(
        nodes=[equation, list_1, list_2]
    )

    ListGenerator().process(document)

    entries_1 = list_1.attributes["entries"]
    entries_2 = list_2.attributes["entries"]

    assert len(entries_1) == 1
    assert len(entries_2) == 1

    assert entries_1 is entries_2