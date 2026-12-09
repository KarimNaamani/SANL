from sanl.enums import NodeType, Severity
from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer


def test_unknown_reference():
    text = """
    Voir :

    [[REF
    label="figure_inconnue"
    ]]
    """

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    diagnostics = [
        diagnostic
        for diagnostic in document.diagnostics
        if diagnostic.code == "SANL101"
    ]

    assert len(diagnostics) == 1
    assert diagnostics[0].severity == Severity.ERROR