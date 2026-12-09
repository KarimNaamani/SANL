"""
SANL - Command Line Interface

Provides the command line entry point for SANL.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .lexer import Lexer
from .model import Configuration
from .parser import Parser
from .publish import PublicationError, publish_sla
from .i18n.keys import TranslationKey
from .i18n.translator import Translator
from .renderer.text_renderer import TextRenderer
from .semantic.analyzer import SemanticAnalyzer

VERSION = "1.1.0"


class SANLArgumentParser(argparse.ArgumentParser):
    """
    Argument parser with compatibility support for the legacy
    ``sanl <input.sanl>`` invocation.
    """

    def parse_args(
        self,
        args: list[str] | None = None,
        namespace=None,
    ):
        values = list(
            sys.argv[1:] if args is None else args
        )

        if (
            values
            and values[0] not in {
                "render",
                "publish",
                "-h",
                "--help",
                "--version",
            }
            and not values[0].startswith("-")
        ):
            legacy = argparse.ArgumentParser(
                prog=self.prog,
                description=self.description,
            )

            legacy.add_argument(
                "input",
                type=Path,
            )
            legacy.add_argument(
                "-c",
                "--config",
                type=Path,
            )
            legacy.add_argument(
                "-o",
                "--output",
                type=Path,
            )

            return legacy.parse_args(values)

        return super().parse_args(
            args,
            namespace,
        )


def load_configuration(
    input_path: Path,
    config_path: Path | None,
) -> Configuration:
    """
    Load the SANL configuration.
    """

    if config_path is not None:
        return Configuration.from_toml(
            config_path
        )

    local_path = input_path.parent / "sanl.toml"

    if local_path.exists():
        return Configuration.from_toml(
            local_path
        )

    project_path = Path.cwd() / "sanl.toml"

    if project_path.exists():
        return Configuration.from_toml(
            project_path
        )

    return Configuration()


def process_document(
    input_path: Path,
    configuration: Configuration,
):
    """
    Process a SANL document.
    """

    text = input_path.read_text(
        encoding="utf-8"
    )

    document = Parser().parse(
        Lexer().tokenize(text)
    )

    document.configuration = configuration

    SemanticAnalyzer().analyze(
        document
    )

    rendered = TextRenderer().render(
        document
    )

    return rendered, document


def _format_diagnostic(
    diagnostic,
    translator: Translator,
) -> str:
    """Format one diagnostic with localized source information."""

    location = diagnostic.location

    severity_name = getattr(diagnostic.severity, "name", "ERROR")
    severity_keys = {
        "ERROR": TranslationKey.DIAGNOSTIC_ERROR_PREFIX,
        "WARNING": TranslationKey.DIAGNOSTIC_WARNING_PREFIX,
        "INFO": TranslationKey.DIAGNOSTIC_INFO_PREFIX,
    }
    severity_key = severity_keys.get(
        severity_name,
        TranslationKey.DIAGNOSTIC_ERROR_PREFIX,
    )

    parts = [
        f"{translator.get(severity_key)} {diagnostic.code}"
    ]

    page = getattr(location, "page", 0)
    line = getattr(location, "line", 0)
    column = getattr(location, "column", 0)
    context = getattr(location, "context", "")

    if page > 0:
        parts.append(
            f"{translator.get(TranslationKey.PAGE)} "
            f"{page}"
        )

    if line > 0:
        parts.append(
            f"{translator.get(TranslationKey.LINE)} "
            f"{line}"
        )

    if column > 0:
        parts.append(
            f"{translator.get(TranslationKey.COLUMN)} "
            f"{column}"
        )

    if len(parts) > 2:
        header = " — ".join(
            (
                parts[0],
                ", ".join(parts[1:]),
            )
        )
    else:
        header = parts[0]

    result = f"{header}\n{diagnostic.message}"

    if context:
        result += (
            f"\n{translator.get(TranslationKey.CONTEXT)}: "
            f"{context}"
        )

    return result


def print_diagnostics(
    document,
    language: str = "fr",
) -> None:
    """
    Print semantic diagnostics.
    """

    if not document.diagnostics:
        return

    translator = Translator(language)

    print(file=sys.stderr)

    for diagnostic in document.diagnostics:
        print(
            _format_diagnostic(
                diagnostic,
                translator,
            ),
            file=sys.stderr,
        )
        print(file=sys.stderr)


def print_diagnostic_list(
    diagnostics,
    language: str = "fr",
) -> None:
    """
    Print a list of diagnostics.
    """

    translator = Translator(language)

    for diagnostic in diagnostics:
        print(
            _format_diagnostic(
                diagnostic,
                translator,
            ),
            file=sys.stderr,
        )
        print(file=sys.stderr)

def has_errors(document) -> bool:
    """
    Return whether semantic errors exist.
    """

    return any(
        diagnostic.severity.name == "ERROR"
        for diagnostic in document.diagnostics
    )


def write_output(
    rendered: str,
    output_path: Path | None,
) -> None:
    """
    Write rendered text to stdout or to a file.
    """

    if output_path is None:
        print(rendered)
        return

    output_path.write_text(
        rendered,
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    """
    Build the SANL command line parser.
    """

    parser = SANLArgumentParser(
        prog="sanl",
        description="Scribus Auto Numbering Language",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
    )

    subparsers = parser.add_subparsers(
        dest="command",
    )

    render = subparsers.add_parser(
        "render",
        help="Render a SANL document",
    )

    render.add_argument(
        "input",
        type=Path,
        help="Path to the SANL input file.",
    )

    render.add_argument(
        "-c",
        "--config",
        type=Path,
        help="Path to the SANL TOML configuration file.",
    )

    render.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write the rendered text to this file.",
    )

    publish = subparsers.add_parser(
        "publish",
        help="Publish SANL markers inside a Scribus document",
    )

    publish.add_argument(
        "sla",
        type=Path,
        help="Input Scribus (.sla) document.",
    )

    publish.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Published Scribus output (.sla).",
    )

    publish.add_argument(
        "-c",
        "--config",
        type=Path,
        help="Path to the SANL TOML configuration file.",
    )

    publish.add_argument(
        "--list-style",
        choices=("user", "sanl"),
        default="user",
        help="List style mode: user (default) or sanl.",
    )

    publish.add_argument(
        "--list-leader",
        choices=("dot", "space", "underscore", "none"),
        default=None,
        help="List leader; valid only with --list-style sanl.",
    )

    parser.add_argument(
        "legacy_input",
        nargs="?",
        type=Path,
        help=argparse.SUPPRESS,
    )

    parser.add_argument(
        "-c",
        "--config",
        dest="legacy_config",
        type=Path,
        help=argparse.SUPPRESS,
    )

    parser.add_argument(
        "-o",
        "--output",
        dest="legacy_output",
        type=Path,
        help=argparse.SUPPRESS,
    )

    return parser


def execute_render(
    input_path: Path,
    config_path: Path | None,
    output_path: Path | None,
) -> int:
    """
    Execute SANL text rendering.
    """

    if not input_path.exists():
        print(
            f"Error: input file does not exist: {input_path}",
            file=sys.stderr,
        )
        return 2

    if not input_path.is_file():
        print(
            f"Error: input path is not a file: {input_path}",
            file=sys.stderr,
        )
        return 2

    try:
        configuration = load_configuration(
            input_path,
            config_path,
        )

        rendered, document = process_document(
            input_path,
            configuration,
        )

        write_output(
            rendered,
            output_path,
        )

        print_diagnostics(document)

        if has_errors(document):
            return 1

        return 0

    except (OSError, ValueError) as error:
        print(
            f"Error: {error}",
            file=sys.stderr,
        )
        return 2


def execute_publish(
    scribus_file: Path,
    output_file: Path | None,
    list_style: str,
    list_leader: str | None,
    config_path: Path | None,
) -> int:
    """
    Execute Scribus publication.
    """

    try:
        generated = publish_sla(
            input_sla=scribus_file,
            output_sla=output_file,
            list_style=list_style,
            list_leader=list_leader,
            config_path=config_path,
        )

        print(
            f"Published: {generated}"
        )

        return 0

    except PublicationError as error:
        translator = Translator(
            error.language
        )

        print(
            f"{translator.get(TranslationKey.ERROR_PREFIX)}: {error}",
            file=sys.stderr,
        )
        print(file=sys.stderr)

        print_diagnostic_list(
            error.diagnostics,
            error.language,
        )

        return 1

    except (OSError, ValueError) as error:
        print(
            f"Error: {error}",
            file=sys.stderr,
        )
        return 2


def main(
    argv: list[str] | None = None,
) -> int:
    """
    Execute the SANL command line interface.
    """

    parser = build_parser()
    args = parser.parse_args(argv)

    command = getattr(args, "command", None)

    if command == "publish":
        return execute_publish(
            scribus_file=args.sla,
            output_file=args.output,
            list_style=args.list_style,
            list_leader=args.list_leader,
            config_path=args.config,
        )

    if command == "render":
        return execute_render(
            input_path=args.input,
            config_path=args.config,
            output_path=args.output,
        )

    if (
        command is None
        and getattr(args, "input", None) is not None
    ):
        return execute_render(
            args.input,
            args.config,
            args.output,
        )

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
