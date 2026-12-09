from sanl.model import Document, Node, NodeType
from sanl.semantic.list_generator import ListGenerator


def test_list_of_figures_contains_valid_figures():
    figure_1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture",
        },
        number=1,
    )
    figure_2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig2",
            "caption": "Pipeline",
        },
        number=2,
    )

    list_node = Node(kind=NodeType.LIST_OF_FIGURES)

    document = Document(
        nodes=[figure_1, figure_2, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 2

    assert entries[0].element_type == NodeType.FIGURE
    assert entries[0].number == 1
    assert entries[0].label == "fig1"
    assert entries[0].caption == "Architecture"
    assert entries[0].target is figure_1

    assert entries[1].element_type == NodeType.FIGURE
    assert entries[1].number == 2
    assert entries[1].label == "fig2"
    assert entries[1].caption == "Pipeline"
    assert entries[1].target is figure_2


def test_list_of_figures_uses_shortcaption_when_present():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture complète du système",
            "shortcaption": "Architecture",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_FIGURES)

    document = Document(
        nodes=[figure, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Architecture"


def test_list_of_figures_falls_back_to_caption():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture complète du système",
        },
        number=1,
    )

    list_node = Node(kind=NodeType.LIST_OF_FIGURES)

    document = Document(
        nodes=[figure, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Architecture complète du système"


def test_list_of_figures_skips_invalid_figures():
    valid_figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture",
        },
        number=1,
    )

    invalid_figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig2",
        },
    )

    list_node = Node(kind=NodeType.LIST_OF_FIGURES)

    document = Document(
        nodes=[valid_figure, invalid_figure, list_node]
    )

    ListGenerator().process(document)

    entries = list_node.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].label == "fig1"


def test_multiple_list_of_figures_nodes_receive_same_entries():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture",
        },
        number=1,
    )

    list_1 = Node(kind=NodeType.LIST_OF_FIGURES)
    list_2 = Node(kind=NodeType.LIST_OF_FIGURES)

    document = Document(
        nodes=[figure, list_1, list_2]
    )

    ListGenerator().process(document)

    entries_1 = list_1.attributes["entries"]
    entries_2 = list_2.attributes["entries"]

    assert len(entries_1) == 1
    assert len(entries_2) == 1

    assert entries_1 is entries_2