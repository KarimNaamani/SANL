"""
SANL - Parser

Transforme une liste de tokens en Document SANL.
"""

from __future__ import annotations

from .model import (
    Document,
    Node,
)

from .tokens import (
    Token,
    TokenType,
)

from .enums import NodeType


class Parser:

    TOKEN_TO_NODE = {
        TokenType.CHAPTER: NodeType.CHAPTER,
        
        TokenType.FIGURE: NodeType.FIGURE,
        TokenType.TABLE: NodeType.TABLE,
        TokenType.EQUATION: NodeType.EQUATION,
        TokenType.BOX: NodeType.BOX,

        TokenType.REF: NodeType.REF,

        TokenType.LIST_OF_FIGURES: NodeType.LIST_OF_FIGURES,
        TokenType.LIST_OF_TABLES: NodeType.LIST_OF_TABLES,
        TokenType.LIST_OF_EQUATIONS: NodeType.LIST_OF_EQUATIONS,

    }

    def parse(self, tokens: list[Token]) -> Document:

        document = Document()

        for token in tokens:

            if token.kind == TokenType.TEXT:

                node = Node(
                      kind=NodeType.TEXT,
                      attributes={
                        "text": token.value
                    },
                )

                document.nodes.append(node)
            
                continue

            if token.kind == TokenType.EOF:
                break

            node_type = self.TOKEN_TO_NODE.get(token.kind)

            if node_type is None:
                continue

            node = Node(
                kind=node_type,
                attributes=token.attributes.copy(),
            )

            document.nodes.append(node)

        return document