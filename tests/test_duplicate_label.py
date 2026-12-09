from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer


text = """
[[FIGURE
label="transformer"
caption="Première figure"
]]

[[FIGURE
label="transformer"
caption="Deuxième figure"
]]
"""


lexer = Lexer()
parser = Parser()
analyzer = SemanticAnalyzer()

document = parser.parse(
    lexer.tokenize(text)
)

analyzer.analyze(document)

print(f"Diagnostics : {len(document.diagnostics)}")
print()

for diagnostic in document.diagnostics:

    print(f"{diagnostic.severity.name} {diagnostic.code}")
    print(diagnostic.message)