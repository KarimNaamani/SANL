from pathlib import Path

from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.semantic.analyzer import SemanticAnalyzer
from sanl.renderer.text_renderer import TextRenderer


test_file = Path(__file__).parent / "data" / "integration.sanl"

text = test_file.read_text(encoding="utf-8")

lexer = Lexer()
parser = Parser()
analyzer = SemanticAnalyzer()
renderer = TextRenderer()

document = parser.parse(
    lexer.tokenize(text)
)

analyzer.analyze(document)

print("=" * 70)
print("RENDER")
print("=" * 70)
print()

print(renderer.render(document))

print()

print("=" * 70)
print("DIAGNOSTICS")
print("=" * 70)

print(f"Nombre de diagnostics : {len(document.diagnostics)}")
print()

for diagnostic in document.diagnostics:

    print(
        diagnostic.severity.name,
        diagnostic.code,
        diagnostic.message,
    )