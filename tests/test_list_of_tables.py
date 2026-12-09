from sanl.model import Document, Node, NodeType
from sanl.semantic.list_generator import ListGenerator


def test_list_of_tables_contains_valid_tables():
    table_1 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab1",
            "caption": "Résultats",
        },
        number=1,
    )
    table_2 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab2",
            "caption": "Synthèse",
        },
        number=2,
    )

    list_node = Node(kind=NodeType.LIST_OF_TABLES)

    document = Document(
        nodes=[table_1, table_2, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 2

    assert entries[0].element_type == NodeType.TABLE
    assert entries[0].number == 1
    assert entries[0].label == "tab1"
    assert entries[0].caption == "Résultats"
    assert entries[0].target is table_1

    assert entries[1].element_type == NodeType.TABLE
    assert entries[1].number == 2
    assert entries[1].label == "tab2"
    assert entries[1].caption == "Synthèse"
    assert entries[1].target is table_2


def test_list_of_tables_uses_shortcaption_when_present():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab1",
            "caption": "Résultats détaillés du traitement",
            "shortcaption": "Résultats",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_TABLES)

    document = Document(
        nodes=[table, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Résultats"


def test_list_of_tables_falls_back_to_caption():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab1",
            "caption": "Résultats détaillés du traitement",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_TABLES)

    document = Document(
        nodes=[table, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Résultats détaillés du traitement"


def test_list_of_tables_skips_invalid_tables():
    valid_table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab1",
            "caption": "Résultats",
        },
        number=1,
    )

    invalid_table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab2",
        },
    )

    list_node = Node(kind=NodeType.LIST_OF_TABLES)

    document = Document(
        nodes=[valid_table, invalid_table, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].label == "tab1"


def test_multiple_list_of_tables_nodes_receive_same_entries():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "tab1",
            "caption": "Résultats",
        },
        number=1,
    )

    list_1 = Node(kind=NodeType.LIST_OF_TABLES)
    list_2 = Node(kind=NodeType.LIST_OF_TABLES)

    document = Document(
        nodes=[table, list_1, list_2]
    )

    ListGenerator().process(document)

    entries_1 = list_1.attributes["entries"]
    entries_2 = list_2.attributes["entries"]

    assert len(entries_1) == 1
    assert len(entries_2) == 1

    assert entries_1 is entries_2