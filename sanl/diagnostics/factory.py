"""
SANL - Diagnostic Factory

Create compiler diagnostics using the configured language.
"""

from __future__ import annotations

from ..enums import Severity
from ..i18n.keys import TranslationKey
from ..i18n.translator import Translator
from ..model import (
    Diagnostic,
    SourceLocation,
)

from .codes import DiagnosticCode


class DiagnosticFactory:
    """
    Create compiler diagnostics.
    """

    @staticmethod
    def _translator(language: str) -> Translator:
        """
        Create a translator for diagnostic messages.
        """

        return Translator(language)

    #
    # Reference diagnostics
    #

    @staticmethod
    def unknown_reference(
        label: str,
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.UNKNOWN_REFERENCE.value,
            message=translator.format(
                TranslationKey.UNKNOWN_REFERENCE,
                label=label,
            ),
            location=location,
        )

    @staticmethod
    def duplicate_label(
        label: str,
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.DUPLICATE_LABEL.value,
            message=translator.format(
                TranslationKey.DUPLICATE_LABEL,
                label=label,
            ),
            location=location,
        )

    #
    # Figure diagnostics
    #

    @staticmethod
    def figure_label_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.FIGURE_LABEL_REQUIRED.value,
            message=translator.get(
                TranslationKey.FIGURE_LABEL_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def figure_caption_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.FIGURE_CAPTION_REQUIRED.value,
            message=translator.get(
                TranslationKey.FIGURE_CAPTION_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    
    #
    # Table diagnostics
    #

    @staticmethod
    def table_label_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.TABLE_LABEL_REQUIRED.value,
            message=translator.get(
                TranslationKey.TABLE_LABEL_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def table_caption_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.TABLE_CAPTION_REQUIRED.value,
            message=translator.get(
                TranslationKey.TABLE_CAPTION_REQUIRED
            ),
            location=location,
        )

    #
    # Equation diagnostics
    #

    @staticmethod
    def equation_label_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.EQUATION_LABEL_REQUIRED.value,
            message=translator.get(
                TranslationKey.EQUATION_LABEL_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def equation_caption_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.EQUATION_CAPTION_REQUIRED.value,
            message=translator.get(
                TranslationKey.EQUATION_CAPTION_REQUIRED
            ),
            location=location,
        )

    #
    # Box diagnostics
    #

    @staticmethod
    def box_label_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.BOX_LABEL_REQUIRED.value,
            message=translator.get(
                TranslationKey.BOX_LABEL_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def box_caption_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.BOX_CAPTION_REQUIRED.value,
            message=translator.get(
                TranslationKey.BOX_CAPTION_REQUIRED
            ),
            location=location,
        )

    #
    # Chapter diagnostics
    #

    @staticmethod
    def chapter_label_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.CHAPTER_LABEL_REQUIRED.value,
            message=translator.get(
                TranslationKey.CHAPTER_LABEL_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def chapter_title_required(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.CHAPTER_TITLE_REQUIRED.value,
            message=translator.get(
                TranslationKey.CHAPTER_TITLE_REQUIRED
            ),
            location=location,
        )

    @staticmethod
    def chapter_number_forbidden(
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.CHAPTER_NUMBER_FORBIDDEN.value,
            message=translator.get(
                TranslationKey.CHAPTER_NUMBER_FORBIDDEN
            ),
            location=location,
        )

    #
    # Configuration diagnostics
    #

    @staticmethod
    def invalid_numbering_strategy(
        strategy: str,
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.INVALID_NUMBERING_STRATEGY.value,
            message=translator.format(
                TranslationKey.INVALID_NUMBERING_STRATEGY,
                strategy=strategy,
            ),
            location=location,
        )

    #
    # StoryText marker diagnostics
    #

    @staticmethod
    def unknown_marker(
        tag: str,
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        return Diagnostic(
            severity=Severity.ERROR,
            code=DiagnosticCode.UNKNOWN_MARKER.value,
            message=translator.format(
                TranslationKey.UNKNOWN_MARKER,
                tag=tag,
            ),
            location=location,
        )

    def marker_parse_error(
        error,
        location: SourceLocation,
        language: str = "fr",
    ) -> Diagnostic:

        translator = DiagnosticFactory._translator(language)

        key_mapping = {
            DiagnosticCode.MARKER_INVALID_ATTRIBUTE_NAME.value:
                TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME,

            DiagnosticCode.MARKER_MISSING_EQUALS.value:
                TranslationKey.MARKER_MISSING_EQUALS,

            DiagnosticCode.MARKER_UNQUOTED_VALUE.value:
                TranslationKey.MARKER_UNQUOTED_VALUE,

            DiagnosticCode.MARKER_UNTERMINATED_VALUE.value:
                TranslationKey.MARKER_UNTERMINATED_VALUE,

            DiagnosticCode.MARKER_INVALID_ESCAPE.value:
                TranslationKey.MARKER_INVALID_ESCAPE,

            DiagnosticCode.MARKER_MISSING_ATTRIBUTE_NAME.value:
                TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME,

            DiagnosticCode.MARKER_EMPTY.value:
                TranslationKey.MARKER_EMPTY,

            DiagnosticCode.MARKER_INVALID.value:
                TranslationKey.MARKER_INVALID,
        }

        key = key_mapping.get(error.code)

        if key is None:
            message = translator.get(
                TranslationKey.MARKER_INVALID
            )
        elif key in {
            TranslationKey.MARKER_MISSING_EQUALS,
            TranslationKey.MARKER_UNQUOTED_VALUE,
            TranslationKey.MARKER_UNTERMINATED_VALUE,
            TranslationKey.MARKER_INVALID_ESCAPE,
        }:
            message = translator.format(
                key,
                name=getattr(error, "attribute_name", ""),
                escape=getattr(error, "escape", ""),
            )
        else:
            message = translator.get(key)

        return Diagnostic(
            severity=Severity.ERROR,
            code=error.code,
            message=message,
            location=location,
        )