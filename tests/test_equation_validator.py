from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer


def run_test(title: str, text: str):

    print("=" * 70)
    print(title)
    print("=" * 70)

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    SemanticAnalyzer().analyze(document)

    print(f"\nNodes : {len(document.nodes)}")
    print(f"Diagnostics : {len(document.diagnostics)}")
    print()

    if not document.diagnostics:

        print("Aucune erreur.")

    else:

        for diagnostic in document.diagnostics:

            print(
                f"{diagnostic.severity.name} "
                f"{diagnostic.code} : "
                f"{diagnostic.message}"
            )


good_document = """
[[EQUATION
label="einstein"
caption="Équation d'Einstein"
]]
"""


bad_document = """
[[EQUATION
caption="Équation d'Einstein"
]]
"""


run_test("Équation valide", good_document)

print()

run_test("Équation invalide", bad_document)