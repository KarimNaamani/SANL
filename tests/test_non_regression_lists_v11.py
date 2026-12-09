from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.story_text_renderer import StoryTextRenderer
from sanl.semantic.analyzer import SemanticAnalyzer
from sanl.semantic.list_generator import ListGenerator

def build_document():
    figure_1 = Node(
    kind=NodeType.FIGURE,
    attributes={
    "label": "figure-1",
    "caption": "Architecture générale",
    },
    )

    figure_2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "figure-2",
            "caption": "Architecture détaillée",
            "shortcaption": "Architecture détaillée",
        },
    )

    table_1 = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "table-1",
            "caption": "Résultats complets",
            "shortcaption": "Résultats",
        },
    )

    equation_1 = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "equation-1",
            "caption": "Fonction de perte",
        },
    )

    box_1 = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "box-1",
            "caption": "Attention",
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
            figure_1,
            figure_2,
            table_1,
            equation_1,
            box_1,
            figure_list,
            table_list,
            equation_list,
        ]
    )

    document.configuration.numbering_strategy = "chapter"

    SemanticAnalyzer().analyze(document)

    ListGenerator().process(document)

    return document

def get_node(document, node_type):
    return next(
    node
    for node in document.nodes
    if node.kind == node_type
    )

def test_list_of_figures_contains_figures_in_document_order():
    document = build_document()

    figure_list = get_node(
        document,
        NodeType.LIST_OF_FIGURES,
    )

    entries = figure_list.attributes["entries"]

    assert [entry.label for entry in entries] == [
        "figure-1",
        "figure-2",
    ]

def test_list_of_figures_uses_shortcaption_when_available():
    document = build_document()

    figure_list = get_node(
        document,
        NodeType.LIST_OF_FIGURES,
    )

    entries = figure_list.attributes["entries"]

    assert entries[0].caption == "Architecture générale"
    assert entries[1].caption == "Architecture détaillée"

def test_list_of_tables_uses_shortcaption():
    document = build_document()

    table_list = get_node(
        document,
        NodeType.LIST_OF_TABLES,
    )

    entries = table_list.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].caption == "Résultats"

def test_list_of_equations_contains_equations():
    document = build_document()

    equation_list = get_node(
        document,
        NodeType.LIST_OF_EQUATIONS,
    )

    entries = equation_list.attributes["entries"]

    assert len(entries) == 1
    assert entries[0].label == "equation-1"
    assert entries[0].caption == "Fonction de perte"

def test_boxes_are_not_in_automatic_lists():
    document = build_document()

    for list_type in (
        NodeType.LIST_OF_FIGURES,
        NodeType.LIST_OF_TABLES,
        NodeType.LIST_OF_EQUATIONS,
    ):
        list_node = get_node(document, list_type)

        entries = list_node.attributes["entries"]

        assert all(
            entry.element_type != NodeType.BOX
            for entry in entries
        )

def test_list_entries_keep_semantic_numbers():
    document = build_document()

    figure_list = get_node(
        document,
        NodeType.LIST_OF_FIGURES,
    )

    table_list = get_node(
        document,
        NodeType.LIST_OF_TABLES,
    )

    equation_list = get_node(
        document,
        NodeType.LIST_OF_EQUATIONS,
    )

    assert [
        entry.number
        for entry in figure_list.attributes["entries"]
    ] == [
        "1.1",
        "1.2",
    ]

    assert [
        entry.number
        for entry in table_list.attributes["entries"]
    ] == [
        "1.1",
    ]

    assert [
        entry.number
        for entry in equation_list.attributes["entries"]
    ] == [
        "1.1",
    ]

def test_story_text_renderer_uses_normative_list_format():
    document = build_document()

    figure_list = get_node(
        document,
        NodeType.LIST_OF_FIGURES,
    )

    table_list = get_node(
        document,
        NodeType.LIST_OF_TABLES,
    )

    equation_list = get_node(
        document,
        NodeType.LIST_OF_EQUATIONS,
    )

    renderer = StoryTextRenderer()

    figure_text = renderer.render(figure_list)
    table_text = renderer.render(table_list)
    equation_text = renderer.render(equation_list)

    assert figure_text == (
        "Liste des figures\n"
        "1.1. Architecture générale\n"
        "1.2. Architecture détaillée"
    )

    assert table_text == (
        "Liste des tableaux\n"
        "1.1. Résultats"
    )

    assert equation_text == (
        "Liste des équations\n"
        "1.1. Fonction de perte"
    )

def test_story_text_renderer_adds_page_suffix_when_available():
    document = build_document()

    figure_list = get_node(
        document,
        NodeType.LIST_OF_FIGURES,
    )

    entries = figure_list.attributes["entries"]

    entries[0].page = "12"
    entries[1].page = "18"

    renderer = StoryTextRenderer()

    text = renderer.render(figure_list)

    assert text == (
        "Liste des figures\n"
        "1.1. Architecture générale \t12\n"
        "1.2. Architecture détaillée \t18"
    )

def test_list_generation_is_idempotent():
    document = build_document()

    first_lists = {}

    for list_type in (
        NodeType.LIST_OF_FIGURES,
        NodeType.LIST_OF_TABLES,
        NodeType.LIST_OF_EQUATIONS,
    ):
        list_node = get_node(document, list_type)

        first_lists[list_type] = [
            (
                entry.number,
                entry.label,
                entry.caption,
                entry.page,
            )
            for entry in list_node.attributes["entries"]
        ]

    ListGenerator().process(document)

    second_lists = {}

    for list_type in (
        NodeType.LIST_OF_FIGURES,
        NodeType.LIST_OF_TABLES,
        NodeType.LIST_OF_EQUATIONS,
    ):
        list_node = get_node(document, list_type)

        second_lists[list_type] = [
            (
                entry.number,
                entry.label,
                entry.caption,
                entry.page,
            )
            for entry in list_node.attributes["entries"]
        ]

    assert second_lists == first_lists

