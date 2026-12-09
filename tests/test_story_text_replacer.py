"""
Tests for StoryTextReplacer.
"""

from xml.etree.ElementTree import fromstring

from sanl.renderer.story_text_locator import StoryTextLocator
from sanl.renderer.story_text_reader import StoryTextReader
from sanl.renderer.story_text_replacer import StoryTextReplacer
from sanl.renderer.story_text_xml_locator import (
    StoryTextXMLLocator,
)


def locate(
    story_text_element,
    marker,
):
    """
    Locate a marker from XML through the complete
    reader/locator/XML-locator chain.
    """

    story_text = StoryTextReader().read(
        story_text_element
    )

    logical_location = StoryTextLocator().locate(
        story_text,
        marker,
    )

    assert logical_location is not None

    return StoryTextXMLLocator().locate(
        story_text_element,
        logical_location,
    )


def test_replaces_marker_inside_single_itext():

    xml = """
    <StoryText>
        <ITEXT
            FONT="Arial Regular"
            CH="Avant [[REF]] après."
        />
    </StoryText>
    """

    story_text_element = fromstring(xml)

    location = locate(
        story_text_element,
        "[[REF]]",
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1",
    )

    itext = story_text_element.find("ITEXT")

    assert itext is not None

    assert itext.get("CH") == (
        "Avant Figure 1 après."
    )


def test_replaces_marker_across_multiple_itext():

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

    story_text_element = fromstring(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = locate(
        story_text_element,
        marker,
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1 — Architecture Transformer",
    )

    children = list(story_text_element)

    assert [
        child.tag
        for child in children
    ] == [
        "ITEXT",
        "ITEXT",
        "ITEXT",
    ]

    assert children[0].get("CH") == "Avant "

    assert children[1].get("CH") == (
        "Figure 1 — Architecture Transformer"
    )


def test_preserves_formatting_of_first_itext():

    xml = """
    <StoryText>
        <ITEXT
            FONT="Arial Bold Italic"
            FCOLOR="Red"
            CPARENT="SANL_TEST_CARACTERES"
            CH="[[REF]]"
        />
    </StoryText>
    """

    story_text_element = fromstring(xml)

    location = locate(
        story_text_element,
        "[[REF]]",
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1",
    )

    itext = story_text_element.find("ITEXT")

    assert itext is not None

    assert itext.get("CH") == "Figure 1"

    assert itext.get("FONT") == "Arial Bold Italic"
    assert itext.get("FCOLOR") == "Red"
    assert itext.get("CPARENT") == (
        "SANL_TEST_CARACTERES"
    )


def test_preserves_text_before_and_after_marker():

    xml = """
    <StoryText>
        <ITEXT
            CH="Avant [[REF]] après."
        />
    </StoryText>
    """

    story_text_element = fromstring(xml)

    location = locate(
        story_text_element,
        "[[REF]]",
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1",
    )

    itext = story_text_element.find("ITEXT")

    assert itext is not None

    assert itext.get("CH") == (
        "Avant Figure 1 après."
    )

def test_replaces_marker_preserving_paragraph_alignment():

    xml = """
    <StoryText>
        <ITEXT CH="Avant la figure."/>

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE"
        />

        <para ALIGN="1"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"
        />

        <para ALIGN="1"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"
        />

        <para ALIGN="1"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="]]"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT CH="Après la figure."/>
    </StoryText>
    """

    story_text_element = fromstring(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = locate(
        story_text_element,
        marker,
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1 — Architecture Transformer",
    )

    children = list(story_text_element)

    #
    # The paragraph before the replacement must still exist.
    #

    paragraphs = [
        child
        for child in children
        if child.tag == "para"
    ]

    assert any(
        paragraph.get("PARENT") == "SANL_TEST_PARAGRAPHE"
        for paragraph in paragraphs
    )

    #
    # The replacement must exist as an ITEXT.
    #

    replacements = [
        child
        for child in children
        if (
            child.tag == "ITEXT"
            and child.get("CH")
            == "Figure 1 — Architecture Transformer"
        )
    ]

    assert len(replacements) == 1

    replacement = replacements[0]

    #
    # Character formatting must be preserved.
    #

    assert replacement.get("CPARENT") == (
        "SANL_TEST_CARACTERES"
    )

    assert replacement.get("FCOLOR") == "Red"

    #
    # All paragraph nodes that belonged to the SANL marker
    # must have disappeared.
    #

    assert not any(
        child.tag == "para"
        and child.get("ALIGN") == "1"
        for child in children
    )

    #
    # The surrounding text must remain intact.
    #

    assert any(
        child.tag == "ITEXT"
        and child.get("CH") == "Avant la figure."
        for child in children
    )

    assert any(
        child.tag == "ITEXT"
        and child.get("CH") == "Après la figure."
        for child in children
    )

def test_replaces_partial_marker_between_different_character_styles():

    xml = """
    <StoryText>
        <ITEXT
            FONT="Arial Regular"
            CH="Avant "
        />

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE"
        />

        <para/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"
        />

        <para/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"
        />

        <para/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="]]"
        />

        <ITEXT
            FONT="Arial Bold"
            CH=" après"
        />
    </StoryText>
    """

    story_text_element = fromstring(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = locate(
        story_text_element,
        marker,
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1 — Architecture Transformer",
    )

    children = list(story_text_element)

    itexts = [
        child
        for child in children
        if child.tag == "ITEXT"
    ]

    assert len(itexts) == 3

    #
    # Text before the SANL marker.
    #

    before = itexts[0]

    assert before.get("CH") == "Avant "
    assert before.get("FONT") == "Arial Regular"

    #
    # Replacement.
    #

    replacement = itexts[1]

    assert replacement.get("CH") == (
        "Figure 1 — Architecture Transformer"
    )

    assert replacement.get("CPARENT") == (
        "SANL_TEST_CARACTERES"
    )

    assert replacement.get("FCOLOR") == "Red"

    #
    # Text after the SANL marker.
    #

    after = itexts[2]

    assert after.get("CH") == " après"
    assert after.get("FONT") == "Arial Bold"

def test_replaces_marker_with_text_inside_first_and_last_itext():

    xml = """
    <StoryText>
        <ITEXT
            FONT="Arial Regular"
            CH="Avant [[FIGURE"
        />

        <para/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"
        />

        <para/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"
        />

        <para/>

        <ITEXT
            FONT="Arial Bold"
            CH="]] après"
        />
    </StoryText>
    """

    story_text_element = fromstring(xml)

    marker = (
        '[[FIGURE\r'
        'label="fig1"\r'
        'caption="Architecture Transformer"\r'
        ']]'
    )

    location = locate(
        story_text_element,
        marker,
    )

    assert location is not None

    StoryTextReplacer().replace(
        story_text_element,
        location,
        "Figure 1 — Architecture Transformer",
    )

    children = list(story_text_element)

    itexts = [
        child
        for child in children
        if child.tag == "ITEXT"
    ]

    assert len(itexts) == 2

    #
    # The prefix must remain in the first ITEXT.
    #

    assert itexts[0].get("CH") == (
        "Avant Figure 1 — Architecture Transformer"
    )

    assert itexts[0].get("FONT") == "Arial Regular"

    #
    # The suffix must remain in the last ITEXT.
    #

    assert itexts[1].get("CH") == " après"

    assert itexts[1].get("FONT") == "Arial Bold"