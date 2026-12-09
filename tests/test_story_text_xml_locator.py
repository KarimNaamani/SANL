"""
Tests for StoryTextXMLLocator.
"""

from xml.etree.ElementTree import fromstring

from sanl.renderer.story_text_locator import StoryTextLocator
from sanl.renderer.story_text_xml_locator import (
    StoryTextXMLLocator,
)
from sanl.renderer.story_text_reader import StoryTextReader


def test_locates_xml_nodes_across_multiple_itext_elements():

    xml = """
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant."/>
        <para/>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT CH="caption=&quot;Architecture Transformer&quot;"/>
        <para/>
        <ITEXT CH="]]"/>
        <para/>
        <ITEXT CH="Après."/>
        <trail/>
    </StoryText>
    """

    story_text_element = fromstring(xml)

    story_text = StoryTextReader().read(
        story_text_element
    )

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    logical_location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert logical_location is not None

    xml_location = StoryTextXMLLocator().locate(
        story_text_element,
        logical_location,
    )

    assert xml_location is not None

    assert xml_location.start_node.tag == "ITEXT"
    assert xml_location.end_node.tag == "ITEXT"

    assert xml_location.start_node.attrib["CH"] == "[[FIGURE"

    assert xml_location.end_node.attrib["CH"] == "]]"

    assert xml_location.start_node_index == 3
    assert xml_location.end_node_index == 9

    assert len(xml_location.nodes) == 7


def test_includes_para_nodes_between_marker_parts():

    xml = """
    <StoryText>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig1&quot;"/>
        <para ALIGN="1"/>
        <ITEXT CH="]]"/>
    </StoryText>
    """

    story_text_element = fromstring(xml)

    story_text = StoryTextReader().read(
        story_text_element
    )

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        ']]'
    )

    logical_location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert logical_location is not None

    xml_location = StoryTextXMLLocator().locate(
        story_text_element,
        logical_location,
    )

    assert xml_location is not None

    assert [
        node.tag
        for node in xml_location.nodes
    ] == [
        "ITEXT",
        "para",
        "ITEXT",
        "para",
        "ITEXT",
    ]


def test_preserves_start_and_end_offsets():

    xml = """
    <StoryText>
        <ITEXT CH="xxx[[REF]]yyy"/>
    </StoryText>
    """

    story_text_element = fromstring(xml)

    story_text = StoryTextReader().read(
        story_text_element
    )

    logical_location = StoryTextLocator().locate(
        story_text,
        "[[REF]]",
    )

    assert logical_location is not None

    xml_location = StoryTextXMLLocator().locate(
        story_text_element,
        logical_location,
    )

    assert xml_location is not None

    assert xml_location.start_offset == 3
    assert xml_location.end_offset == 10


def test_returns_none_when_segment_index_is_invalid():

    xml = """
    <StoryText>
        <ITEXT CH="Texte"/>
    </StoryText>
    """

    story_text_element = fromstring(xml)

    location = StoryTextLocator().locate(
        StoryTextReader().read(story_text_element),
        "Texte",
    )

    assert location is not None

    location.start_segment = 10

    xml_location = StoryTextXMLLocator().locate(
        story_text_element,
        location,
    )

    assert xml_location is None