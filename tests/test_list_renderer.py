from sanl.model import Document, ListEntry, Node, NodeType
from sanl.renderer.text_renderer import TextRenderer
from sanl.semantic.list_generator import ListGenerator


def render_document(nodes: list[Node]) -> str:
    """
    Render a document containing the supplied nodes.
    """
    renderer = TextRenderer()
    document = Document(nodes=nodes)

    return renderer.render(document)


def make_element(
    element_type: NodeType,
    number: str,
    label: str,
    caption: str,
    shortcaption: str | None = None,
) -> Node:
    """
    Create a numbered editorial element node.
    """
    attributes = {
        "label": label,
        "caption": caption,
    }

    if shortcaption is not None:
        attributes["shortcaption"] = shortcaption

    return Node(
        kind=element_type,
        attributes=attributes,
        number=number,
    )


def make_list(list_type: NodeType, entries: list[ListEntry]) -> Node:
    """
    Create a list node with predefined entries.
    """
    return Node(
        kind=list_type,
        attributes={"entries": entries},
    )


def generate_entries(nodes: list[Node]) -> list[ListEntry]:
    """
    Generate automatic list entries from editorial element nodes.
    """
    document = Document(nodes=nodes)
    ListGenerator().process(document)

    for node in document.nodes:
        if node.kind in (
            NodeType.LIST_OF_FIGURES,
            NodeType.LIST_OF_TABLES,
            NodeType.LIST_OF_EQUATIONS,
        ):
            return node.attributes["entries"]

    return []


def test_render_list_of_figures():
    entries = [
        ListEntry(
            element_type=NodeType.FIGURE,
            number="1",
            label="transformer",
            caption="Architecture Transformer",
            target=None,
        ),
        ListEntry(
            element_type=NodeType.FIGURE,
            number="2",
            label="llm",
            caption="Architecture LLM",
            target=None,
        ),
    ]

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_FIGURES, entries),
        ]
    )

    result = render_document(document.nodes)

    assert "Liste des figures" in result
    assert "1. Architecture Transformer" in result
    assert "2. Architecture LLM" in result


def test_render_list_of_tables():
    entries = [
        ListEntry(
            element_type=NodeType.TABLE,
            number="1",
            label="results",
            caption="Résultats",
            target=None,
        ),
        ListEntry(
            element_type=NodeType.TABLE,
            number="2",
            label="summary",
            caption="Synthèse",
            target=None,
        ),
    ]

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_TABLES, entries),
        ]
    )

    result = render_document(document.nodes)

    assert "Liste des tableaux" in result
    assert "1. Résultats" in result
    assert "2. Synthèse" in result


def test_render_list_of_equations():
    entries = [
        ListEntry(
            element_type=NodeType.EQUATION,
            number="1",
            label="eq1",
            caption="Équation principale",
            target=None,
        ),
        ListEntry(
            element_type=NodeType.EQUATION,
            number="2",
            label="eq2",
            caption="Équation secondaire",
            target=None,
        ),
    ]

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_EQUATIONS, entries),
        ]
    )

    result = render_document(document.nodes)

    assert "Liste des équations" in result
    assert "1. Équation principale" in result
    assert "2. Équation secondaire" in result


def test_render_list_uses_shortcaption_for_figures():
    figure = make_element(
        NodeType.FIGURE,
        "1",
        "fig1",
        "Architecture complète du système",
        "Architecture",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_FIGURES,
        attributes={},
    )

    entries = generate_entries([figure, list_node])
    list_node.attributes["entries"] = entries

    result = render_document([list_node])

    assert "1. Architecture" in result
    assert "Architecture complète du système" not in result


def test_render_list_uses_shortcaption_for_tables():
    table = make_element(
        NodeType.TABLE,
        "1",
        "tab1",
        "Résultats détaillés du traitement",
        "Résultats",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_TABLES,
        attributes={},
    )

    entries = generate_entries([table, list_node])
    list_node.attributes["entries"] = entries

    result = render_document([list_node])

    assert "1. Résultats" in result
    assert "Résultats détaillés du traitement" not in result


def test_render_list_uses_shortcaption_for_equations():
    equation = make_element(
        NodeType.EQUATION,
        "1",
        "eq1",
        "Équation complète du calcul",
        "Calcul principal",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_EQUATIONS,
        attributes={},
    )

    entries = generate_entries([equation, list_node])
    list_node.attributes["entries"] = entries

    result = render_document([list_node])

    assert "1. Calcul principal" in result
    assert "Équation complète du calcul" not in result


def test_render_empty_list():
    list_node = make_list(NodeType.LIST_OF_FIGURES, [])

    result = render_document([list_node])

    assert "Liste des figures" in result


def test_render_list_contains_only_matching_element_type():
    entries = [
        ListEntry(
            element_type=NodeType.FIGURE,
            number="1",
            label="fig1",
            caption="Architecture",
            target=None,
        ),
    ]

    list_node = make_list(NodeType.LIST_OF_FIGURES, entries)

    result = render_document([list_node])

    assert "1. Architecture" in result
    assert "Tableau 1 — Résultats" not in result


def test_render_list_preserves_element_order():
    entries = [
        ListEntry(
            element_type=NodeType.FIGURE,
            number="1",
            label="fig1",
            caption="Première figure",
            target=None,
        ),
        ListEntry(
            element_type=NodeType.FIGURE,
            number="2",
            label="fig2",
            caption="Deuxième figure",
            target=None,
        ),
        ListEntry(
            element_type=NodeType.FIGURE,
            number="3",
            label="fig3",
            caption="Troisième figure",
            target=None,
        ),
    ]

    list_node = make_list(NodeType.LIST_OF_FIGURES, entries)

    result = render_document([list_node])

    first = result.index("1. Première figure")
    second = result.index("2. Deuxième figure")
    third = result.index("3. Troisième figure")

    assert first < second < third


def test_render_multiple_lists():
    figure_entries = [
        ListEntry(
            element_type=NodeType.FIGURE,
            number="1",
            label="fig1",
            caption="Architecture",
            target=None,
        ),
    ]

    table_entries = [
        ListEntry(
            element_type=NodeType.TABLE,
            number="1",
            label="tab1",
            caption="Résultats",
            target=None,
        ),
    ]

    equation_entries = [
        ListEntry(
            element_type=NodeType.EQUATION,
            number="1",
            label="eq1",
            caption="Calcul",
            target=None,
        ),
    ]

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_FIGURES, figure_entries),
            make_list(NodeType.LIST_OF_TABLES, table_entries),
            make_list(NodeType.LIST_OF_EQUATIONS, equation_entries),
        ]
    )

    result = render_document(document.nodes)

    assert "Liste des figures" in result
    assert "1. Architecture" in result

    assert "Liste des tableaux" in result
    assert "1. Résultats" in result

    assert "Liste des équations" in result
    assert "1. Calcul" in result


def test_render_list_entry_uses_number_caption_and_page():
    entry = ListEntry(
        element_type=NodeType.FIGURE,
        number="3",
        label="fig3",
        caption="Architecture",
        target=None,
        page="27",
    )

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_FIGURES, [entry]),
        ]
    )

    result = render_document(document.nodes)

    assert "3. Architecture ........ 27" in result
    assert "Figure 3" not in result


def test_render_list_entry_omits_type_when_page_is_missing():
    entry = ListEntry(
        element_type=NodeType.TABLE,
        number="2",
        label="tab2",
        caption="Résultats",
        target=None,
    )

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_TABLES, [entry]),
        ]
    )

    result = render_document(document.nodes)

    assert "2. Résultats" in result
    assert "Tableau 2" not in result


def test_render_list_entry_includes_page_without_element_type():
    entry = ListEntry(
        element_type=NodeType.FIGURE,
        number="3",
        label="fig3",
        caption="Architecture",
        target=None,
        page="27",
    )

    document = Document(
        nodes=[
            make_list(NodeType.LIST_OF_FIGURES, [entry]),
        ]
    )

    result = render_document(document.nodes)

    assert "3. Architecture ........ 27" in result
    assert "Figure 3" not in result
