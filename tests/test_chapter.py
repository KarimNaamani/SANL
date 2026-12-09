from sanl.enums import NodeType
from sanl.lexer import Lexer
from sanl.tokens import TokenType
from sanl.parser import Parser


print("=== Chapter node type ===")

assert NodeType.CHAPTER in NodeType

print("OK")


print("=== Chapter token type ===")

assert TokenType.CHAPTER in TokenType

print("OK")


print("=== Chapter lexer ===")

tokens = Lexer().tokenize(
    '[[CHAPTER label="chapter_1" title="Introduction"]]'
)

assert tokens[0].kind == TokenType.CHAPTER
assert tokens[0].attributes["label"] == "chapter_1"
assert tokens[0].attributes["title"] == "Introduction"

print("OK")

print("=== Chapter parser ===")

tokens = Lexer().tokenize(
    '[[CHAPTER label="chapter_1" title="Introduction"]]'
)

document = Parser().parse(tokens)

assert len(document.nodes) == 1
assert document.nodes[0].kind == NodeType.CHAPTER
assert document.nodes[0].attributes["label"] == "chapter_1"
assert document.nodes[0].attributes["title"] == "Introduction"

print("OK")

print("=== All Chapter tests passed ===")