
"""
Spanish translations.
"""

from .keys import TranslationKey


TRANSLATIONS = {
    #
    # Editorial element names
    #

    TranslationKey.FIGURE: "Figura",
    TranslationKey.TABLE: "Tabla",
    TranslationKey.EQUATION: "Ecuación",
    TranslationKey.BOX: "Recuadro",

    #
    # List titles
    #

    TranslationKey.LIST_OF_FIGURES: "Índice de figuras",
    TranslationKey.LIST_OF_TABLES: "Índice de tablas",
    TranslationKey.LIST_OF_EQUATIONS: "Índice de ecuaciones",

    #
    # CLI and publication messages
    #

    TranslationKey.ERROR_PREFIX: "Error",
    TranslationKey.DIAGNOSTIC_ERROR_PREFIX: "ERROR",
    TranslationKey.DIAGNOSTIC_WARNING_PREFIX: "ADVERTENCIA",
    TranslationKey.DIAGNOSTIC_INFO_PREFIX: "INFORMACIÓN",
    TranslationKey.PUBLICATION_ABORTED: (
        "Publicación cancelada porque el documento SANL contiene errores."
    ),
    TranslationKey.PAGE: "Página",
    TranslationKey.LINE: "Línea",
    TranslationKey.COLUMN: "Columna",
    TranslationKey.CONTEXT: "Contexto",

    #
    # Diagnostic messages
    #

    TranslationKey.UNKNOWN_REFERENCE:
        "Referencia desconocida: '{label}'.",
    TranslationKey.DUPLICATE_LABEL:
        "Etiqueta duplicada: '{label}'.",

    TranslationKey.FIGURE_LABEL_REQUIRED:
        "FIGURE requiere el atributo 'label'.",
    TranslationKey.FIGURE_CAPTION_REQUIRED:
        "FIGURE requiere el atributo 'caption'.",

    TranslationKey.TABLE_LABEL_REQUIRED:
        "TABLE requiere el atributo 'label'.",
    TranslationKey.TABLE_CAPTION_REQUIRED:
        "TABLE requiere el atributo 'caption'.",

    TranslationKey.EQUATION_LABEL_REQUIRED:
        "EQUATION requiere el atributo 'label'.",
    TranslationKey.EQUATION_CAPTION_REQUIRED:
        "EQUATION requiere el atributo 'caption'.",

    TranslationKey.BOX_LABEL_REQUIRED:
        "BOX requiere el atributo 'label'.",
    TranslationKey.BOX_CAPTION_REQUIRED:
        "BOX requiere el atributo 'caption'.",

    TranslationKey.CHAPTER_LABEL_REQUIRED:
        "CHAPTER requiere el atributo 'label'.",
    TranslationKey.CHAPTER_TITLE_REQUIRED:
        "CHAPTER requiere el atributo 'title'.",
    TranslationKey.CHAPTER_NUMBER_FORBIDDEN:
        "CHAPTER no permite el atributo 'number'.",

    TranslationKey.INVALID_NUMBERING_STRATEGY: (
        "Estrategia de numeración no válida: '{strategy}'. "
        "Se esperaba 'global' o 'chapter'."
    ),

    #
    # StoryText marker diagnostics
    #

    TranslationKey.MARKER_INVALID_ATTRIBUTE_NAME:
        "Nombre de atributo no válido.",
    TranslationKey.MARKER_MISSING_EQUALS:
        'Falta "=" después del atributo "{name}".',
    TranslationKey.MARKER_UNQUOTED_VALUE: (
        'El atributo "{name}" debe tener un valor entre comillas.'
    ),
    TranslationKey.MARKER_UNTERMINATED_VALUE:
        'Valor sin cerrar para el atributo "{name}".',
    TranslationKey.MARKER_INVALID_ESCAPE:
        'Secuencia de escape no válida "\\{escape}".',
    TranslationKey.MARKER_MISSING_ATTRIBUTE_NAME:
        "Falta el nombre del atributo.",
    TranslationKey.MARKER_INVALID:
        "Marcador SANL no válido o sin cerrar.",
    TranslationKey.MARKER_EMPTY:
        "Marcador SANL vacío.",
    TranslationKey.UNKNOWN_MARKER:
        "Marcador SANL desconocido: '{tag}'.",

    #
    # GUI - Window and controls
    #

    TranslationKey.GUI_WINDOW_TITLE:
        "SANL - Publicación",
    TranslationKey.GUI_DOCUMENT:
        "Documento",
    TranslationKey.GUI_CONFIGURATION:
        "Configuración",
    TranslationKey.GUI_AUTOMATIC:
        "Automático",
    TranslationKey.GUI_FILE:
        "Archivo",
    TranslationKey.GUI_BROWSE:
        "Examinar...",

    TranslationKey.GUI_LIST_STYLE:
        "Estilo de lista",
    TranslationKey.GUI_LIST_STYLE_USER:
        "Usuario",
    TranslationKey.GUI_LIST_STYLE_SANL:
        "SANL",

    TranslationKey.GUI_LIST_LEADER:
        "Carácter de relleno",
    TranslationKey.GUI_LEADER_DOT:
        "Puntos",
    TranslationKey.GUI_LEADER_SPACE:
        "Espacios",
    TranslationKey.GUI_LEADER_UNDERSCORE:
        "Guiones bajos",
    TranslationKey.GUI_LEADER_NONE:
        "Ninguno",

    TranslationKey.GUI_CANCEL:
        "Cancelar",
    TranslationKey.GUI_PUBLISH:
        "Publicar",

    #
    # GUI - File dialogs
    #

    TranslationKey.GUI_CONFIG_DIALOG_TITLE:
        "Seleccionar configuración SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_SANL:
        "Configuración SANL",
    TranslationKey.GUI_CONFIG_FILETYPE_TOML:
        "Archivos TOML",
    TranslationKey.GUI_CONFIG_FILETYPE_ALL:
        "Todos los archivos",

    #
    # GUI - Validation and error messages
    #

    TranslationKey.GUI_SELECT_CONFIG:
        "Seleccione un archivo de configuración.",
    TranslationKey.GUI_CONFIG_NOT_FOUND:
        "El archivo de configuración seleccionado no existe.",
    TranslationKey.GUI_NO_DOCUMENT:
        "No hay ningún documento de Scribus abierto.",
    TranslationKey.GUI_DOCUMENT_NOT_SAVED:
        "El documento actual de Scribus aún no se ha guardado.",
    TranslationKey.GUI_INVALID_DOCUMENT:
        "El documento actual no es un archivo Scribus .sla.",

    TranslationKey.GUI_SANL_EXECUTABLE_NOT_FOUND:
        "No se ha encontrado el ejecutable de SANL.",
    TranslationKey.GUI_EXPECTED_INSTALLATION:
        "Ruta de instalación esperada:",
    TranslationKey.GUI_DEVELOPMENT_INSTALLATION:
        "Instalación de desarrollo:",

    TranslationKey.GUI_PUBLICATION_FAILED_EXIT_CODE:
        "La publicación SANL ha fallado (código de salida {code}).",
    TranslationKey.GUI_PUBLICATION_OUTPUT_NOT_FOUND: (
        "La publicación SANL ha finalizado, pero no se ha podido "
        "determinar el archivo de salida."
    ),

    #
    # GUI - Completion messages
    #

    TranslationKey.GUI_PUBLICATION_OPEN_FAILED: (
        "La publicación se ha realizado correctamente, pero no se ha "
        "podido abrir el documento publicado."
    ),
    TranslationKey.GUI_PUBLICATION_SUCCESS:
        "Publicación completada correctamente.",
}
