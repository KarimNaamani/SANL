"""
SANL - Scribus StoryText Reader

Lit un élément <StoryText> Scribus et reconstruit le texte logique
tout en conservant le contexte de présentation Scribus.

Le lecteur ne tente pas d'interpréter les attributs Scribus.
Ils sont conservés tels quels.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from xml.etree.ElementTree import Element


@dataclass(slots=True)
class StoryTextSegment:
    """
    Portion de texte provenant d'un élément <ITEXT>.

    Les attributs Scribus sont conservés sans interprétation.
    """

    text: str

    itext_attributes: dict[str, str] = field(default_factory=dict)

    paragraph_attributes: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class StoryText:
    """
    Représentation logique d'un <StoryText> Scribus.
    """

    text: str

    segments: list[StoryTextSegment] = field(default_factory=list)


class StoryTextReader:
    """
    Reconstitue le texte logique d'un élément <StoryText> Scribus.

    Règles :

    - <ITEXT CH="..."> ajoute son contenu au texte.
    - <para ...> ajoute un retour chariot \\r.
    - Les attributs du dernier <para> deviennent le contexte
      de paragraphe du texte suivant.
    - Les attributs de chaque <ITEXT> sont conservés intégralement.
    - Les éléments Scribus inconnus sont ignorés pour la reconstruction
      du texte, mais ne provoquent aucune erreur.
    """

    def read(self, story_text_element: Element) -> StoryText:
        """
        Lit un élément <StoryText> et retourne sa représentation logique.
        """

        text_parts: list[str] = []
        segments: list[StoryTextSegment] = []

        paragraph_attributes: dict[str, str] = {}

        for child in story_text_element:

            if child.tag == "ITEXT":

                text = child.attrib.get("CH", "")

                if not text:
                    continue

                itext_attributes = dict(child.attrib)

                text_parts.append(text)

                segments.append(
                    StoryTextSegment(
                        text=text,
                        itext_attributes=itext_attributes,
                        paragraph_attributes=dict(
                            paragraph_attributes
                        ),
                    )
                )

            elif child.tag == "para":

                text_parts.append("\r")

                paragraph_attributes = dict(child.attrib)

            else:
                #
                # Éléments Scribus tels que DefaultStyle, trail, etc.
                #
                # Ils ne produisent pas de texte logique.
                #

                continue

        return StoryText(
            text="".join(text_parts),
            segments=segments,
        )