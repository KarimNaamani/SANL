
"""
English translations.
"""

from .keys import TranslationKey


TRANSLATIONS = {
    #
    # Editorial element names
    #

    TranslationKey.FIGURE: "Figure",
    TranslationKey.TABLE: "Table",
    TranslationKey.EQUATION: "Equation",
    TranslationKey.BOX: "Box",

    #
    # List titles
    #

    TranslationKey.LIST_OF_FIGURES: "List of Figures",
    TranslationKey.LIST_OF_TABLES: "List of Tables",
    TranslationKey.LIST_OF_EQUATIONS: "List of Equations",

    #
    # CLI and publication messages
    #

    TranslationKey.ERROR_PREFIX: "Error",
    TranslationKey.DIAGNOSTIC_ERROR_PREFIX: "ERROR",
    TranslationKey.DIAGNOSTIC_WARNING_PREFIX: "WARNING",
    TranslationKey.DIAGNOSTIC_INFO_PREFIX: "INFO",
    TranslationKey.PUBLICATION_ABORTED: (
        "Publication aborted because the SANL document contains errors."
    ),
    TranslationKey.PAGE: "Page",
    TranslationKey.LINE: "line",
    TranslationKey.COLUMN: "column",
    TranslationKey.CONTEXT: "Context",

    #
    # Diagnostic messages
    #

    TranslationKey.UNKNOWN_REFERENCE: "Unknown reference: '{label}'.",
    TranslationKey.DUPLICATE_LABEL: "Duplicate label: '{label}'.",

    TranslationKey.FIGURE_LABEL_REQUIRED:
        "FIGURE requires attribute 'label'.",
    TranslationKey.FIGURE_CAPTION_REQUIRED:
        "FIGURE requires attribute 'caption'.",

    TranslationKey.TABLE_LABEL_REQUIRED:
        "TABLE requires attribute 'label'.",
    TranslationKey.TABLE_CAPTION_REQUIRED:
        "TABLE requires attribute 'caption'.",

    TranslationKey.EQUATION_LABEL_REQUIRED:
        "EQUATION requires attribute 'label'.",
    TranslationKey.EQUATION_CAPTION_REQUIRED:
        "EQUATION requires attribute 'caption'.",

    TranslationKey.BOX_LABEL_REQUIRED:
        "BOX requires attribute 'label'.",
    TranslationKey.BOX_CAPTION_REQUIRED:
        "BOX requires attribute 'caption'.",

    TranslationKey.CHAPTER_LABEL_REQUIRED:
        "CHAPTER requires attribute 'label'.",
    TranslationKey.CHAPTER_TITLE_REQUIRED:
        "CHAPTER requires attribute 'title'.",
    TranslationKey.CHAPTER_NUMBER_FORBIDDEN:
        "CHAPTER does not allow attribute 'number'.",

    TranslationKey.INVALID_NUMBERING_STRATEGY: (
        "Invalid numbering strategy: '{strategy}'. "
        "Expected 'global' or 'chapter'."
    ),

    #
    # StoryText marker diagnostics
    #

    TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME:
        "Invalid attribute name.",
    TranslationKey.MARKER_MISSING_EQUALS:
        'Missing "=" after attribute "{name}".',
    TranslationKey.MARKER_UNQUOTED_VALUE: (
        'Attribute "{name}" must have a quoted value.'
    ),
    TranslationKey.MARKER_UNTERMINATED_VALUE:
        'Unterminated value for attribute "{name}".',
    TranslationKey.MARKER_INVALID_ESCAPE:
        'Invalid escape sequence "\\{escape}".',
    TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME:
        "Missing attribute name.",
    TranslationKey.MARKER_INVALID:
        "Invalid or unterminated SANL marker.",
    TranslationKey.MARKER_EMPTY:
        "Empty SANL marker.",
    TranslationKey.UNKNOWN_MARKER:
        "Unknown SANL marker: '{tag}'.",

    #
    # GUI - Window and controls
    #

    TranslationKey.GUI_WINDOW_TITLE: "SANL - Publication",
    TranslationKey.GUI_DOCUMENT: "Document",
    TranslationKey.GUI_CONFIGURATION: "Configuration",
    TranslationKey.GUI_AUTOMATIC: "Automatic",
    TranslationKey.GUI_FILE: "File",
    TranslationKey.GUI_BROWSE: "Browse...",

    TranslationKey.GUI_LIST_STYLE: "List style",
    TranslationKey.GUI_LIST_STYLE_USER: "User",
    TranslationKey.GUI_LIST_STYLE_SANL: "SANL",

    TranslationKey.GUI_LIST_LEADER: "List leader",
    TranslationKey.GUI_LEADER_DOT: "Dot",
    TranslationKey.GUI_LEADER_SPACE: "Space",
    TranslationKey.GUI_LEADER_UNDERSCORE: "Underscore",
    TranslationKey.GUI_LEADER_NONE: "None",

    TranslationKey.GUI_CANCEL: "Cancel",
    TranslationKey.GUI_PUBLISH: "Publish",

    #
    # GUI - File dialogs
    #

    TranslationKey.GUI_CONFIG_DIALOG_TITLE:
        "Select SANL configuration",
    TranslationKey.GUI_CONFIG_FILETYPE_SANL:
        "SANL configuration",
    TranslationKey.GUI_CONFIG_FILETYPE_TOML:
        "TOML files",
    TranslationKey.GUI_CONFIG_FILETYPE_ALL:
        "All files",

    #
    # GUI - Validation and error messages
    #

    TranslationKey.GUI_SELECT_CONFIG:
        "Please select a configuration file.",
    TranslationKey.GUI_CONFIG_NOT_FOUND:
        "The selected configuration file does not exist.",
    TranslationKey.GUI_NO_DOCUMENT:
        "No Scribus document is currently open.",
    TranslationKey.GUI_DOCUMENT_NOT_SAVED:
        "The current Scribus document has not been saved yet.",
    TranslationKey.GUI_INVALID_DOCUMENT:
        "The current document is not a Scribus .sla file.",

    TranslationKey.GUI_SANL_EXECUTABLE_NOT_FOUND:
        "SANL executable not found.",
    TranslationKey.GUI_EXPECTED_INSTALLATION:
        "Expected installation:",
    TranslationKey.GUI_DEVELOPMENT_INSTALLATION:
        "Development installation:",

    TranslationKey.GUI_PUBLICATION_FAILED_EXIT_CODE:
        "SANL publication failed with exit code {code}.",
    TranslationKey.GUI_PUBLICATION_OUTPUT_NOT_FOUND: (
        "SANL publication completed, but the output "
        "file could not be determined."
    ),

    #
    # GUI - Completion messages
    #

    TranslationKey.GUI_PUBLICATION_OPEN_FAILED: (
        "Publication completed, but the published "
        "document could not be opened."
    ),
    TranslationKey.GUI_PUBLICATION_SUCCESS:
        "Publication completed successfully.",
}
