
"""
SANL translation keys.
"""

from enum import Enum, auto


class TranslationKey(Enum):

    #
    # Editorial element names
    #

    FIGURE = auto()
    TABLE = auto()
    EQUATION = auto()
    BOX = auto()

    #
    # List titles
    #

    LIST_OF_FIGURES = auto()
    LIST_OF_TABLES = auto()
    LIST_OF_EQUATIONS = auto()

    #
    # CLI and publication messages
    #

    ERROR_PREFIX = auto()
    DIAGNOSTIC_ERROR_PREFIX = auto()
    DIAGNOSTIC_WARNING_PREFIX = auto()
    DIAGNOSTIC_INFO_PREFIX = auto()
    PUBLICATION_ABORTED = auto()
    PAGE = auto()
    LINE = auto()
    COLUMN = auto()
    CONTEXT = auto()

    #
    # Diagnostic messages
    #

    UNKNOWN_REFERENCE = auto()
    DUPLICATE_LABEL = auto()

    FIGURE_LABEL_REQUIRED = auto()
    FIGURE_CAPTION_REQUIRED = auto()

    TABLE_LABEL_REQUIRED = auto()
    TABLE_CAPTION_REQUIRED = auto()

    EQUATION_LABEL_REQUIRED = auto()
    EQUATION_CAPTION_REQUIRED = auto()

    BOX_LABEL_REQUIRED = auto()
    BOX_CAPTION_REQUIRED = auto()

    CHAPTER_LABEL_REQUIRED = auto()
    CHAPTER_TITLE_REQUIRED = auto()
    CHAPTER_NUMBER_FORBIDDEN = auto()

    INVALID_NUMBERING_STRATEGY = auto()

    #
    # StoryText marker diagnostics
    #

    MARKER_INVALID_ATTRIBUTE_NAME = auto()
    MARKER_MISSING_EQUALS = auto()
    MARKER_UNQUOTED_VALUE = auto()
    MARKER_UNTERMINATED_VALUE = auto()
    MARKER_INVALID_ESCAPE = auto()
    MARKER_MISSING_ATTRIBUTE_NAME = auto()
    MARKER_INVALID = auto()
    MARKER_EMPTY = auto()
    UNKNOWN_MARKER = auto()

    #
    # GUI - Window and controls
    #

    GUI_WINDOW_TITLE = auto()
    GUI_DOCUMENT = auto()
    GUI_CONFIGURATION = auto()
    GUI_AUTOMATIC = auto()
    GUI_FILE = auto()
    GUI_BROWSE = auto()

    GUI_LIST_STYLE = auto()
    GUI_LIST_STYLE_USER = auto()
    GUI_LIST_STYLE_SANL = auto()

    GUI_LIST_LEADER = auto()
    GUI_LEADER_DOT = auto()
    GUI_LEADER_SPACE = auto()
    GUI_LEADER_UNDERSCORE = auto()
    GUI_LEADER_NONE = auto()

    GUI_CANCEL = auto()
    GUI_PUBLISH = auto()

    #
    # GUI - File dialogs
    #

    GUI_CONFIG_DIALOG_TITLE = auto()
    GUI_CONFIG_FILETYPE_SANL = auto()
    GUI_CONFIG_FILETYPE_TOML = auto()
    GUI_CONFIG_FILETYPE_ALL = auto()

    #
    # GUI - Validation and error messages
    #

    GUI_SELECT_CONFIG = auto()
    GUI_CONFIG_NOT_FOUND = auto()
    GUI_NO_DOCUMENT = auto()
    GUI_DOCUMENT_NOT_SAVED = auto()
    GUI_INVALID_DOCUMENT = auto()

    GUI_SANL_EXECUTABLE_NOT_FOUND = auto()
    GUI_EXPECTED_INSTALLATION = auto()
    GUI_DEVELOPMENT_INSTALLATION = auto()
    GUI_PUBLICATION_FAILED_EXIT_CODE = auto()
    GUI_PUBLICATION_OUTPUT_NOT_FOUND = auto()

    #
    # GUI - Completion messages
    #

    GUI_PUBLICATION_OPEN_FAILED = auto()
    GUI_PUBLICATION_SUCCESS = auto()
