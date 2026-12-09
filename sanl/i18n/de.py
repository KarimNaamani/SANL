
"""
German translations.
"""

from .keys import TranslationKey


TRANSLATIONS = {
    #
    # Editorial element names
    #

    TranslationKey.FIGURE: "Abbildung",
    TranslationKey.TABLE: "Tabelle",
    TranslationKey.EQUATION: "Gleichung",
    TranslationKey.BOX: "Kasten",

    #
    # List titles
    #

    TranslationKey.LIST_OF_FIGURES: "Abbildungsverzeichnis",
    TranslationKey.LIST_OF_TABLES: "Tabellenverzeichnis",
    TranslationKey.LIST_OF_EQUATIONS: "Gleichungsverzeichnis",

    #
    # CLI and publication messages
    #

    TranslationKey.ERROR_PREFIX: "Fehler",
    TranslationKey.DIAGNOSTIC_ERROR_PREFIX: "FEHLER",
    TranslationKey.DIAGNOSTIC_WARNING_PREFIX: "WARNUNG",
    TranslationKey.DIAGNOSTIC_INFO_PREFIX: "INFO",
    TranslationKey.PUBLICATION_ABORTED: (
        "Veröffentlichung abgebrochen, da das SANL-Dokument Fehler enthält."
    ),
    TranslationKey.PAGE: "Seite",
    TranslationKey.LINE: "Zeile",
    TranslationKey.COLUMN: "Spalte",
    TranslationKey.CONTEXT: "Kontext",

    #
    # Diagnostic messages
    #

    TranslationKey.UNKNOWN_REFERENCE:
        "Unbekannte Referenz: '{label}'.",
    TranslationKey.DUPLICATE_LABEL:
        "Doppelte Bezeichnung: '{label}'.",

    TranslationKey.FIGURE_LABEL_REQUIRED:
        "FIGURE erfordert das Attribut 'label'.",
    TranslationKey.FIGURE_CAPTION_REQUIRED:
        "FIGURE erfordert das Attribut 'caption'.",

    TranslationKey.TABLE_LABEL_REQUIRED:
        "TABLE erfordert das Attribut 'label'.",
    TranslationKey.TABLE_CAPTION_REQUIRED:
        "TABLE erfordert das Attribut 'caption'.",

    TranslationKey.EQUATION_LABEL_REQUIRED:
        "EQUATION erfordert das Attribut 'label'.",
    TranslationKey.EQUATION_CAPTION_REQUIRED:
        "EQUATION erfordert das Attribut 'caption'.",

    TranslationKey.BOX_LABEL_REQUIRED:
        "BOX erfordert das Attribut 'label'.",
    TranslationKey.BOX_CAPTION_REQUIRED:
        "BOX erfordert das Attribut 'caption'.",

    TranslationKey.CHAPTER_LABEL_REQUIRED:
        "CHAPTER erfordert das Attribut 'label'.",
    TranslationKey.CHAPTER_TITLE_REQUIRED:
        "CHAPTER erfordert das Attribut 'title'.",
    TranslationKey.CHAPTER_NUMBER_FORBIDDEN:
        "CHAPTER erlaubt das Attribut 'number' nicht.",

    TranslationKey.INVALID_NUMBERING_STRATEGY: (
        "Ungültige Nummerierungsstrategie: '{strategy}'. "
        "Erwartet wird 'global' oder 'chapter'."
    ),

    #
    # StoryText marker diagnostics
    #

    TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME:
        "Ungültiger Attributname.",
    TranslationKey.MARKER_MISSING_EQUALS:
        'Fehlendes "=" nach Attribut "{name}".',
    TranslationKey.MARKER_UNQUOTED_VALUE: (
        'Das Attribut "{name}" muss einen Wert in Anführungszeichen enthalten.'
    ),
    TranslationKey.MARKER_UNTERMINATED_VALUE:
        'Nicht abgeschlossener Wert für Attribut "{name}".',
    TranslationKey.MARKER_INVALID_ESCAPE:
        'Ungültige Escape-Sequenz "\\{escape}".',
    TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME:
        "Fehlender Attributname.",
    TranslationKey.MARKER_INVALID:
        "Ungültiger oder nicht abgeschlossener SANL-Marker.",
    TranslationKey.MARKER_EMPTY:
        "Leerer SANL-Marker.",
    TranslationKey.UNKNOWN_MARKER:
        "Unbekannter SANL-Marker: '{tag}'.",

    #
    # GUI - Window and controls
    #

    TranslationKey.GUI_WINDOW_TITLE:
        "SANL - Veröffentlichung",
    TranslationKey.GUI_DOCUMENT:
        "Dokument",
    TranslationKey.GUI_CONFIGURATION:
        "Konfiguration",
    TranslationKey.GUI_AUTOMATIC:
        "Automatisch",
    TranslationKey.GUI_FILE:
        "Datei",
    TranslationKey.GUI_BROWSE:
        "Durchsuchen...",

    TranslationKey.GUI_LIST_STYLE:
        "Listenstil",
    TranslationKey.GUI_LIST_STYLE_USER:
        "Benutzer",
    TranslationKey.GUI_LIST_STYLE_SANL:
        "SANL",

    TranslationKey.GUI_LIST_LEADER:
        "Füllzeichen",
    TranslationKey.GUI_LEADER_DOT:
        "Punkte",
    TranslationKey.GUI_LEADER_SPACE:
        "Leerzeichen",
    TranslationKey.GUI_LEADER_UNDERSCORE:
        "Unterstriche",
    TranslationKey.GUI_LEADER_NONE:
        "Keines",

    TranslationKey.GUI_CANCEL:
        "Abbrechen",
    TranslationKey.GUI_PUBLISH:
        "Veröffentlichen",

    #
    # GUI - File dialogs
    #

    TranslationKey.GUI_CONFIG_DIALOG_TITLE:
        "SANL-Konfiguration auswählen",
    TranslationKey.GUI_CONFIG_FILETYPE_SANL:
        "SANL-Konfiguration",
    TranslationKey.GUI_CONFIG_FILETYPE_TOML:
        "TOML-Dateien",
    TranslationKey.GUI_CONFIG_FILETYPE_ALL:
        "Alle Dateien",

    #
    # GUI - Validation and error messages
    #

    TranslationKey.GUI_SELECT_CONFIG:
        "Bitte wählen Sie eine Konfigurationsdatei aus.",
    TranslationKey.GUI_CONFIG_NOT_FOUND:
        "Die ausgewählte Konfigurationsdatei ist nicht vorhanden.",
    TranslationKey.GUI_NO_DOCUMENT:
        "Derzeit ist kein Scribus-Dokument geöffnet.",
    TranslationKey.GUI_DOCUMENT_NOT_SAVED:
        "Das aktuelle Scribus-Dokument wurde noch nicht gespeichert.",
    TranslationKey.GUI_INVALID_DOCUMENT:
        "Das aktuelle Dokument ist keine Scribus-.sla-Datei.",

    TranslationKey.GUI_SANL_EXECUTABLE_NOT_FOUND:
        "SANL-Programmdatei nicht gefunden.",
    TranslationKey.GUI_EXPECTED_INSTALLATION:
        "Erwarteter Installationspfad:",
    TranslationKey.GUI_DEVELOPMENT_INSTALLATION:
        "Entwicklungsinstallation:",

    TranslationKey.GUI_PUBLICATION_FAILED_EXIT_CODE:
        "SANL-Veröffentlichung fehlgeschlagen (Exit-Code {code}).",
    TranslationKey.GUI_PUBLICATION_OUTPUT_NOT_FOUND: (
        "SANL-Veröffentlichung abgeschlossen, aber die "
        "Ausgabedatei konnte nicht ermittelt werden."
    ),

    #
    # GUI - Completion messages
    #

    TranslationKey.GUI_PUBLICATION_OPEN_FAILED: (
        "Die Veröffentlichung war erfolgreich, aber das "
        "veröffentlichte Dokument konnte nicht geöffnet werden."
    ),
    TranslationKey.GUI_PUBLICATION_SUCCESS:
        "Veröffentlichung erfolgreich abgeschlossen.",
}
