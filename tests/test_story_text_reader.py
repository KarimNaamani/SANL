"""
Tests du lecteur StoryText Scribus.
"""

from xml.etree.ElementTree import fromstring

from sanl.renderer.story_text_reader import StoryTextReader


def read_story_text(xml: str):
    story_text = fromstring(xml)
    return StoryTextReader().read(story_text)


def test_reads_plain_text():

    xml = """
    <StoryText>
        <DefaultStyle FONT="Arial Regular"/>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
    """

    result = read_story_text(xml)

    assert result.text == (
        "Avant la figure."
        "\r"
        "\r"
        "Après la figure."
    )

    assert len(result.segments) == 2

    assert result.segments[0].text == "Avant la figure."
    assert result.segments[1].text == "Après la figure."


def test_reads_character_style_and_direct_formatting():

    xml = """
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="]]"/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
    """

    result = read_story_text(xml)

    assert result.text == (
        "Avant la figure."
        "\r"
        "\r"
        "[[FIGURE"
        "\r"
        'label="fig1"'
        "\r"
        'caption="Architecture Transformer"'
        "\r"
        "]]"
        "\r"
        "\r"
        "Après la figure."
    )

    figure_start = result.segments[1]

    assert figure_start.text == "[[FIGURE"

    assert figure_start.itext_attributes == {
        "CPARENT": "SANL_TEST_CARACTERES",
        "FCOLOR": "Red",
        "CH": "[[FIGURE",
    }

    assert figure_start.paragraph_attributes == {
        "PARENT": "SANL_TEST_PARAGRAPHE",
    }


def test_reads_paragraph_alignment():

    xml = """
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE"/>
        <para ALIGN="1"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"/>
        <para ALIGN="1"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"/>
        <para ALIGN="1"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="]]"/>
        <para ALIGN="1"/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
    """

    result = read_story_text(xml)

    assert result.text == (
        "Avant la figure."
        "\r"
        "\r"
        "[[FIGURE"
        "\r"
        'label="fig1"'
        "\r"
        'caption="Architecture Transformer"'
        "\r"
        "]]"
        "\r"
        "\r"
        "Après la figure."
    )

    figure_start = result.segments[1]

    assert figure_start.text == "[[FIGURE"

    assert figure_start.itext_attributes == {
        "CPARENT": "SANL_TEST_CARACTERES",
        "FCOLOR": "Red",
        "CH": "[[FIGURE",
    }

    assert figure_start.paragraph_attributes == {
        "PARENT": "SANL_TEST_PARAGRAPHE",
    }

    label_segment = result.segments[2]

    assert label_segment.text == 'label="fig1"'

    assert label_segment.paragraph_attributes == {
        "ALIGN": "1",
    }

    caption_segment = result.segments[3]

    assert caption_segment.text == 'caption="Architecture Transformer"'

    assert caption_segment.paragraph_attributes == {
        "ALIGN": "1",
    }

    closing_segment = result.segments[4]

    assert closing_segment.text == "]]"

    assert closing_segment.paragraph_attributes == {
        "ALIGN": "1",
    }


def test_reads_mixed_style_context_without_interpreting_attributes():

    xml = """
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            FONT="Arial Bold Italic"
            CH="[[FIGURE"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            FONT="Arial Bold Italic"
            CH="label=&quot;fig1&quot;"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            FONT="Arial Bold Italic"
            CH="caption=&quot;Architecture Transformer&quot;"/>
        <para/>
        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            FONT="Arial Bold Italic"
            CH="]]"/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
    """

    result = read_story_text(xml)

    figure_start = result.segments[1]

    assert figure_start.itext_attributes == {
        "CPARENT": "SANL_TEST_CARACTERES",
        "FCOLOR": "Red",
        "FONT": "Arial Bold Italic",
        "CH": "[[FIGURE",
    }

    assert figure_start.paragraph_attributes == {
        "PARENT": "SANL_TEST_PARAGRAPHE",
    }

    #
    # Le Reader ne doit pas interpréter les propriétés Scribus.
    #

    assert figure_start.itext_attributes["CPARENT"] == (
        "SANL_TEST_CARACTERES"
    )

    assert figure_start.itext_attributes["FCOLOR"] == "Red"

    assert figure_start.itext_attributes["FONT"] == (
        "Arial Bold Italic"
    )

    assert figure_start.paragraph_attributes["PARENT"] == (
        "SANL_TEST_PARAGRAPHE"
    )


def test_preserves_all_itext_attributes():

    xml = """
    <StoryText>
        <ITEXT
            FONT="Arial Bold"
            FCOLOR="Red"
            FONTSIZE="14"
            CPARENT="SANL_TEST_CARACTERES"
            FEATURES="underline"
            CUSTOM_ATTRIBUTE="42"
            CH="[[FIGURE"/>
    </StoryText>
    """

    result = read_story_text(xml)

    segment = result.segments[0]

    assert segment.itext_attributes == {
        "FONT": "Arial Bold",
        "FCOLOR": "Red",
        "FONTSIZE": "14",
        "CPARENT": "SANL_TEST_CARACTERES",
        "FEATURES": "underline",
        "CUSTOM_ATTRIBUTE": "42",
        "CH": "[[FIGURE",
    }


def test_ignores_non_text_scribus_elements():

    xml = """
    <StoryText>
        <DefaultStyle FONT="Arial Regular"/>
        <ITEXT CH="Texte"/>
        <trail/>
    </StoryText>
    """

    result = read_story_text(xml)

    assert result.text == "Texte"

    assert len(result.segments) == 1

    assert result.segments[0].text == "Texte"