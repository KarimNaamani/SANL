"""
SANL - Translation support.

Provides access to the translation catalogue selected by language.
"""

from __future__ import annotations

from ..enums import NodeType
from .de import TRANSLATIONS as DE_TRANSLATIONS
from .en import TRANSLATIONS as EN_TRANSLATIONS
from .es import TRANSLATIONS as ES_TRANSLATIONS
from .fr import TRANSLATIONS as FR_TRANSLATIONS
from .it import TRANSLATIONS as IT_TRANSLATIONS
from .keys import TranslationKey


class Translator:
    """
    Translate SANL-generated text for a selected language.
    """

    CATALOGUES = {
        "fr": FR_TRANSLATIONS,
        "en": EN_TRANSLATIONS,
        "de": DE_TRANSLATIONS,
        "es": ES_TRANSLATIONS,
        "it": IT_TRANSLATIONS,
    }

    def __init__(self, language: str = "fr") -> None:
        """
        Create a translator for the requested language.
        """

        if language not in self.CATALOGUES:
            raise ValueError(
                f"Unsupported language: {language!r}"
            )

        self.language = language
        self.translations = self.CATALOGUES[language]

    def get(self, key: TranslationKey) -> str:
        """
        Return the translation associated with a key.
        """

        return self.translations[key]

    def format(
        self,
        key: TranslationKey,
        **values: object,
    ) -> str:
        """
        Return a translated message with dynamic values substituted.
        """

        return self.get(key).format(**values)

    def element_name(
        self,
        node_type: NodeType,
    ) -> str:
        """
        Return the translated name of an editorial element type.
        """

        mapping = {
            NodeType.FIGURE: TranslationKey.FIGURE,
            NodeType.TABLE: TranslationKey.TABLE,
            NodeType.EQUATION: TranslationKey.EQUATION,
            NodeType.BOX: TranslationKey.BOX,
        }

        return self.get(mapping[node_type])