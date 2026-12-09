
"""
Italian translations.
"""

from .keys import TranslationKey


TRANSLATIONS = {
    #
    # Editorial element names
    #

    TranslationKey.FIGURE: "Figura",
    TranslationKey.TABLE: "Tabella",
    TranslationKey.EQUATION: "Equazione",
    TranslationKey.BOX: "Riquadro",

    #
    # List titles
    #

    TranslationKey.LIST_OF_FIGURES: "Indice delle figure",
    TranslationKey.LIST_OF_TABLES: "Indice delle tabelle",
    TranslationKey.LIST_OF_EQUATIONS: "Indice delle equazioni",

    #
    # CLI and publication messages
    #

    TranslationKey.ERROR_PREFIX: "Errore",
    TranslationKey.DIAGNOSTIC_ERROR_PREFIX: "ERRORE",
    TranslationKey.DIAGNOSTIC_WARNING_PREFIX: "AVVERTENZA",
    TranslationKey.DIAGNOSTIC_INFO_PREFIX: "INFORMAZIONE",
    TranslationKey.PUBLICATION_ABORTED: (
        "Pubblicazione interrotta perché il documento SANL contiene errori."
    ),
    TranslationKey.PAGE: "Pagina",
    TranslationKey.LINE: "Riga",
    TranslationKey.COLUMN: "Colonna",
    TranslationKey.CONTEXT: "Contesto",

    #
    # Diagnostic messages
    #

    TranslationKey.UNKNOWN_REFERENCE:
        "Riferimento sconosciuto: '{label}'.",
    TranslationKey.DUPLICATE_LABEL:
        "Etichetta duplicata: '{label}'.",

    TranslationKey.FIGURE_LABEL_REQUIRED:
        "FIGURE richiede l'attributo 'label'.",
    TranslationKey.FIGURE_CAPTION_REQUIRED:
        "FIGURE richiede l'attributo 'caption'.",

    TranslationKey.TABLE_LABEL_REQUIRED:
        "TABLE richiede l'attributo 'label'.",
    TranslationKey.TABLE_CAPTION_REQUIRED:
        "TABLE richiede l'attributo 'caption'.",

    TranslationKey.EQUATION_LABEL_REQUIRED:
        "EQUATION richiede l'attributo 'label'.",
    TranslationKey.EQUATION_CAPTION_REQUIRED:
        "EQUATION richiede l'attributo 'caption'.",

    TranslationKey.BOX_LABEL_REQUIRED:
        "BOX richiede l'attributo 'label'.",
    TranslationKey.BOX_CAPTION_REQUIRED:
        "BOX richiede l'attributo 'caption'.",

    TranslationKey.CHAPTER_LABEL_REQUIRED:
        "CHAPTER richiede l'attributo 'label'.",
    TranslationKey.CHAPTER_TITLE_REQUIRED:
        "CHAPTER richiede l'attributo 'title'.",
    TranslationKey.CHAPTER_NUMBER_FORBIDDEN:
        "CHAPTER non consente l'attributo 'number'.",

    TranslationKey.INVALID_NUMBERING_STRATEGY: (
        "Strategia di numerazione non valida: '{strategy}'. "
        "Era previsto 'global' oppure 'chapter'."
    ),

    #
    # StoryText marker diagnostics
    #

    TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME:
        "Nome dell'attributo non valido.",
    TranslationKey.MARKER_MISSING_EQUALS:
        'Manca "=" dopo l\'attributo "{name}".',
    TranslationKey.MARKER_UNQUOTED_VALUE: (
        'Il valore dell\'attributo "{name}" deve essere racchiuso tra virgolette.'
    ),
    TranslationKey.MARKER_UNTERMINATED_VALUE:
        'Valore non terminato per l\'attributo "{name}".',
    TranslationKey.MARKER_INVALID_ESCAPE:
        'Sequenza di escape non valida "\\{escape}".',
    TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME:
        "Nome dell'attributo mancante.",
    TranslationKey.MARKER_INVALID:
        "Marcatore SANL non valido o non terminato.",
    TranslationKey.MARKER_EMPTY:
        "Marcatore SANL vuoto.",
    TranslationKey.UNKNOWN_MARKER:
        "Marcatore SANL sconosciuto: '{tag}'.",

    #
    # GUI - Window and controls
    #

    TranslationKey.GUI_WINDOW_TITLE:
        "SANL - Pubblicazione",
    TranslationKey.GUI_DOCUMENT:
        "Documento",
    TranslationKey.GUI_CONFIGURATION:
        "Configurazione",
    TranslationKey.GUI_AUTOMATIC:
        "Automatico",
    TranslationKey.GUI_FILE:
        "File",
    TranslationKey.GUI_BROWSE:
        "Sfoglia...",

    TranslationKey.GUI_LIST_STYLE:
        "Stile elenco",
    TranslationKey.GUI_LIST_STYLE_USER:
        "Utente",
    TranslationKey.GUI_LIST_STYLE_SANL:
        "SANL",

    TranslationKey.GUI_LIST_LEADER:
        "Carattere di riempimento",
    TranslationKey.GUI_LEADER_DOT:
        "Punti",
    TranslationKey.GUI_LEADER_SPACE:
        "Spazi",
    TranslationKey.GUI_LEADER_UNDERSCORE:
        "Trattini bassi",
    TranslationKey.GUI_LEADER_NONE:
        "Nessuno",

    TranslationKey.GUI_CANCEL:
        "Annulla",
    TranslationKey.GUI_PUBLISH:
        "Pubblica",

    #
    # GUI - File dialogs
    #

    TranslationKey.GUI_CONFIG_DIALOG_TITLE:
        "Seleziona la configurazione SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_SANL:
        "Configurazione SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_TOML:
        "File TOML",
    TranslationKey.GUI_CONFIG_FILETYPE_ALL:
        "Tutti i file",

    #
    # GUI - Validation and error messages
    #

    TranslationKey.GUI_SELECT_CONFIG:
        "Selezionare un file di configurazione.",
    TranslationKey.GUI_CONFIG_NOT_FOUND:
        "Il file di configurazione selezionato non esiste.",
    TranslationKey.GUI_NO_DOCUMENT:
        "Nessun documento Scribus è attualmente aperto.",
    TranslationKey.GUI_DOCUMENT_NOT_SAVED:
        "Il documento Scribus corrente non è stato ancora salvato.",
    TranslationKey.GUI_INVALID_DOCUMENT:
        "Il documento corrente non è un file Scribus .sla.",

    TranslationKey.GUI_SANL_EXECUTABLE_NOT_FOUND:
        "Eseguibile SANL non trovato.",
    TranslationKey.GUI_EXPECTED_INSTALLATION:
        "Percorso di installazione previsto:",
    TranslationKey.GUI_DEVELOPMENT_INSTALLATION:
        "Installazione di sviluppo:",

    TranslationKey.GUI_PUBLICATION_FAILED_EXIT_CODE:
        "Pubblicazione SANL non riuscita (codice di uscita {code}).",
    TranslationKey.GUI_PUBLICATION_OUTPUT_NOT_FOUND: (
        "Pubblicazione SANL completata, ma non è stato possibile "
        "individuare il file di output."
    ),

    #
    # GUI - Completion messages
    #

    TranslationKey.GUI_PUBLICATION_OPEN_FAILED: (
        "La pubblicazione è riuscita, ma non è stato possibile "
        "aprire il documento pubblicato."
    ),
    TranslationKey.GUI_PUBLICATION_SUCCESS:
        "Pubblicazione completata con successo.",
}
