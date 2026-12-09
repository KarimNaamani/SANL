"""
Tests for StoryTextLocator.
"""

from xml.etree.ElementTree import fromstring

from sanl.renderer.story_text_locator import StoryTextLocator
from sanl.renderer.story_text_reader import StoryTextReader


def read_story_text(xml: str):
    """
    Parse a StoryText XML fragment and read it.
    """

    return StoryTextReader().read(
        fromstring(xml)
    )


def test_locates_marker_inside_one_segment():

    xml = """
    <StoryText>
        <ITEXT CH="Avant [[REF label=&quot;fig1&quot;]] après."/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    marker = '[[REF label="fig1"]]'

    location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert location is not None

    assert story_text.text == (
        'Avant [[REF label="fig1"]] après.'
    )

    assert location.start == 6
    assert location.end == 26

    assert location.start_segment == 0
    assert location.end_segment == 0

    assert location.start_offset == 6
    assert location.end_offset == 26


def test_locates_marker_across_multiple_segments():

    xml = """
    <StoryText>
        <ITEXT CH="Avant "/>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT CH="caption=&quot;Architecture Transformer&quot;"/>
        <para/>
        <ITEXT CH="]]"/>
        <ITEXT CH=" après."/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert location is not None

    assert story_text.text[location.start:location.end] == marker

    assert location.start_segment == 1
    assert location.end_segment == 4

    assert location.start_offset == 0
    assert location.end_offset == 2


def test_locates_marker_with_text_before_and_after():

    xml = """
    <StoryText>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para/>
        <ITEXT CH="[[FIGURE"/>
        <para/>
        <ITEXT CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT CH="caption=&quot;Architecture Transformer&quot;"/>
        <para/>
        <ITEXT CH="]]"/>
        <para/>
        <para/>
        <ITEXT CH="Après la figure."/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert location is not None

    assert story_text.text[location.start:location.end] == marker

    assert location.start_segment == 1
    assert location.end_segment == 4

    assert location.start_offset == 0
    assert location.end_offset == 2


def test_returns_none_when_marker_is_absent():

    xml = """
    <StoryText>
        <ITEXT CH="Avant la figure."/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    location = StoryTextLocator().locate(
        story_text,
        "[[FIGURE]]",
    )

    assert location is None


def test_returns_none_for_empty_marker():

    xml = """
    <StoryText>
        <ITEXT CH="Texte"/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    location = StoryTextLocator().locate(
        story_text,
        "",
    )

    assert location is None


def test_locates_marker_ending_at_segment_boundary():

    xml = """
    <StoryText>
        <ITEXT CH="Avant "/>
        <ITEXT CH="[[REF"/>
        <ITEXT CH="]]"/>
        <ITEXT CH=" après"/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    marker = "[[REF]]"

    location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert location is not None

    assert location.start_segment == 1
    assert location.end_segment == 2

    assert location.start_offset == 0
    assert location.end_offset == 2


def test_locates_marker_within_segment_boundaries():

    xml = """
    <StoryText>
        <ITEXT CH="xxx[[REF]]yyy"/>
    </StoryText>
    """

    story_text = read_story_text(xml)

    location = StoryTextLocator().locate(
        story_text,
        "[[REF]]",
    )

    assert location is not None

    assert location.start == 3
    assert location.end == 10

    assert location.start_segment == 0
    assert location.end_segment == 0

    assert location.start_offset == 3
    assert location.end_offset == 10