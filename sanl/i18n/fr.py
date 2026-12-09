
"""
French translations.
"""

from .keys import TranslationKey


TRANSLATIONS = {
    #
    # Editorial element names
    #

    TranslationKey.FIGURE: "Figure",
    TranslationKey.TABLE: "Tableau",
    TranslationKey.EQUATION: "Équation",
    TranslationKey.BOX: "Encadré",

    #
    # List titles
    #

    TranslationKey.LIST_OF_FIGURES: "Liste des figures",
    TranslationKey.LIST_OF_TABLES: "Liste des tableaux",
    TranslationKey.LIST_OF_EQUATIONS: "Liste des équations",

    #
    # CLI and publication messages
    #

    TranslationKey.ERROR_PREFIX: "Erreur",
    TranslationKey.DIAGNOSTIC_ERROR_PREFIX: "ERREUR",
    TranslationKey.DIAGNOSTIC_WARNING_PREFIX: "AVERTISSEMENT",
    TranslationKey.DIAGNOSTIC_INFO_PREFIX: "INFORMATION",
    TranslationKey.PUBLICATION_ABORTED: (
        "Publication interrompue car le document SANL contient des erreurs."
    ),
    TranslationKey.PAGE: "Page",
    TranslationKey.LINE: "ligne",
    TranslationKey.COLUMN: "colonne",
    TranslationKey.CONTEXT: "Contexte",

    #
    # Diagnostic messages
    #

    TranslationKey.UNKNOWN_REFERENCE:
        "Référence inconnue : '{label}'.",
    TranslationKey.DUPLICATE_LABEL:
        "Étiquette dupliquée : '{label}'.",

    TranslationKey.FIGURE_LABEL_REQUIRED:
        "FIGURE nécessite l'attribut 'label'.",
    TranslationKey.FIGURE_CAPTION_REQUIRED:
        "FIGURE nécessite l'attribut 'caption'.",

    TranslationKey.TABLE_LABEL_REQUIRED:
        "TABLE nécessite l'attribut 'label'.",
    TranslationKey.TABLE_CAPTION_REQUIRED:
        "TABLE nécessite l'attribut 'caption'.",

    TranslationKey.EQUATION_LABEL_REQUIRED:
        "EQUATION nécessite l'attribut 'label'.",
    TranslationKey.EQUATION_CAPTION_REQUIRED:
        "EQUATION nécessite l'attribut 'caption'.",

    TranslationKey.BOX_LABEL_REQUIRED:
        "BOX nécessite l'attribut 'label'.",
    TranslationKey.BOX_CAPTION_REQUIRED:
        "BOX nécessite l'attribut 'caption'.",

    TranslationKey.CHAPTER_LABEL_REQUIRED:
        "CHAPTER nécessite l'attribut 'label'.",
    TranslationKey.CHAPTER_TITLE_REQUIRED:
        "CHAPTER nécessite l'attribut 'title'.",
    TranslationKey.CHAPTER_NUMBER_FORBIDDEN:
        "CHAPTER n'autorise pas l'attribut 'number'.",

    TranslationKey.INVALID_NUMBERING_STRATEGY: (
        "Stratégie de numérotation invalide : '{strategy}'. "
        "Valeurs attendues : 'global' ou 'chapter'."
    ),

    #
    # StoryText marker diagnostics
    #

    TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME:
        "Nom d'attribut invalide.",
    TranslationKey.MARKER_MISSING_EQUALS:
        'Il manque "=" après l\'attribut "{name}".',
    TranslationKey.MARKER_UNQUOTED_VALUE: (
        'L\'attribut "{name}" doit avoir une valeur entre guillemets.'
    ),
    TranslationKey.MARKER_UNTERMINATED_VALUE:
        'Valeur non terminée pour l\'attribut "{name}".',
    TranslationKey.MARKER_INVALID_ESCAPE:
        'Séquence d\'échappement invalide "\\{escape}".',
    TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME:
        "Nom d'attribut manquant.",
    TranslationKey.MARKER_INVALID:
        "Marqueur SANL invalide ou non terminé.",
    TranslationKey.MARKER_EMPTY:
        "Marqueur SANL vide.",
    TranslationKey.UNKNOWN_MARKER:
        "Marqueur SANL inconnu : '{tag}'.",

    #
    # GUI - Window and controls
    #

    TranslationKey.GUI_WINDOW_TITLE:
        "SANL - Publication",
    TranslationKey.GUI_DOCUMENT:
        "Document",
    TranslationKey.GUI_CONFIGURATION:
        "Configuration",
    TranslationKey.GUI_AUTOMATIC:
        "Automatique",
    TranslationKey.GUI_FILE:
        "Fichier",
    TranslationKey.GUI_BROWSE:
        "Parcourir...",

    TranslationKey.GUI_LIST_STYLE:
        "Style des listes",
    TranslationKey.GUI_LIST_STYLE_USER:
        "Utilisateur",
    TranslationKey.GUI_LIST_STYLE_SANL:
        "SANL",

    TranslationKey.GUI_LIST_LEADER:
        "Caractère de remplissage",
    TranslationKey.GUI_LEADER_DOT:
        "Points",
    TranslationKey.GUI_LEADER_SPACE:
        "Espaces",
    TranslationKey.GUI_LEADER_UNDERSCORE:
        "Tirets bas",
    TranslationKey.GUI_LEADER_NONE:
        "Aucun",

    TranslationKey.GUI_CANCEL:
        "Annuler",
    TranslationKey.GUI_PUBLISH:
        "Publier",

    #
    # GUI - File dialogs
    #

    TranslationKey.GUI_CONFIG_DIALOG_TITLE:
        "Sélectionner la configuration SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_SANL:
        "Configuration SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_TOML:
        "Fichiers TOML",
    TranslationKey.GUI_CONFIG_FILETYPE_ALL:
        "Tous les fichiers",

    #
    # GUI - Validation and error messages
    #

    TranslationKey.GUI_SELECT_CONFIG:
        "Veuillez sélectionner un fichier de configuration.",
    TranslationKey.GUI_CONFIG_NOT_FOUND:
        "Le fichier de configuration sélectionné n'existe pas.",
    TranslationKey.GUI_NO_DOCUMENT:
        "Aucun document Scribus n'est actuellement ouvert.",
    TranslationKey.GUI_DOCUMENT_NOT_SAVED:
        "Le document Scribus actuel n'a pas encore été enregistré.",
    TranslationKey.GUI_INVALID_DOCUMENT:
        "Le document actuel n'est pas un fichier Scribus .sla.",

    TranslationKey.GUI_SANL_EXECUTABLE_NOT_FOUND:
        "Exécutable SANL introuvable.",
    TranslationKey.GUI_EXPECTED_INSTALLATION:
        "Installation attendue :",
    TranslationKey.GUI_DEVELOPMENT_INSTALLATION:
        "Installation de développement :",

    TranslationKey.GUI_PUBLICATION_FAILED_EXIT_CODE:
        "Échec de la publication SANL (code de sortie {code}).",
    TranslationKey.GUI_PUBLICATION_OUTPUT_NOT_FOUND: (
        "La publication SANL a abouti, mais le fichier "
        "de sortie n'a pas pu être déterminé."
    ),

    #
    # GUI - Completion messages
    #

    TranslationKey.GUI_PUBLICATION_OPEN_FAILED: (
        "La publication a abouti, mais le document publié "
        "n'a pas pu être ouvert."
    ),
    TranslationKey.GUI_PUBLICATION_SUCCESS:
        "Publication terminée avec succès.",
}
