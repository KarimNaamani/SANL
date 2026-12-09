"""
Tests for the SANL command line interface.
"""

from pathlib import Path

import pytest

from sanl.cli import (
    VERSION,
    build_parser,
    has_errors,
    load_configuration,
    main,
    print_diagnostics,
    process_document,
    write_output,
)
from sanl.model import Configuration


EXAMPLE_SLA = (
    Path(__file__).parent.parent
    / "examples"
    / "SANL_Official_Example.sla"
)


def test_build_parser_parses_input():
    parser = build_parser()

    args = parser.parse_args(
        ["document.sanl"]
    )

    assert args.input == Path("document.sanl")
    assert args.config is None
    assert args.output is None


def test_build_parser_parses_options():
    parser = build_parser()

    args = parser.parse_args(
        [
            "document.sanl",
            "-c",
            "custom.toml",
            "-o",
            "output.txt",
        ]
    )

    assert args.input == Path("document.sanl")
    assert args.config == Path("custom.toml")
    assert args.output == Path("output.txt")


def test_build_parser_parses_publish_command():
    parser = build_parser()

    args = parser.parse_args(
        [
            "publish",
            "document.sla",
        ]
    )

    assert args.command == "publish"
    assert args.sla == Path("document.sla")
    assert args.output is None
    assert not hasattr(args, "sanl")


def test_build_parser_parses_publish_list_options():
    parser = build_parser()

    args = parser.parse_args(
        [
            "publish",
            "document.sla",
            "--list-style",
            "sanl",
            "--list-leader",
            "underscore",
        ]
    )

    assert args.list_style == "sanl"
    assert args.list_leader == "underscore"


def test_build_parser_defaults_to_user_list_style():
    parser = build_parser()

    args = parser.parse_args(
        [
            "publish",
            "document.sla",
        ]
    )

    assert args.list_style == "user"
    assert args.list_leader is None


def test_build_parser_parses_publish_output():
    parser = build_parser()

    args = parser.parse_args(
        [
            "publish",
            "document.sla",
            "-o",
            "published.sla",
        ]
    )

    assert args.command == "publish"
    assert args.sla == Path("document.sla")
    assert args.output == Path("published.sla")


def test_version():
    parser = build_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(
            ["--version"]
        )

    assert error.value.code == 0


def test_load_configuration_explicit_path(
    tmp_path,
):
    input_path = tmp_path / "document.sanl"
    config_path = tmp_path / "custom.toml"

    input_path.write_text(
        "TEXT: Hello\n",
        encoding="utf-8",
    )

    config_path.write_text(
        '[sanl]\n'
        'language = "en"\n'
        'numbering_strategy = "chapter"\n',
        encoding="utf-8",
    )

    configuration = load_configuration(
        input_path,
        config_path,
    )

    assert configuration.language == "en"
    assert (
        configuration.numbering_strategy
        == "chapter"
    )


def test_load_configuration_default_file(
    tmp_path,
):
    input_path = tmp_path / "document.sanl"
    config_path = tmp_path / "sanl.toml"

    input_path.write_text(
        "TEXT: Hello\n",
        encoding="utf-8",
    )

    config_path.write_text(
        '[sanl]\n'
        'language = "en"\n',
        encoding="utf-8",
    )

    configuration = load_configuration(
        input_path,
        None,
    )

    assert configuration.language == "en"
    assert (
        configuration.numbering_strategy
        == "global"
    )


def test_load_configuration_defaults_when_missing(
    tmp_path,
    monkeypatch,
):
    input_path = tmp_path / "document.sanl"

    input_path.write_text(
        "TEXT: Hello\n",
        encoding="utf-8",
    )

    monkeypatch.chdir(tmp_path)

    configuration = load_configuration(
        input_path,
        None,
    )

    assert configuration == Configuration()


def test_process_document():
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        input_path = Path(directory) / "document.sanl"

        input_path.write_text(
            "TEXT: Hello world\n",
            encoding="utf-8",
        )

        rendered, document = process_document(
            input_path,
            Configuration(),
        )

        assert rendered
        assert document.configuration == Configuration()


def test_write_output_to_stdout(
    capsys,
):
    write_output(
        "Hello world",
        None,
    )

    captured = capsys.readouterr()

    assert captured.out == "Hello world\n"
    assert captured.err == ""


def test_write_output_to_file(
    tmp_path,
):
    output_path = tmp_path / "output.txt"

    write_output(
        "Hello world",
        output_path,
    )

    assert output_path.read_text(
        encoding="utf-8"
    ) == "Hello world"


def test_has_errors_without_errors():
    class Diagnostic:
        class Severity:
            name = "WARNING"

        severity = Severity()

    class Document:
        diagnostics = [Diagnostic()]

    assert has_errors(Document()) is False


def test_has_errors_with_errors():
    class Diagnostic:
        class Severity:
            name = "ERROR"

        severity = Severity()

    class Document:
        diagnostics = [Diagnostic()]

    assert has_errors(Document()) is True


def test_print_diagnostics_without_diagnostics(
    capsys,
):
    class Document:
        diagnostics = []

    print_diagnostics(Document())

    captured = capsys.readouterr()

    assert captured.out == ""
    assert captured.err == ""


def test_print_diagnostics_with_location(
    capsys,
):
    class Location:
        line = 4
        column = 7

    class Diagnostic:
        class Severity:
            name = "ERROR"

        severity = Severity()
        code = "SANL001"
        location = Location()
        message = "Invalid document."

    class Document:
        diagnostics = [Diagnostic()]

    print_diagnostics(Document())

    captured = capsys.readouterr()

    assert (
        "ERREUR SANL001 — ligne 4, colonne 7\nInvalid document."
        in captured.err
    )


def test_print_diagnostics_without_location(
    capsys,
):
    class Location:
        line = 0
        column = 0

    class Diagnostic:
        class Severity:
            name = "WARNING"

        severity = Severity()
        code = "SANL002"
        location = Location()
        message = "Example warning."

    class Document:
        diagnostics = [Diagnostic()]

    print_diagnostics(Document())

    captured = capsys.readouterr()

    assert (
        "AVERTISSEMENT SANL002\nExample warning."
        in captured.err
    )


def test_main_missing_input(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "missing.sanl"

    result = main(
        [str(input_path)]
    )

    captured = capsys.readouterr()

    assert result == 2
    assert (
        f"Error: input file does not exist: "
        f"{input_path}"
        in captured.err
    )


def test_main_input_is_directory(
    capsys,
    tmp_path,
):
    result = main(
        [str(tmp_path)]
    )

    captured = capsys.readouterr()

    assert result == 2
    assert (
        f"Error: input path is not a file: "
        f"{tmp_path}"
        in captured.err
    )


def test_main_success(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "document.sanl"

    input_path.write_text(
        "TEXT: Hello world\n",
        encoding="utf-8",
    )

    result = main(
        [str(input_path)]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert "Hello world" in captured.out
    assert captured.err == ""


def test_main_writes_output_file(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "document.sanl"
    output_path = tmp_path / "output.txt"

    input_path.write_text(
        "TEXT: Hello world\n",
        encoding="utf-8",
    )

    result = main(
        [
            str(input_path),
            "-o",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert (
        output_path.read_text(
            encoding="utf-8"
        )
        == "TEXT: Hello world\n"
    )
    assert captured.out == ""
    assert captured.err == ""


def test_main_uses_configuration_file(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "document.sanl"
    config_path = tmp_path / "sanl.toml"

    input_path.write_text(
        "TEXT: Hello world\n",
        encoding="utf-8",
    )

    config_path.write_text(
        '[sanl]\n'
        'language = "en"\n'
        'numbering_strategy = "chapter"\n',
        encoding="utf-8",
    )

    result = main(
        [
            str(input_path),
            "--config",
            str(config_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert "Hello world" in captured.out
    assert captured.err == ""


def test_main_invalid_configuration(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "document.sanl"
    config_path = tmp_path / "invalid.toml"

    input_path.write_text(
        "TEXT: Hello world\n",
        encoding="utf-8",
    )

    config_path.write_text(
        '[sanl]\n'
        'numbering_strategy = "invalid"\n',
        encoding="utf-8",
    )

    result = main(
        [
            str(input_path),
            "--config",
            str(config_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 2
    assert captured.out == ""
    assert "Error:" in captured.err


def test_main_publish_uses_project_configuration_for_sla(
    capsys,
    tmp_path,
    monkeypatch,
):
    project = tmp_path / "project"
    project.mkdir()
    source = project / "examples" / "invalid.sla"
    source.parent.mkdir()
    output = tmp_path / "published.sla"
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
    assert "Error: Publication aborted because the SANL document contains errors." in captured.err
    assert "FIGURE requires attribute 'label'." in captured.err
    assert "Page 1, line 1, column 1" in captured.err


def test_main_publish_uses_default_configuration_for_sla(
    capsys,
    tmp_path,
):
    source = tmp_path / "invalid.sla"
    output = tmp_path / "published.sla"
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
    assert "Error: Publication aborted because the SANL document contains errors." in captured.err
    assert "FIGURE requires attribute 'label'." in captured.err
    assert "Page 1, line 1, column 1" in captured.err
    assert "Context: [[FIGURE caption=\"Bad figure\"]]" in captured.err


def test_main_publish_uses_explicit_configuration_for_sla(
    capsys,
    tmp_path,
):
    source = tmp_path / "invalid.sla"
    output = tmp_path / "published.sla"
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

    result = main(
        [
            "publish",
            str(source),
            "--config",
            str(config),
            "--output",
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert result == 1
    assert not output.exists()
    assert "Error: Publication aborted because the SANL document contains errors." in captured.err
    assert "FIGURE requires attribute 'label'." in captured.err


def test_main_publish_official_example(
    capsys,
    tmp_path,
):
    output_path = (
        tmp_path
        / "SANL_Official_Example_published.sla"
    )

    result = main(
        [
            "publish",
            str(EXAMPLE_SLA),
            "-o",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert output_path.exists()
    assert (
        f"Published: {output_path}"
        in captured.out
    )
    assert captured.err == ""


def test_main_publish_missing_sla(
    capsys,
    tmp_path,
):
    input_path = tmp_path / "missing.sla"

    result = main(
        [
            "publish",
            str(input_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 2
    assert captured.out == ""
    assert (
        f"Scribus file not found: {input_path}"
        in captured.err
    )


def test_main_publish_with_explicit_output(
    capsys,
    tmp_path,
):
    output_path = tmp_path / "custom-output.sla"

    result = main(
        [
            "publish",
            str(EXAMPLE_SLA),
            "--output",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert output_path.exists()
    assert captured.err == ""


def test_main_publish_does_not_modify_source(
    capsys,
    tmp_path,
):
    source_before = EXAMPLE_SLA.read_bytes()

    output_path = tmp_path / "published.sla"

    result = main(
        [
            "publish",
            str(EXAMPLE_SLA),
            "-o",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert result == 0
    assert captured.err == ""
    assert EXAMPLE_SLA.read_bytes() == source_before


def test_main_version_constant():
    assert VERSION == "1.1.0"


def test_main_publish_reports_all_unknown_markers(
    capsys,
    tmp_path,
):
    source = tmp_path / "unknown.sla"
    output = tmp_path / "published.sla"

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<SCRIBUSUTF8NEW Version="1.6.0">
    <StoryText>
        <ITEXT CH="[[FAUSSEREF label=&quot;one&quot; title=&quot;One&quot;]]"/>
        <para/>
        <ITEXT CH="Text [[FAUSSEREF label=&quot;two&quot; title=&quot;Two&quot;]]"/>
        <trail/>
    </StoryText>
</SCRIBUSUTF8NEW>
"""

    source.write_text(
        xml,
        encoding="utf-8",
    )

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
        "Erreur: Publication interrompue car le document SANL contient des erreurs."
        in captured.err
    )
    assert (
        "ERREUR SANL309 — ligne 1, colonne 1\nMarqueur SANL inconnu : 'FAUSSEREF'."
        in captured.err
    )
    assert (
        "ERREUR SANL309 — ligne 2, colonne 6\nMarqueur SANL inconnu : 'FAUSSEREF'."
        in captured.err
    )
    assert (
        "erreurs.\n\nERREUR SANL309"
        in captured.err
    )
    assert (
        'Contexte: [[FAUSSEREF label="one" title="One"]] Text [[FAUSSEREF label="two" title="Two"]]\n\n'
        in captured.err
    )


def test_print_diagnostics_localizes_error_prefix_in_english(
    capsys,
):
    class Location:
        line = 4
        column = 7

    class Diagnostic:
        class Severity:
            name = "ERROR"

        severity = Severity()
        code = "SANL001"
        location = Location()
        message = "Invalid document."

    class Document:
        diagnostics = [Diagnostic()]

    print_diagnostics(Document(), language="en")

    captured = capsys.readouterr()

    assert (
        "ERROR SANL001 — line 4, column 7\nInvalid document."
        in captured.err
    )


def test_print_info_diagnostic_uses_info_label(capsys):
    class Location:
        line = 0
        column = 0

    class Diagnostic:
        class Severity:
            name = "INFO"

        severity = Severity()
        code = "SANL003"
        location = Location()
        message = "Informational message."

    class Document:
        diagnostics = [Diagnostic()]

    print_diagnostics(Document())

    captured = capsys.readouterr()
    assert "INFORMATION SANL003\nInformational message." in captured.err
