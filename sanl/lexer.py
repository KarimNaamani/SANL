"""
SANL - Lexer

Transforme un texte SANL en une liste de tokens.
"""

from __future__ import annotations

import re

from .tokens import Token, TokenType


class Lexer:

    TAG_PATTERN = re.compile(r"\[\[(.*?)\]\]", re.DOTALL)

    ATTRIBUTE_PATTERN = re.compile(
        r'([A-Za-z_][A-Za-z0-9_-]*)\s*=\s*"((?:\\.|[^"])*)"'
    )

    def tokenize(self, text: str) -> list[Token]:

        tokens: list[Token] = []

        position = 0

        for match in self.TAG_PATTERN.finditer(text):

            start = match.start()
            end = match.end()

            # Texte avant la balise
            if start > position:
                tokens.append(
                    Token(
                        kind=TokenType.TEXT,
                        value=text[position:start],
                    )
                )

            tag = match.group(1).strip()

            tokens.append(self._parse_tag(tag))

            position = end

        # Texte restant
        if position < len(text):
            tokens.append(
                Token(
                    kind=TokenType.TEXT,
                    value=text[position:],
                )
            )

        tokens.append(Token(kind=TokenType.EOF))

        return tokens

    def _parse_tag(self, tag: str) -> Token:

        parts = tag.split(maxsplit=1)

        name = parts[0].upper()

        attributes_text = ""

        if len(parts) == 2:
            attributes_text = parts[1]

        mapping = {
            "CHAPTER": TokenType.CHAPTER,
            "FIGURE": TokenType.FIGURE,
            "TABLE": TokenType.TABLE,
            "EQUATION": TokenType.EQUATION,
            "BOX": TokenType.BOX,
            "REF": TokenType.REF,
            "LIST_OF_FIGURES": TokenType.LIST_OF_FIGURES,
            "LIST_OF_TABLES": TokenType.LIST_OF_TABLES,
            "LIST_OF_EQUATIONS": TokenType.LIST_OF_EQUATIONS,
        }

        token_type = mapping.get(name)

        if token_type is None:
            return Token(
                kind=TokenType.TEXT,
                value=f"[[{tag}]]",
            )

        attributes = {}

        for match in self.ATTRIBUTE_PATTERN.finditer(attributes_text):

            key = match.group(1)

            value = match.group(2)

            value = value.replace(r"\"", '"')

            value = value.replace(r"\\", "\\")

            attributes[key] = value

        return Token(
            kind=token_type,
            attributes=attributes,
        )