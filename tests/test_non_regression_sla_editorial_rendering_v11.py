"""
Non-regression tests for homogeneous Scribus editorial rendering.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

from sanl.enums import NodeType
from sanl.model import Document, Node
from sanl.renderer.sla_publisher import SLAPublisher


def create_editorial_sla(path: Path) -> None:
    """
    Create an SLA containing one marker for each editorial element type.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="Avant."/>
        <para/>

        <ITEXT CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Architecture&quot;&#13;]]"/>
        <para/>

        <ITEXT CH="[[TABLE&#13;label=&quot;table1&quot;&#13;caption=&quot;Résultats&quot;&#13;]]"/>
        <para/>

        <ITEXT CH="[[EQUATION&#13;label=&quot;eq1&quot;&#13;caption=&quot;Fonction de perte&quot;&#13;]]"/>
        <para/>

        <ITEXT CH="[[BOX&#13;label=&quot;box1&quot;&#13;caption=&quot;Attention&quot;&#13;]]"/>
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


def extract_story_text(path: Path) -> str:
    """
    Extract all visible ITEXT content from the published SLA.
    """

    tree = ET.parse(path)
    root = tree.getroot()

    story_text = root.find("StoryText")

    assert story_text is not None

    return "".join(
        element.get("CH", "")
        for element in story_text
        if element.tag == "ITEXT"
    )


def build_document() -> Document:
    """
    Build a document containing one node of each editorial type.
    """

    return Document(
        nodes=[
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig1",
                    "caption": "Architecture",
                },
                number=1,
            ),
            Node(
                kind=NodeType.TABLE,
                attributes={
                    "label": "table1",
                    "caption": "Résultats",
                },
                number=1,
            ),
            Node(
                kind=NodeType.EQUATION,
                attributes={
                    "label": "eq1",
                    "caption": "Fonction de perte",
                },
                number=1,
            ),
            Node(
                kind=NodeType.BOX,
                attributes={
                    "label": "box1",
                    "caption": "Attention",
                },
                number=1,
            ),
        ]
    )


def test_sla_publisher_renders_all_editorial_types_homogeneously(
    tmp_path,
):
    """
    Verify the normative rendering of FIGURE, TABLE, EQUATION, and BOX.
    """

    source = tmp_path / "Test_SANL.sla"
    destination = tmp_path / "Test_SANL_publie.sla"

    create_editorial_sla(source)

    document = build_document()

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    text = extract_story_text(destination)

    assert "Figure 1 — Architecture" in text
    assert "Tableau 1 — Résultats" in text
    assert "Équation 1 — Fonction de perte" in text
    assert "Encadré 1 — Attention" in text


def test_sla_publisher_removes_all_editorial_markers(
    tmp_path,
):
    """
    Verify that no editorial marker remains in the published StoryText.
    """

    source = tmp_path / "Test_SANL.sla"
    destination = tmp_path / "Test_SANL_publie.sla"

    create_editorial_sla(source)

    document = build_document()

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    text = extract_story_text(destination)

    assert "[[FIGURE" not in text
    assert "[[TABLE" not in text
    assert "[[EQUATION" not in text
    assert "[[BOX" not in text


def test_sla_publisher_preserves_surrounding_text(
    tmp_path,
):
    """
    Verify that text surrounding editorial markers remains unchanged.
    """

    source = tmp_path / "Test_SANL.sla"
    destination = tmp_path / "Test_SANL_publie.sla"

    create_editorial_sla(source)

    document = build_document()

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    text = extract_story_text(destination)

    assert "Avant." in text
    assert "Après." in text


def test_sla_publisher_preserves_independent_editorial_numbers(
    tmp_path,
):
    """
    Verify that each editorial type keeps its own numbering sequence.
    """

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="[[FIGURE&#13;label=&quot;fig1&quot;&#13;caption=&quot;Figure une&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="[[FIGURE&#13;label=&quot;fig2&quot;&#13;caption=&quot;Figure deux&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="[[TABLE&#13;label=&quot;table1&quot;&#13;caption=&quot;Tableau un&quot;&#13;]]"/>
        <para/>
        <ITEXT CH="[[TABLE&#13;label=&quot;table2&quot;&#13;caption=&quot;Tableau deux&quot;&#13;]]"/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source = tmp_path / "Test_SANL.sla"
    destination = tmp_path / "Test_SANL_publie.sla"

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
                    "caption": "Figure une",
                },
                number=1,
            ),
            Node(
                kind=NodeType.FIGURE,
                attributes={
                    "label": "fig2",
                    "caption": "Figure deux",
                },
                number=2,
            ),
            Node(
                kind=NodeType.TABLE,
                attributes={
                    "label": "table1",
                    "caption": "Tableau un",
                },
                number=1,
            ),
            Node(
                kind=NodeType.TABLE,
                attributes={
                    "label": "table2",
                    "caption": "Tableau deux",
                },
                number=2,
            ),
        ]
    )

    SLAPublisher().publish(
        source,
        destination,
        document,
    )

    text = extract_story_text(destination)

    assert "Figure 1 — Figure une" in text
    assert "Figure 2 — Figure deux" in text
    assert "Tableau 1 — Tableau un" in text
    assert "Tableau 2 — Tableau deux" in text