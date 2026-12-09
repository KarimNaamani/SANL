"""
Tests B6.7 — Durcissement final du Publisher Scribus.

Ces tests vérifient des comportements qui doivent rester stables
dans un document Scribus réel contenant plusieurs StoryText.
"""

from xml.etree import ElementTree as ET

from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.sla_publisher import SLAPublisher


def create_sla_with_multiple_story_texts(path):
    """
    Create a minimal Scribus SLA containing two StoryText elements.

    Each StoryText contains one automatically numbered FIGURE marker.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">

    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la première figure."/>
        <para/>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT CH="caption=&quot;Première figure&quot;"/>
        <para/>
        <ITEXT CH="]]"/>
        <para/>
        <ITEXT CH="Après la première figure."/>
        <trail/>
    </StoryText>

    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la deuxième figure."/>
        <para/>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig2&quot;"/>
        <para/>
        <ITEXT CH="caption=&quot;Deuxième figure&quot;"/>
        <para/>
        <ITEXT CH="]]"/>
        <para/>
        <ITEXT CH="Après la deuxième figure."/>
        <trail/>
    </StoryText>

</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def get_published_story_texts(path):
    """
    Return the logical text of every StoryText in a published SLA.
    """

    tree = ET.parse(path)
    root = tree.getroot()

    result = []

    for story_text in root.iter("StoryText"):

        text = "".join(
            element.get("CH", "")
            for element in story_text
            if element.tag == "ITEXT"
        )

        result.append(text)

    return result


def test_publisher_numbers_figures_across_multiple_story_texts(
    tmp_path,
):
    """
    Automatic publication numbering must continue across
    multiple StoryText elements.

    Expected:

        first StoryText  -> Figure 1
        second StoryText -> Figure 2
    """

    source = (
        tmp_path /
        "multiple_story_texts.sla"
    )

    destination = (
        tmp_path /
        "multiple_story_texts_publie.sla"
    )

    create_sla_with_multiple_story_texts(
        source
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Première figure",
                },
            ),
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig2",
                    "caption": "Deuxième figure",
                },
            ),
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    story_texts = get_published_story_texts(
        destination
    )

    assert len(story_texts) == 2

    assert (
        "Figure 1 — Première figure"
        in story_texts[0]
    )

    assert (
        "Figure 2 — Deuxième figure"
        in story_texts[1]
    )


def test_publisher_does_not_leave_markers_in_multiple_story_texts(
    tmp_path,
):
    """
    No SANL marker must remain in any StoryText after publication.
    """

    source = (
        tmp_path /
        "multiple_story_texts.sla"
    )

    destination = (
        tmp_path /
        "multiple_story_texts_publie.sla"
    )

    create_sla_with_multiple_story_texts(
        source
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Première figure",
                },
            ),
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig2",
                    "caption": "Deuxième figure",
                },
            ),
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    story_texts = get_published_story_texts(
        destination
    )

    published_text = "".join(
        story_texts
    )

    assert "[[FIGURE" not in published_text

    assert (
        "Avant la première figure."
        in published_text
    )

    assert (
        "Après la première figure."
        in published_text
    )

    assert (
        "Avant la deuxième figure."
        in published_text
    )

    assert (
        "Après la deuxième figure."
        in published_text
    )