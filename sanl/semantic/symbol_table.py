"""
SANL - Symbol Table

Gestion des symboles du document (labels).
"""

from __future__ import annotations

from ..model import Node


class SymbolTable:
    """
    Table des symboles SANL.

    Associe un label à un Node.
    """

    def __init__(self):

        self._symbols: dict[str, Node] = {}

    def add(self, label: str, node: Node) -> None:
        """
         Ajoute un symbole.

         Lève une exception si le label existe déjà.
          """

        if label in self._symbols:
          raise ValueError(f"Duplicate label: '{label}'")

        self._symbols[label] = node

    def exists(self, label: str) -> bool:
        """
        Retourne True si le label existe.
        """

        return label in self._symbols

    def get(self, label: str) -> Node | None:
        """
        Recherche un symbole.
        """

        return self._symbols.get(label)

    def items(self):
        """
        Itérateur sur les symboles.
        """

        return self._symbols.items()

    def clear(self) -> None:
        """
        Vide complètement la table.
        """

        self._symbols.clear()

    def __len__(self) -> int:

        return len(self._symbols)

    def __contains__(self, label: str) -> bool:

        return label in self._symbols