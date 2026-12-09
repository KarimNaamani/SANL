"""
Integration tests for SLAPublisher.
"""

from pathlib import Path

import pytest
from xml.etree import ElementTree as ET

from sanl.enums import NodeType, Severity
from sanl.model import Diagnostic, Document, Node
from sanl.renderer.sla_publisher import SLAPublisher
from sanl.semantic.analyzer import SemanticAnalyzer


def create_test_sla(path: Path) -> None:

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT
            FONT="Arial Regular"
            CH="Avant la figure."
        />

        <para/>

        <ITEXT
            FONT="Arial Regular"
            CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Architecture Transformer&quot;&#13;]]"
        />

        <para/>

        <ITEXT
            FONT="Arial Regular"
            CH="Après la figure."
        />

        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def create_test_sla_with_reference(path: Path) -> None:

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Architecture Transformer&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="Voir [[REF&#13;label=&quot;fig1&quot;&#13;]] pour plus de détails."/>
        <para/>
        <ITEXT CH="Après."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def create_test_sla_with_multi_itext_figure(path: Path) -> None:
    """
    Create an SLA reproducing a real Scribus StoryText structure.

    The FIGURE marker is split across several ITEXT elements.
    Character and paragraph styles are preserved.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>
        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="label=&quot;fig1&quot;"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="caption=&quot;Architecture Transformer&quot;"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="]]"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>
        <para ALIGN="0"/>

        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def test_publisher_creates_published_copy(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    result = SLAPublisher().publish(
        source,
        destination,
        document,
    )

    assert result == destination
    assert destination.exists()
    assert source.exists()


def test_publisher_does_not_modify_source(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    source_before = source.read_bytes()

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    assert source.read_bytes() == source_before


def test_publisher_replaces_figure(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )

    assert "[[FIGURE" not in text


def test_publisher_preserves_surrounding_text(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert "Avant la figure." in text
    assert "Après la figure." in text
    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )


def test_publisher_replaces_figure_across_multiple_itext(
    tmp_path,
):
    """
    Verify replacement of a FIGURE marker split across
    several ITEXT elements while preserving the formatting
    context of the first ITEXT.
    """

    source = (
        tmp_path /
        "Test SANL_multi_itext.sla"
    )

    destination = (
        tmp_path /
        "Test SANL_multi_itext_publie.sla"
    )

    create_test_sla_with_multi_itext_figure(
        source
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    source_before = source.read_bytes()

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    #
    # The source must remain unchanged.
    #

    assert source.read_bytes() == source_before

    #
    # Parse the published SLA.
    #

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    #
    # The marker must have disappeared.
    #

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "[[FIGURE" not in text
    )

    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )

    #
    # Find the replacement ITEXT.
    #

    replacements = [
        element
        for element in story_text
        if (
            element.tag == "ITEXT"
            and element.get("CH") ==
            "Figure 1 — Architecture Transformer"
        )
    ]

    assert len(replacements) == 1

    replacement = replacements[0]

    #
    # The character style of the first marker ITEXT
    # must be preserved.
    #

    assert (
        replacement.get("CPARENT")
        == "SANL_TEST_CARACTERES"
    )

    #
    # The direct character color of the first marker
    # ITEXT must be preserved.
    #

    assert (
        replacement.get("FCOLOR")
        == "Red"
    )

    #
    # The surrounding paragraph style must remain
    # present in the StoryText.
    #

    paragraph_styles = [
        element
        for element in story_text
        if (
            element.tag == "para"
            and element.get("PARENT")
            == "SANL_TEST_PARAGRAPHE"
        )
    ]

    assert paragraph_styles

    #
    # Surrounding text must remain intact.
    #

    assert "Avant la figure." in text
    assert "Après la figure." in text


def test_publisher_replaces_figure_and_reference(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla_with_reference(source)

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture Transformer",
        },
        number=1,
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig1",
        },
        target=figure,
    )

    document = Document(
        nodes=[
            figure,
            reference,
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )

    assert (
        "Voir Figure 1 pour plus de détails."
        in text
    )

    assert "[[FIGURE" not in text
    assert "[[REF" not in text


def test_publisher_uses_resolved_reference_target(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla_with_reference(source)

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture Transformer",
        },
        number=7,
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig1",
        },
        target=figure,
    )

    document = Document(
        nodes=[
            figure,
            reference,
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 7 — Architecture Transformer"
        in text
    )

    assert (
        "Voir Figure 7 pour plus de détails."
        in text
    )


def test_publisher_with_semantic_analysis(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla_with_reference(source)

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture Transformer",
        },
    )

    reference = Node(
        kind=NodeType.REF,
        attributes={
            "label": "fig1",
        },
    )

    document = Document(
        nodes=[
            figure,
            reference,
        ]
    )

    #
    # Run the real semantic pipeline.
    #

    SemanticAnalyzer().analyze(document)

    #
    # The figure must have been numbered.
    #

    assert figure.number == 1

    #
    # The reference must have been resolved.
    #

    assert reference.target is figure

    #
    # Publish the analyzed document.
    #

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )

    assert (
        "Voir Figure 1 pour plus de détails."
        in text
    )

    assert "[[FIGURE" not in text
    assert "[[REF" not in text

def create_test_sla_with_reordered_figure_attributes(
    path: Path,
) -> None:
    """
    Create an SLA where the FIGURE attributes appear
    in a different order from the semantic Node.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>

        <ITEXT
            CH="[[FIGURE&#13;caption=&quot;Architecture Transformer&quot;&#13;label=&quot;fig1&quot;&#13;]]"
        />

        <para/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def test_publisher_replaces_figure_with_reordered_attributes(
    tmp_path,
):
    """
    Verify that a FIGURE marker is found even when
    its attributes are stored in a different order.
    """

    source = (
        tmp_path /
        "Test SANL_reordered.sla"
    )

    destination = (
        tmp_path /
        "Test SANL_reordered_publie.sla"
    )

    create_test_sla_with_reordered_figure_attributes(
        source
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Architecture Transformer"
        in text
    )

    assert "[[FIGURE" not in text

    assert "Avant la figure." in text
    assert "Après la figure." in text


def test_publisher_replaces_figure_with_reordered_attributes_and_styles(
    tmp_path,
):
    """
    Verify attribute-order independence together with
    Scribus character and paragraph styles.
    """

    source = (
        tmp_path /
        "Test SANL_reordered_styles.sla"
    )

    destination = (
        tmp_path /
        "Test SANL_reordered_styles_publie.sla"
    )

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT
            CPARENT="SANL_TEST_CARACTERES"
            FCOLOR="Red"
            CH="[[FIGURE&#13;caption=&quot;Architecture Transformer&quot;&#13;label=&quot;fig1&quot;&#13;]]"
        />

        <para PARENT="SANL_TEST_PARAGRAPHE"/>

        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source.write_text(
        xml,
        encoding="utf-8",
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture Transformer",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    replacements = [
        element
        for element in story_text
        if (
            element.tag == "ITEXT"
            and element.get("CH") ==
            "Figure 1 — Architecture Transformer"
        )
    ]

    assert len(replacements) == 1

    replacement = replacements[0]

    assert (
        replacement.get("CPARENT")
        == "SANL_TEST_CARACTERES"
    )

    assert (
        replacement.get("FCOLOR")
        == "Red"
    )

    paragraph_styles = [
        element
        for element in story_text
        if (
            element.tag == "para"
            and element.get("PARENT")
            == "SANL_TEST_PARAGRAPHE"
        )
    ]

    assert paragraph_styles

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert "[[FIGURE" not in text
    assert "Avant la figure." in text
    assert "Après la figure." in text

def create_test_sla_with_xml_special_characters(
    path: Path,
) -> None:
    """
    Create an SLA containing XML-special characters
    inside a SANL marker.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>

        <ITEXT
            CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Architecture &amp; attention&quot;&#13;]]"
        />

        <para/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )

def test_publisher_handles_xml_special_characters(
    tmp_path,
):
    """
    Verify that XML entities are decoded correctly
    before SANL marker parsing.
    """

    source = (
        tmp_path /
        "Test SANL_xml_entities.sla"
    )

    destination = (
        tmp_path /
        "Test SANL_xml_entities_publie.sla"
    )

    create_test_sla_with_xml_special_characters(
        source
    )

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture & attention",
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Architecture & attention"
        in text
    )

    assert "[[FIGURE" not in text

def create_test_sla_with_xml_quotes(
    path: Path,
) -> None:
    """
    Create an SLA containing escaped quotes
    inside a SANL marker.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <DefaultStyle/>
        <ITEXT CH="Avant la figure."/>
        <para/>

        <ITEXT
            CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Architecture \\&quot;Transformer\\&quot;&quot;&#13;]]"
        />

        <para/>
        <ITEXT CH="Après la figure."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )

def test_elementtree_decodes_quotes():

    xml = """<root value="Architecture &quot;Transformer&quot;"/>"""

    root = ET.fromstring(xml)

    assert root.get("value") == 'Architecture "Transformer"'


def test_publisher_handles_xml_quotes(
    tmp_path,
):
    """
    Verify that quoted text survives XML parsing
    and SANL publication.
    """

    source = (
        tmp_path /
        "Test SANL_xml_quotes.sla"
    )

    destination = (
        tmp_path /
        "Test SANL_xml_quotes_publie.sla"
    )

    create_test_sla_with_xml_quotes(source)

    document = Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": 'Architecture "Transformer"',
                },
                number=1,
            )
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        'Figure 1 — Architecture "Transformer"'
        in text
    )

    assert "[[FIGURE" not in text

def test_publisher_reports_marker_parse_error(tmp_path):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="Avant."/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;123label=&quot;fig1&quot;&#13;caption=&quot;Architecture Transformer&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="Après."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source.write_text(
        xml,
        encoding="utf-8",
    )

    document = Document()

    result = SLAPublisher().publish(
        source,
        destination,
        document,
    )

    assert result == destination

    assert len(document.diagnostics) == 1

    diagnostic = document.diagnostics[0]

    assert diagnostic.code == "SANL301"

    assert diagnostic.severity == Severity.ERROR

    assert diagnostic.location.line == 3

    assert diagnostic.location.column == 1

def create_test_sla_with_multiple_markers(path: Path) -> None:

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="Avant."/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Première figure&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;123label=&quot;fig2&quot;&#13;caption=&quot;Figure invalide&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;label=&quot;fig3&quot;&#13;caption=&quot;Troisième figure&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="Après."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    path.write_text(
        xml,
        encoding="utf-8",
    )


def test_publisher_reports_invalid_marker_and_continues(
    tmp_path,
):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla_with_multiple_markers(source)

    figure1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Première figure",
        },
    )

    figure2 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig2",
            "caption": "Figure invalide",
        },
    )

    figure3 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig3",
            "caption": "Troisième figure",
        },
    )

    document = Document(
        nodes=[
            figure1,
            figure2,
            figure3,
        ]
    )

    SemanticAnalyzer().analyze(document)

    print("===== DIAGNOSTICS =====")

    for diagnostic in document.diagnostics:
        print(
            diagnostic.severity,
            diagnostic.code,
            diagnostic.message,
        )

    print("=======================")

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    #
    # The valid markers must have been replaced.
    #

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 1 — Première figure"
        in text
    )

    assert (
        "Figure 2 — Troisième figure"
        in text
    )

    #
    # The invalid marker must not have been silently
    # ignored.
    #

    assert len(document.diagnostics) == 1

    diagnostic = document.diagnostics[0]

    assert diagnostic.severity == Severity.ERROR

def test_publisher_replaces_all_valid_markers_around_invalid_marker(
    tmp_path,
):

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla_with_multiple_markers(source)

    figure1 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Première figure",
        },
        number=10,
    )

    figure3 = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig3",
            "caption": "Troisième figure",
        },
        number=20,
    )

    document = Document(
        nodes=[
            figure1,
            figure3,
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    tree = ET.parse(destination)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    text = "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )

    assert (
        "Figure 10 — Première figure"
        in text
    )

    assert (
        "Figure 20 — Troisième figure"
        in text
    )

# ----------------------------------------------------------------------
# B6.5 — Validation avant publication
# ----------------------------------------------------------------------

def test_publisher_refuses_publication_when_document_has_error(
    tmp_path,
):
    """
    Une erreur SANL déjà présente dans le document doit empêcher
    la publication du fichier SLA.
    """

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    document = Document(
        diagnostics=[
            Diagnostic(
                severity=Severity.ERROR,
                code="SANL999",
                message="Erreur de test.",
            )
        ]
    )

    with pytest.raises(ValueError):
        SLAPublisher().publish(
            source,
            destination,
            document,
        )

    assert not destination.exists()


def test_publisher_allows_publication_when_document_has_only_warning(
    tmp_path,
):
    """
    Un avertissement ne doit pas empêcher la publication.
    """

    source = tmp_path / "Test SANL.sla"
    destination = tmp_path / "Test SANL_publie.sla"

    create_test_sla(source)

    figure = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "fig1",
            "caption": "Architecture Transformer",
        },
        number=1,
    )

    document = Document(
        nodes=[figure],
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    assert destination.exists()


def test_publisher_reports_unknown_marker_and_continues_scanning(
    tmp_path,
):
    """
    Unknown markers are reported wherever they occur and all of them
    are collected before publication is refused.
    """

    source = tmp_path / "unknown.sla"
    destination = tmp_path / "unknown_published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="[[FAUSSEREF label=&quot;one&quot; title=&quot;One&quot;]]"/>
        <para/>
        <ITEXT CH="Before [[FAUSSEREF label=&quot;two&quot; title=&quot;Two&quot;]] after."/>
        <para/>
        <ITEXT CH="[[FAUSSEREF label=&quot;three&quot; title=&quot;Three&quot;]]"/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source.write_text(
        xml,
        encoding="utf-8",
    )

    document = Document()

    with pytest.raises(
        ValueError,
        match="Cannot publish document containing 3 error diagnostic",
    ):
        SLAPublisher().publish(
            source,
            destination,
            document,
        )

    assert not destination.exists()
    assert len(document.diagnostics) == 3

    assert all(
        diagnostic.code == "SANL309"
        for diagnostic in document.diagnostics
    )

    assert [
        diagnostic.location.line
        for diagnostic in document.diagnostics
    ] == [1, 2, 3]


def test_publisher_continues_after_chapter_marker(tmp_path):
    """
    Verify that a CHAPTER marker does not stop processing the StoryText.
    """

    source = tmp_path / "chapter_flow.sla"
    destination = tmp_path / "chapter_flow_published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="[[CHAPTER&#13;label=&quot;intro&quot;&#13;title=&quot;Introduction&quot;&#13;]]"/>
        <ITEXT CH="Text [[REF&#13;label=&quot;transformer&quot;&#13;]] and [[REF&#13;label=&quot;models&quot;&#13;]]."/>
        <ITEXT CH="[[EQUATION&#13;label=&quot;attention&quot;&#13;caption=&quot;Scaled Dot-Product Attention&quot;&#13;]]"/>
        <ITEXT CH="See [[REF&#13;label=&quot;attention&quot;&#13;]]."/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source.write_text(
        xml,
        encoding="utf-8",
    )

    from sanl.enums import NodeType
    from sanl.model import Document, Node
    from sanl.renderer.sla_publisher import SLAPublisher
    from sanl.semantic.analyzer import SemanticAnalyzer

    chapter = Node(
        kind=NodeType.CHAPTER,
        attributes={
            "label": "intro",
            "title": "Introduction",
        },
    )

    figure_transformer = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "transformer",
            "caption": "Architecture Transformer",
        },
    )

    figure_models = Node(
        kind=NodeType.FIGURE,
        attributes={
            "label": "models",
            "caption": "Comparison des modèles",
        },
    )

    equation = Node(
        kind=NodeType.EQUATION,
        attributes={
            "label": "attention",
            "caption": "Scaled Dot-Product Attention",
        },
    )

    reference_transformer = Node(
        kind=NodeType.REF,
        attributes={"label": "transformer"},
    )

    reference_models = Node(
        kind=NodeType.REF,
        attributes={"label": "models"},
    )

    reference_attention = Node(
        kind=NodeType.REF,
        attributes={"label": "attention"},
    )

    document = Document(
        nodes=[
            chapter,
            figure_transformer,
            figure_models,
            equation,
            reference_transformer,
            reference_models,
            reference_attention,
        ]
    )

    SemanticAnalyzer().analyze(document)

    assert not document.diagnostics
    assert reference_transformer.target is figure_transformer
    assert reference_models.target is figure_models
    assert reference_attention.target is equation

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    published = destination.read_text(
        encoding="utf-8"
    )

    assert "[[CHAPTER" not in published
    assert "[[REF" not in published
    assert "[[EQUATION" not in published
