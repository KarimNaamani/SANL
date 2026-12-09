"""
Tests for TABLE numbering.
"""

from sanl.enums import NodeType
from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer


def analyze(text: str):
    """Analyze a SANL document and return the resulting document."""

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    return document


def tables(document):
    """Return TABLE nodes from the document."""

    return [
        node
        for node in document.nodes
        if node.kind == NodeType.TABLE
    ]


def test_tables_are_numbered_sequentially():
    """Tables receive sequential numbers starting at one."""

    document = analyze(
        """
        [[TABLE
        label="perf"
        caption="Performances"
        ]]

        [[TABLE
        label="cout"
        caption="Coûts"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 2
    assert table_nodes[0].number == 1
    assert table_nodes[1].number == 2


def test_first_table_number_is_one():
    """The first table receives number one."""

    document = analyze(
        """
        [[TABLE
        label="perf"
        caption="Performances"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 1
    assert table_nodes[0].number == 1


def test_table_numbers_are_independent_of_figures():
    """
    TABLE numbering is independent of FIGURE numbering.
    """

    document = analyze(
        """
        [[FIGURE
        label="fig1"
        caption="Première figure"
        ]]

        [[TABLE
        label="tab1"
        caption="Premier tableau"
        ]]

        [[FIGURE
        label="fig2"
        caption="Deuxième figure"
        ]]

        [[TABLE
        label="tab2"
        caption="Deuxième tableau"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 2
    assert table_nodes[0].number == 1
    assert table_nodes[1].number == 2


def test_invalid_table_does_not_consume_a_number():
    """
    An invalid TABLE must not consume a publication number.
    """

    document = analyze(
        """
        [[TABLE
        caption="Tableau invalide"
        ]]

        [[TABLE
        label="tab1"
        caption="Premier tableau valide"
        ]]

        [[TABLE
        label="tab2"
        caption="Deuxième tableau valide"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 3

    assert table_nodes[0].number is None
    assert table_nodes[1].number == 1
    assert table_nodes[2].number == 2


def test_explicit_table_number_is_preserved():
    """
    An explicitly supplied table number must be preserved.
    """

    document = analyze(
        """
        [[TABLE
        label="tab1"
        caption="Tableau explicite"
        number="5"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 1
    assert table_nodes[0].number == "5"
    assert table_nodes[0].number_explicit is True


def test_explicit_table_number_does_not_change_automatic_numbering():
    """
    An explicit table number must not alter the automatic numbering
    sequence of subsequent tables.
    """

    document = analyze(
        """
        [[TABLE
        label="tab1"
        caption="Tableau explicite"
        number="5"
        ]]

        [[TABLE
        label="tab2"
        caption="Tableau automatique"
        ]]

        [[TABLE
        label="tab3"
        caption="Deuxième tableau automatique"
        ]]
        """
    )

    table_nodes = tables(document)

    assert len(table_nodes) == 3

    assert table_nodes[0].number == "5"
    assert table_nodes[0].number_explicit is True

    assert table_nodes[1].number == 1
    assert table_nodes[1].number_explicit is False

    assert table_nodes[2].number == 2
    assert table_nodes[2].number_explicit is False