"""
Tests for the SANL text renderer.
"""

from sanl.enums import NodeType
from sanl.model import Configuration, Document, ListEntry, Node
from sanl.renderer.text_renderer import TextRenderer


def make_document(
    language: str,
    nodes: list[Node],
) -> Document:
    """
    Build a document with the requested language.
    """

    return Document(
        nodes=nodes,
        configuration=Configuration(
            language=language,
        ),
    )


def test_figure_rendering_in_french():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    document = make_document(
        "fr",
        [figure],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Figure 1 — Architecture"


def test_figure_rendering_in_english():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    document = make_document(
        "en",
        [figure],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Figure 1 — Architecture"


def test_table_rendering_in_french():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
        number="1",
    )

    document = make_document(
        "fr",
        [table],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Tableau 1 — Résultats"


def test_table_rendering_in_english():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Results",
        },
        number="1",
    )

    document = make_document(
        "en",
        [table],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Table 1 — Results"


def test_equation_rendering_in_french():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formule",
        },
        number="1",
    )

    document = make_document(
        "fr",
        [equation],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Équation 1 — Formule"


def test_equation_rendering_in_english():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formula",
        },
        number="1",
    )

    document = make_document(
        "en",
        [equation],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Equation 1 — Formula"


def test_figure_reference_in_french():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "architecture",
        },
    )
    reference.target = figure

    document = make_document(
        "fr",
        [reference],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Figure 1"


def test_table_reference_in_english():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Results",
        },
        number="1",
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "results",
        },
    )
    reference.target = table

    document = make_document(
        "en",
        [reference],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Table 1"


def test_list_of_figures_in_french():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_FIGURES,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.FIGURE,
                    number=1,
                    label="architecture",
                    caption="Architecture",
                    target=figure,
                )
            ]
        },
    )

    document = make_document(
        "fr",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "Liste des figures\n"
        "1. Architecture"
    )


def test_list_of_figures_in_english():
    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "architecture",
            "caption": "Architecture",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_FIGURES,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.FIGURE,
                    number=1,
                    label="architecture",
                    caption="Architecture",
                    target=figure,
                )
            ]
        },
    )

    document = make_document(
        "en",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "List of Figures\n"
        "1. Architecture"
    )


def test_list_of_tables_in_french():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Résultats",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_TABLES,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.TABLE,
                    number=1,
                    label="results",
                    caption="Résultats",
                    target=table,
                )
            ]
        },
    )

    document = make_document(
        "fr",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "Liste des tableaux\n"
        "1. Résultats"
    )


def test_list_of_tables_in_english():
    table = Node(
        kind=NodeType.TABLE,
        attributes={
            "label": "results",
            "caption": "Results",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_TABLES,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.TABLE,
                    number=1,
                    label="results",
                    caption="Results",
                    target=table,
                )
            ]
        },
    )

    document = make_document(
        "en",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "List of Tables\n"
        "1. Results"
    )


def test_list_of_equations_in_french():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formule",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_EQUATIONS,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.EQUATION,
                    number=1,
                    label="formula",
                    caption="Formule",
                    target=equation,
                )
            ]
        },
    )

    document = make_document(
        "fr",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "Liste des équations\n"
        "1. Formule"
    )


def test_list_of_equations_in_english():
    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "formula",
            "caption": "Formula",
        },
        number="1",
    )

    list_node = Node(
        kind=NodeType.LIST_OF_EQUATIONS,
        attributes={
            "entries": [
                ListEntry(
                    element_type=NodeType.EQUATION,
                    number=1,
                    label="formula",
                    caption="Formula",
                    target=equation,
                )
            ]
        },
    )

    document = make_document(
        "en",
        [list_node],
    )

    rendered = TextRenderer().render(document)

    assert rendered == (
        "List of Equations\n"
        "1. Formula"
    )

def test_box_rendering_in_french():
    box = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
        number="1",
    )

    document = make_document(
        "fr",
        [box],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Encadré 1 — Informations importantes"


def test_box_rendering_in_english():
    box = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Important information",
        },
        number="1",
    )

    document = make_document(
        "en",
        [box],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Box 1 — Important information"


def test_box_reference_in_french():
    box = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
        number="1",
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "important",
        },
    )
    reference.target = box

    document = make_document(
        "fr",
        [reference],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Encadré 1"


def test_box_reference_in_english():
    box = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Important information",
        },
        number="1",
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "ref": "important",
        },
    )
    reference.target = box

    document = make_document(
        "en",
        [reference],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Box 1"


def test_box_rendering_without_number():
    box = Node(
        kind=NodeType.BOX,
        attributes={
            "label": "important",
            "caption": "Informations importantes",
        },
    )

    document = make_document(
        "fr",
        [box],
    )

    rendered = TextRenderer().render(document)

    assert rendered == "Encadré — Informations importantes"