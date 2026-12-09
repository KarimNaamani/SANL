"""
SANL - Parser Tests
"""

from sanl.lexer import Lexer
from sanl.parser import Parser
from sanl.enums import NodeType


lexer = Lexer()
parser = Parser()


print("=== Text ===")

document = parser.parse(
    lexer.tokenize("Hello SANL.")
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.TEXT
assert document.nodes[0].attributes["text"] == "Hello SANL."

print("OK")


print("\n=== Figure ===")

document = parser.parse(
    lexer.tokenize(
        '[[FIGURE label="fig1" caption="Architecture"]]'
    )
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.FIGURE
assert document.nodes[0].attributes["label"] == "fig1"
assert document.nodes[0].attributes["caption"] == "Architecture"

print("OK")


print("\n=== Table ===")

document = parser.parse(
    lexer.tokenize(
        '[[TABLE label="tab1" caption="Performances"]]'
    )
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.TABLE
assert document.nodes[0].attributes["label"] == "tab1"
assert document.nodes[0].attributes["caption"] == "Performances"

print("OK")


print("\n=== Equation ===")

document = parser.parse(
    lexer.tokenize(
        '[[EQUATION label="eq1" caption="Attention"]]'
    )
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.EQUATION
assert document.nodes[0].attributes["label"] == "eq1"
assert document.nodes[0].attributes["caption"] == "Attention"

print("OK")


print("\n=== Box ===")

document = parser.parse(
    lexer.tokenize(
        '[[BOX label="box1" caption="Important"]]'
    )
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.BOX
assert document.nodes[0].attributes["label"] == "box1"
assert document.nodes[0].attributes["caption"] == "Important"

print("OK")


print("\n=== Reference ===")

document = parser.parse(
    lexer.tokenize(
        '[[REF label="fig1"]]'
    )
)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.REF
assert document.nodes[0].attributes["label"] == "fig1"

print("OK")


print("\n=== Automatic lists ===")

document = parser.parse(
    lexer.tokenize(
        """
[[LIST_OF_FIGURES]]

[[LIST_OF_TABLES]]

[[LIST_OF_EQUATIONS]]
"""
    )
)

assert len(document.nodes) == 7

assert document.nodes[0].kind == NodeType.TEXT
assert document.nodes[1].kind == NodeType.LIST_OF_FIGURES
assert document.nodes[2].kind == NodeType.TEXT
assert document.nodes[3].kind == NodeType.LIST_OF_TABLES
assert document.nodes[4].kind == NodeType.TEXT
assert document.nodes[5].kind == NodeType.LIST_OF_EQUATIONS
assert document.nodes[6].kind == NodeType.TEXT

print("OK")


print("\n=== Mixed document ===")

document = parser.parse(
    lexer.tokenize(
        """
Introduction.

[[FIGURE
label="fig1"
caption="Architecture"
]]

La figure est référencée par :

[[REF label="fig1"]]
"""
    )
)

assert len(document.nodes) == 5

assert document.nodes[0].kind == NodeType.TEXT
assert document.nodes[1].kind == NodeType.FIGURE
assert document.nodes[2].kind == NodeType.TEXT
assert document.nodes[3].kind == NodeType.REF
assert document.nodes[4].kind == NodeType.TEXT

assert document.nodes[1].attributes["label"] == "fig1"
assert document.nodes[3].attributes["label"] == "fig1"

print("OK")


print("\n=== EOF is not a node ===")

document = parser.parse(
    lexer.tokenize("")
)

assert len(document.nodes) == 0

print("OK")


print("\n=== All Parser tests passed ===")