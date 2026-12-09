"""
SANL - StoryText Marker Parser

Parses SANL markers embedded in Scribus StoryText.

The parser is independent from Scribus XML and translation.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(slots=True)
class ParsedMarker:
    """
    Parsed representation of a SANL marker.
    """

    tag: str
    attributes: dict[str, str]


@dataclass(slots=True)
class MarkerParseError:
    """
    Describes a SANL marker parsing error.

    The message is retained for compatibility with the parser API.
    DiagnosticFactory is responsible for localized user-facing text.
    """

    code: str
    message: str
    position: int
    attribute_name: str = ""
    escape: str = ""


class StoryTextMarkerParser:
    """
    Parse SANL markers from StoryText text.
    """

    _MARKER_RE = re.compile(
        r"\[\[(?P<tag>[A-Z_]+)"
        r"(?P<body>.*?)"
        r"\]\]",
        re.DOTALL,
    )

    def parse(
        self,
        marker: str,
    ) -> ParsedMarker | None:
        """
        Parse a complete SANL marker.

        Returns None when the marker is invalid.
        """

        result = self.parse_with_error(marker)

        if isinstance(result, MarkerParseError):
            return None

        return result

    def parse_with_error(
        self,
        marker: str,
    ) -> ParsedMarker | MarkerParseError:
        """
        Parse a complete SANL marker.

        Returns a ParsedMarker on success or a MarkerParseError
        describing the first syntax error encountered.
        """

        if not marker:
            return MarkerParseError(
                code="SANL307",
                message="Empty SANL marker.",
                position=0,
            )

        match = self._MARKER_RE.fullmatch(marker)

        if match is None:
            return MarkerParseError(
                code="SANL308",
                message="Invalid or unterminated SANL marker.",
                position=0,
            )

        tag = match.group("tag")
        body = match.group("body")

        result = self._parse_attributes_with_error(body)

        if isinstance(result, MarkerParseError):
            result.position += match.start("body")
            return result

        return ParsedMarker(
            tag=tag,
            attributes=result,
        )

    def _parse_attributes_with_error(
        self,
        body: str,
    ) -> dict[str, str] | MarkerParseError:
        """
        Parse SANL attributes and report the first syntax error.
        """

        attributes: dict[str, str] = {}

        position = 0
        length = len(body)

        while position < length:

            while position < length and body[position] in "\r\n\t ":
                position += 1

            if position >= length:
                break

            attribute_start = position

            if not body[position].isalpha():

                if body[position] == "=":
                    return MarkerParseError(
                        code="SANL306",
                        message="Missing attribute name.",
                        position=position,
                    )

                return MarkerParseError(
                    code="SANL301",
                    message="Invalid attribute name.",
                    position=position,
                )

            position += 1

            while (
                position < length
                and (
                    body[position].isalnum()
                    or body[position] == "_"
                )
            ):
                position += 1

            name = body[
                attribute_start:position
            ]

            while position < length and body[position] in " \t":
                position += 1

            if position >= length or body[position] != "=":

                return MarkerParseError(
                    code="SANL302",
                    message=(
                        f'Missing "=" after attribute '
                        f'"{name}".'
                    ),
                    position=position,
                    attribute_name=name,
                )

            position += 1

            while position < length and body[position] in " \t":
                position += 1

            if position >= length or body[position] != '"':

                return MarkerParseError(
                    code="SANL303",
                    message=(
                        f'Attribute "{name}" '
                        "must have a quoted value."
                    ),
                    position=position,
                    attribute_name=name,
                )

            position += 1

            value_parts: list[str] = []
            value_start = position

            while position < length:

                character = body[position]

                if character == "\\":

                    escape_position = position

                    position += 1

                    if position >= length:

                        return MarkerParseError(
                            code="SANL304",
                            message=(
                                f'Unterminated value for '
                                f'attribute "{name}".'
                            ),
                            position=escape_position,
                            attribute_name=name,
                        )

                    escaped = body[position]

                    if escaped == '"':
                        value_parts.append('"')

                    elif escaped == "\\":
                        value_parts.append("\\")

                    else:

                        return MarkerParseError(
                            code="SANL305",
                            message=(
                                f"Invalid escape sequence "
                                f'"\\{escaped}".'
                            ),
                            position=escape_position,
                            attribute_name=name,
                            escape=escaped,
                        )

                    position += 1
                    continue

                if character == '"':

                    position += 1

                    attributes[name] = "".join(
                        value_parts
                    )

                    break

                value_parts.append(character)
                position += 1

            else:

                return MarkerParseError(
                    code="SANL304",
                    message=(
                        f'Unterminated value for '
                        f'attribute "{name}".'
                    ),
                    position=value_start,
                    attribute_name=name,
                )

        return attributes

    def find_first_with_error(
        self,
        text: str,
    ) -> tuple[str, ParsedMarker | MarkerParseError] | None:
        """
        Find and parse the first SANL marker in text.
        """

        if not text:
            return None

        match = self._MARKER_RE.search(text)

        if match is None:
            return None

        marker = match.group(0)
        result = self.parse_with_error(marker)

        return marker, result

    def find_first(
        self,
        text: str,
    ) -> tuple[str, ParsedMarker] | None:
        """
        Find and parse the first SANL marker in text.

        Invalid markers are ignored for compatibility with
        the previous API.
        """

        if not text:
            return None

        match = self._MARKER_RE.search(text)

        if match is None:
            return None

        marker = match.group(0)
        parsed = self.parse(marker)

        if parsed is None:
            return None

        return marker, parsed