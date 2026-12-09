"""
Tests for TABLE semantic validation.

TABLE validation must:

- accept a correctly formed table;
- report SANL003 when the ``label`` attribute is missing;
- report SANL004 when the ``caption`` attribute is missing;
- report both diagnostics when both attributes are missing;
- continue analyzing a valid table after an invalid table;
- report diagnostics independently for multiple invalid tables.
"""

from sanl.enums import Severity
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


def table_diagnostics(document):
    """Return validation diagnostics related to TABLE nodes."""

    return [
        diagnostic
        for diagnostic in document.diagnostics
        if diagnostic.code in {"SANL003", "SANL004"}
    ]


def test_valid_table_produces_no_diagnostic():
    """A TABLE with both label and caption is valid."""

    document = analyze(
        """
        [[TABLE
        label="performances"
        caption="Résultats des performances"
        ]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert diagnostics == []


def test_table_without_label_produces_sanl003():
    """A TABLE without a label produces SANL003."""

    document = analyze(
        """
        [[TABLE
        caption="Résultats des performances"
        ]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert len(diagnostics) == 1

    diagnostic = diagnostics[0]

    assert diagnostic.code == "SANL003"
    assert diagnostic.severity == Severity.ERROR


def test_table_without_caption_produces_sanl004():
    """A TABLE without a caption produces SANL004."""

    document = analyze(
        """
        [[TABLE
        label="performances"
        ]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert len(diagnostics) == 1

    diagnostic = diagnostics[0]

    assert diagnostic.code == "SANL004"
    assert diagnostic.severity == Severity.ERROR


def test_table_without_label_and_caption_produces_two_diagnostics():
    """A TABLE without label and caption produces two diagnostics."""

    document = analyze(
        """
        [[TABLE]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert len(diagnostics) == 2

    assert [diagnostic.code for diagnostic in diagnostics] == [
        "SANL003",
        "SANL004",
    ]

    assert all(
        diagnostic.severity == Severity.ERROR
        for diagnostic in diagnostics
    )


def test_invalid_table_does_not_hide_following_valid_table():
    """
    An invalid TABLE must not prevent a following valid TABLE
    from being analyzed.
    """

    document = analyze(
        """
        [[TABLE
        caption="Tableau invalide"
        ]]

        [[TABLE
        label="tab2"
        caption="Tableau valide"
        ]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert len(diagnostics) == 1
    assert diagnostics[0].code == "SANL003"

    tables = [
        node
        for node in document.nodes
        if node.kind.name == "TABLE"
    ]

    assert len(tables) == 2

    assert tables[1].attributes == {
        "label": "tab2",
        "caption": "Tableau valide",
    }


def test_multiple_invalid_tables_produce_independent_diagnostics():
    """
    Multiple invalid TABLE nodes must produce independent diagnostics.
    """

    document = analyze(
        """
        [[TABLE
        caption="Tableau sans label"
        ]]

        [[TABLE
        label="tab2"
        ]]

        [[TABLE]]
        """
    )

    diagnostics = table_diagnostics(document)

    assert len(diagnostics) == 4

    assert [diagnostic.code for diagnostic in diagnostics] == [
        "SANL003",
        "SANL004",
        "SANL003",
        "SANL004",
    ]