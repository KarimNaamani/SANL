"""
Test du Validator SANL.
"""

from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer


def run_test(title: str, text: str):

    print("=" * 70)
    print(title)
    print("=" * 70)

    lexer = Lexer()
    parser = Parser()
    analyzer = SemanticAnalyzer()

    tokens = lexer.tokenize(text)

    document = parser.parse(tokens)

    analyzer.analyze(document)

    print()

    print("Nodes :", len(document.nodes))

    print("Diagnostics :", len(document.diagnostics))

    if document.diagnostics:

        print()

        for diagnostic in document.diagnostics:

            print(
                f"{diagnostic.severity.name} "
                f"{diagnostic.code} : "
                f"{diagnostic.message}"
            )

    else:

        print("Aucune erreur.")

    print()


#
# ------------------------------------------------------------------
#

good_document = """
[[FIGURE
label="transformer"
caption="Architecture Transformer"
]]
"""

bad_document = """
[[FIGURE
caption="Figure sans label"
]]
"""

run_test("Document valide", good_document)

run_test("Document invalide", bad_document)