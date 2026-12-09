"""
Tests for Scribus publication from embedded SANL markers.
"""

import re
from pathlib import Path

from sanl.publish import (
    default_output_path,
    load_document_from_sla,
    publish_sla,
)


TEST_DATA_DIR = Path(__file__).parent / "data"
SOURCE = TEST_DATA_DIR / "Test SANL.sla"


def test_load_document_from_sla():
    document = load_document_from_sla(SOURCE)

    assert document.nodes

    figures = [
        node
        for node in document.nodes
        if node.kind.name == "FIGURE"
    ]

    assert figures
    assert figures[0].attributes["label"] == "fig1"


def test_default_output_path_is_timestamped():
    output = default_output_path(SOURCE)

    assert output.parent == SOURCE.parent
    assert output.suffix == ".sla"

    pattern = re.compile(
        r"^Test SANL_\d{8}_\d{6}\.sla$"
    )

    assert pattern.match(output.name)


def test_publish_sla_from_scribus_source(tmp_path):
    destination = tmp_path / "published.sla"

    source_before = SOURCE.read_bytes()

    result = publish_sla(
        input_sla=SOURCE,
        output_sla=destination,
    )

    assert result == destination
    assert destination.exists()

    assert SOURCE.read_bytes() == source_before

    published_text = destination.read_text(
        encoding="utf-8"
    )

    assert "[[FIGURE" not in published_text
    assert "[[REF" not in published_text

def test_publish_sla_uses_explicit_configuration_language(tmp_path):
    source = tmp_path / "invalid.sla"
    destination = tmp_path / "published.sla"
    config = tmp_path / "custom.toml"

    source.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="0" ItemID="42">
        <StoryText>
            <ITEXT CH="[[FIGURE caption=&quot;Bad figure&quot;]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
""",
        encoding="utf-8",
    )

    config.write_text(
        '[sanl]\nlanguage = "en"\n',
        encoding="utf-8",
    )

    from sanl.publish import PublicationError

    try:
        publish_sla(
            input_sla=source,
            output_sla=destination,
            config_path=config,
        )
    except PublicationError as error:
        assert error.language == "en"
        assert str(error) == (
            "Publication aborted because the SANL document contains errors."
        )
        assert error.diagnostics[0].message == (
            "FIGURE requires attribute 'label'."
        )
        assert error.diagnostics[0].location.page == 1
        assert error.diagnostics[0].location.line == 1
        assert error.diagnostics[0].location.column == 1
        assert '[[FIGURE caption="Bad figure"]]' in (
            error.diagnostics[0].location.context
        )
    else:
        raise AssertionError("Expected PublicationError.")


def test_publish_sla_uses_project_configuration_file(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    source = project / "examples" / "invalid.sla"
    source.parent.mkdir()
    destination = tmp_path / "published.sla"
    config = project / "sanl.toml"

    source.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="0" ItemID="42">
        <StoryText>
            <ITEXT CH="[[FIGURE caption=&quot;Bad figure&quot;]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
""",
        encoding="utf-8",
    )

    config.write_text(
        '[sanl]\nlanguage = "en"\n',
        encoding="utf-8",
    )

    monkeypatch.chdir(project)

    from sanl.publish import PublicationError

    try:
        publish_sla(
            input_sla=source,
            output_sla=destination,
        )
    except PublicationError as error:
        assert error.language == "en"
        assert error.diagnostics[0].message == (
            "FIGURE requires attribute 'label'."
        )
    else:
        raise AssertionError("Expected PublicationError.")


def test_publish_sla_uses_default_configuration_file(tmp_path):
    source = tmp_path / "invalid.sla"
    destination = tmp_path / "published.sla"
    config = tmp_path / "sanl.toml"

    source.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <PAGEOBJECT OwnPage="0" ItemID="42">
        <StoryText>
            <ITEXT CH="[[FIGURE caption=&quot;Bad figure&quot;]]"/>
            <trail/>
        </StoryText>
    </PAGEOBJECT>
</SCRIBUSUTF8NEW>
""",
        encoding="utf-8",
    )

    config.write_text(
        '[sanl]\nlanguage = "en"\n',
        encoding="utf-8",
    )

    from sanl.publish import PublicationError

    try:
        publish_sla(
            input_sla=source,
            output_sla=destination,
        )
    except PublicationError as error:
        assert error.language == "en"
        assert error.diagnostics[0].message == (
            "FIGURE requires attribute 'label'."
        )
    else:
        raise AssertionError("Expected PublicationError.")
