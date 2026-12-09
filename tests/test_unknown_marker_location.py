from pathlib import Path

from sanl.cli import main


def test_publish_unknown_marker_reports_page_and_context(
    capsys,
    tmp_path: Path,
):
    source = tmp_path / "unknown-page.sla"
    output = tmp_path / "published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="4" ItemID="42">
        <StoryText>
            <ITEXT CH="Titre de la page&#13;[[FAKE label=&quot;graph&quot; caption=&quot;Le graphique&quot;]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
"""

    source.write_text(xml, encoding="utf-8")

    result = main(
        [
            "publish",
            str(source),
            "--output",
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert result == 1
    assert not output.exists()
    assert (
        "ERREUR SANL309 — Page 5, ligne 2, colonne 1"
        in captured.err
    )
    assert (
        'Contexte: Titre de la page [[FAKE label="graph" '
        'caption="Le graphique"]]'
        in captured.err
    )


def test_unknown_markers_keep_original_positions(
    capsys,
    tmp_path: Path,
):
    source = tmp_path / "multiple-unknown.sla"
    output = tmp_path / "published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="1" ItemID="42">
        <StoryText>
            <ITEXT CH="Texte [[FAKE label=&quot;a&quot;]] suite [[FAKE label=&quot;b&quot;]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
"""

    source.write_text(xml, encoding="utf-8")

    result = main(
        [
            "publish",
            str(source),
            "--output",
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert result == 1
    assert not output.exists()
    assert "ERREUR SANL309 — Page 2, ligne 1, colonne 7" in captured.err
    assert "ERREUR SANL309 — Page 2, ligne 1, colonne 32" in captured.err
    assert 'Contexte: Texte [[FAKE label="a"]] suite [[FAKE label="b"]]' in captured.err
    assert 'Contexte: Texte [[FAKE label="a"]] suite [[FAKE label="b"]]' in captured.err


def test_unknown_markers_are_reported_with_semantic_errors(
    capsys,
    tmp_path: Path,
):
    source = tmp_path / "mixed-errors.sla"
    output = tmp_path / "published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="1" ItemID="42">
        <StoryText>
            <ITEXT CH="[[CHAPTER title=&quot;Introduction&quot;]]&#13;[[FIGURE caption=&quot;Graphique&quot;]]&#13;[[FAKE label=&quot;xxx&quot;]]&#13;[[UNKNOWN]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
"""

    source.write_text(xml, encoding="utf-8")

    result = main(
        [
            "publish",
            str(source),
            "--output",
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert result == 1
    assert not output.exists()
    assert captured.err.count("ERREUR ") == 4
    assert "ERREUR SANL009" in captured.err
    assert "ERREUR SANL001" in captured.err
    assert "ERREUR SANL309" in captured.err
    assert "Marqueur SANL inconnu : 'FAKE'." in captured.err
    assert "Marqueur SANL inconnu : 'UNKNOWN'." in captured.err
