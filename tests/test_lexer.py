"""
SANL - Lexer Tests
"""

from sanl.lexer import Lexer
from sanl.tokens import TokenType


lexer = Lexer()


print("=== Text ===")

tokens = lexer.tokenize("Hello SANL.")

assert len(tokens) == 2
assert tokens[0].kind == TokenType.TEXT
assert tokens[0].value == "Hello SANL."
assert tokens[1].kind == TokenType.EOF

print("OK")


print("\n=== Figure ===")

tokens = lexer.tokenize(
    '[[FIGURE label="fig1" caption="Architecture"]]'
)

assert len(tokens) == 2
assert tokens[0].kind == TokenType.FIGURE
assert tokens[0].attributes["label"] == "fig1"
assert tokens[0].attributes["caption"] == "Architecture"
assert tokens[1].kind == TokenType.EOF

print("OK")


print("\n=== Multiple tags ===")

text = """
Introduction.

[[FIGURE
label="fig1"
caption="Architecture"
]]

[[TABLE
label="tab1"
caption="Performances"
]]

[[EQUATION
label="eq1"
caption="Attention"
]]
"""

tokens = lexer.tokenize(text)

assert tokens[0].kind == TokenType.TEXT
assert tokens[1].kind == TokenType.FIGURE
assert tokens[2].kind == TokenType.TEXT
assert tokens[3].kind == TokenType.TABLE
assert tokens[4].kind == TokenType.TEXT
assert tokens[5].kind == TokenType.EQUATION
assert tokens[6].kind == TokenType.TEXT
assert tokens[7].kind == TokenType.EOF

print("OK")


print("\n=== Reference ===")

tokens = lexer.tokenize(
    '[[REF label="fig1"]]'
)

assert tokens[0].kind == TokenType.REF
assert tokens[0].attributes["label"] == "fig1"

print("OK")


print("\n=== Automatic lists ===")

tokens = lexer.tokenize(
    """
[[LIST_OF_FIGURES]]

[[LIST_OF_TABLES]]

[[LIST_OF_EQUATIONS]]
"""
)

assert tokens[0].kind == TokenType.TEXT
assert tokens[1].kind == TokenType.LIST_OF_FIGURES
assert tokens[2].kind == TokenType.TEXT
assert tokens[3].kind == TokenType.LIST_OF_TABLES
assert tokens[4].kind == TokenType.TEXT
assert tokens[5].kind == TokenType.LIST_OF_EQUATIONS
assert tokens[6].kind == TokenType.TEXT
assert tokens[7].kind == TokenType.EOF

print("OK")


print("\n=== Escaped quotes ===")

tokens = lexer.tokenize(
    r'[[FIGURE label="fig1" caption="Une \"grande\" figure"]]'
)

assert tokens[0].kind == TokenType.FIGURE
assert tokens[0].attributes["label"] == "fig1"
assert tokens[0].attributes["caption"] == 'Une "grande" figure'

print("OK")


print("\n=== Unknown tag ===")

tokens = lexer.tokenize(
    "[[UNKNOWN value=\"test\"]]"
)

assert tokens[0].kind == TokenType.TEXT
assert tokens[0].value == '[[UNKNOWN value="test"]]'
assert tokens[1].kind == TokenType.EOF

print("OK")


print("\n=== Case insensitive tag ===")

tokens = lexer.tokenize(
    '[[figure label="fig1"]]'
)

assert tokens[0].kind == TokenType.FIGURE
assert tokens[0].attributes["label"] == "fig1"

print("OK")


print("\n=== All Lexer tests passed ===")