import os
import re
import subprocess
import sys
import threading
import queue
from pathlib import Path

try:
    import winreg
except ImportError:  # pragma: no cover - non-Windows development environments
    winreg = None

import scribus
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


# Windows installation discovery: Inno Setup writes the actual installation
# directory to HKLM\Software\SANL\InstallLocation. SANL_ROOT is retained
# only as an explicit developer override; there is no interactive file picker
# and no implicit search of old project directories.
_sanl_root_override = os.environ.get("SANL_ROOT", "").strip()
SANL_ROOT_OVERRIDE = Path(_sanl_root_override).expanduser() if _sanl_root_override else None
SANL_REGISTRY_KEY = r"Software\SANL"
SANL_REGISTRY_VALUE = "InstallLocation"

SUPPORTED_LANGUAGES = ("fr", "en", "de", "es", "it")


def _get_global_config_path():
    """Return the single per-user SANL configuration path."""
    app_data = os.environ.get("APPDATA")
    if app_data:
        base_path = Path(app_data)
    else:
        base_path = Path.home() / "AppData" / "Roaming"
    return base_path / "SANL" / "sanl.toml"



TRANSLATIONS = {
    "en": {
        "tab_document": "Document and configuration",
        "tab_formatting": "List formatting",
        "publication_header": "Publication",
        "publication_options": 'Publication options',
        "manual_configuration": 'Manual configuration',
        "specific_configuration": 'Load a specific configuration file',
        "publication_language": 'Publication language',
        "language_fr": "French",
        "language_en": "English",
        "language_de": "German",
        "language_es": "Spanish",
        "language_it": "Italian",
        "numbering_strategy": 'Numbering strategy',
        "strategy_global": 'Global',
        "strategy_chapter": 'By chapter',
        "config_write_failed": 'Unable to save the document configuration file:',
        "invalid_numbering_strategy": 'Unsupported numbering strategy in configuration file: {strategy}.',
        "config_save_help": 'Manual settings are saved in the global SANL configuration file in the user profile. A specific configuration file is used read-only and never changes the global configuration.',
        "help_header": "Help",
        "window_title": "SANL - Publication",
        "document": "Source document",
        "configuration_example_title": "Example sanl.toml file",
        "configuration_help_title": "Configuration source",
        "configuration_help": "Manual configuration:\nUses the global sanl.toml file stored in your Windows user profile. This file is created automatically if it does not exist.\n\nLoad a specific configuration file:\nUses the TOML file you select for this publication only. The selected file is read-only and is never modified. The global configuration remains unchanged.\n\n[[TOML_EXAMPLE]]",
        "configuration": "Configuration source",
        "automatic": "Detect automatically",
        "file": "Select a configuration file",
        "browse": "Browse...",
        "list_style": "List formatting",
        "list_style_user": "Use Scribus document styles",
        "list_style_sanl": "Use automatic formatting",
        "list_leader": "List leader",

        "list_style_help_title": "List formatting",
        "list_style_help": "Use Scribus document styles:\nUses the paragraph styles already defined in your document. You keep control over the presentation.\n\nUse automatic formatting:\nAutomatically creates and configures the styles needed to present the lists. You do not need to define these styles yourself.",
        "list_leader_help_title": "List leader",
        "list_leader_help": "Choose the character used to connect each item title to its page number in lists of figures, tables, illustrations, and other generated lists.\n\nExample — List of Figures:\nArchitecture diagram..........................5\nGeneral organization..........................7",
        "leader_dot": "Dots",
        "leader_space": "Spaces",
        "leader_underscore": "Underscores",
        "leader_none": "None",
        "leader_document": "Use document formatting",
        "config_path_used": "Configuration file used:",
        "cancel": "Cancel",
        "close": "Close",
        "publish": "Publish",
        "config_dialog_title": "Select SANL configuration",
        "config_filetype_sanl": "SANL configuration",
        "config_filetype_toml": "TOML files",
        "config_filetype_all": "All files",
        "select_config": "Please select a configuration file.",
        "config_not_found": "The selected configuration file does not exist.",
        "no_document": "No Scribus document is currently open.",
        "document_not_saved": "The current Scribus document has not been saved yet.",
        "invalid_document": "The current document is not a Scribus .sla file.",
        "executable_not_found": "SANL executable not found (sanl.exe).",
        "install_sanl_help": "Install SANL or check the installation.",
        "expected_installation": "Expected installation:",
        "development_installation": "Development installation:",
        "publication_failed": "SANL publication failed with exit code {code}.",
        "output_not_found": "SANL publication completed, but the output file could not be determined.",
        "open_failed": "Publication completed, but the published document could not be opened.",
        "copy_path": "Copy path",
        "path_copied": "Path copied to clipboard.",
        "publication_in_progress": 'Publication in progress... Please wait.',
        "publication_success": "Publication completed successfully.",
        "invalid_config_language": "Unsupported language in configuration file: '{language}'.",
        "invalid_config_file": "Unable to read the language setting in configuration file:",
    },
    "fr": {
        "tab_document": "Document et configuration",
        "tab_formatting": "Mise en forme",
        "publication_header": "Publication",
        "publication_options": 'Options de publication',
        "manual_configuration": 'Configuration manuelle',
        "specific_configuration": 'Charger un fichier de configuration spécifique',
        "publication_language": 'Langue de publication',
        "language_fr": "Français",
        "language_en": "Anglais",
        "language_de": "Allemand",
        "language_es": "Espagnol",
        "language_it": "Italien",
        "numbering_strategy": 'Stratégie de numérotation',
        "strategy_global": 'Globale',
        "strategy_chapter": 'Par chapitre',
        "config_write_failed": 'Impossible d’enregistrer le fichier de configuration du document :',
        "invalid_numbering_strategy": 'Stratégie de numérotation non prise en charge dans le fichier de configuration : {strategy}.',
        "config_save_help": 'Les paramètres manuels sont enregistrés dans le fichier global SANL du profil utilisateur. Un fichier de configuration spécifique est utilisé en lecture seule et ne modifie jamais la configuration globale.',
        "help_header": "Aide",
        "window_title": "SANL - Publication",
        "document": "Document source",
        "configuration_example_title": "Exemple de fichier sanl.toml",
        "configuration_help_title": "Configuration du traitement",
        "configuration_help": "Configuration manuelle :\nUtilise le fichier global sanl.toml enregistré dans le profil utilisateur Windows. Ce fichier est créé automatiquement s’il n’existe pas.\n\nCharger un fichier de configuration spécifique :\nUtilise le fichier TOML sélectionné pour cette publication uniquement. Le fichier sélectionné est en lecture seule et n’est jamais modifié. La configuration globale reste inchangée.\n\n[[TOML_EXAMPLE]]",
        "configuration": "Configuration du traitement",
        "automatic": "Détection automatique",
        "file": "Choisir un fichier de configuration",
        "browse": "Parcourir...",
        "list_style": "Mise en forme de la liste",
        "list_style_user": "Utiliser les styles du document Scribus",
        "list_style_sanl": "Utiliser la mise en forme automatique",
        "list_leader": "Caractère de remplissage",

        "list_style_help_title": "Mise en forme de la liste",
        "list_style_help": "Utiliser les styles du document Scribus :\nUtilise les styles de paragraphe déjà définis dans votre document. Vous conservez le contrôle de la présentation.\n\nUtiliser la mise en forme automatique :\nCrée et configure automatiquement les styles nécessaires à la présentation des listes. Vous n’avez pas besoin de définir vous-même ces styles.",
        "list_leader_help_title": "Caractère de remplissage",
        "list_leader_help": "Choisissez le caractère utilisé pour relier le titre de chaque élément à son numéro de page dans les listes de figures, de tableaux, d’illustrations et autres listes générées.\n\nExemple — Liste des figures :\nSchéma d’architecture..........................5\nOrganisation générale..........................7",
        "leader_dot": "Points",
        "leader_space": "Espaces",
        "leader_underscore": "Tirets bas",
        "leader_none": "Aucun",
        "leader_document": "Celui du document",
        "config_path_used": "Fichier de configuration utilisé :",
        "cancel": "Annuler",
        "close": "Fermer",
        "publish": "Publier",
        "config_dialog_title": "Sélectionner la configuration SANL",
        "config_filetype_sanl": "Configuration SANL",
        "config_filetype_toml": "Fichiers TOML",
        "config_filetype_all": "Tous les fichiers",
        "select_config": "Veuillez sélectionner un fichier de configuration.",
        "config_not_found": "Le fichier de configuration sélectionné n'existe pas.",
        "no_document": "Aucun document Scribus n'est actuellement ouvert.",
        "document_not_saved": "Le document Scribus actuel n'a pas encore été enregistré.",
        "invalid_document": "Le document actuel n'est pas un fichier Scribus .sla.",
        "executable_not_found": "Exécutable SANL introuvable (sanl.exe).",
        "install_sanl_help": "Installez SANL ou vérifiez l’installation.",
        "expected_installation": "Installation attendue :",
        "development_installation": "Installation de développement :",
        "publication_failed": "Échec de la publication SANL (code de sortie {code}).",
        "output_not_found": "La publication SANL est terminée, mais le fichier de sortie n'a pas pu être déterminé.",
        "open_failed": "La publication a réussi, mais le document publié n'a pas pu être ouvert.",
        "copy_path": "Copier le chemin",
        "path_copied": "Chemin copié dans le presse-papiers.",
        "publication_in_progress": 'Publication en cours... Veuillez patienter.',
        "publication_success": "Publication terminée avec succès.",
        "invalid_config_language": "Langue non prise en charge dans le fichier de configuration : '{language}'.",
        "invalid_config_file": "Impossible de lire le paramètre de langue dans le fichier de configuration :",
    },
    "de": {
        "tab_document": "Dokument und Konfiguration",
        "tab_formatting": "Formatierung",
        "publication_header": "Veröffentlichung",
        "publication_options": 'Veröffentlichungsoptionen',
        "manual_configuration": 'Manuelle Konfiguration',
        "specific_configuration": 'Eine bestimmte Konfigurationsdatei laden',
        "publication_language": 'Veröffentlichungssprache',
        "language_fr": "Französisch",
        "language_en": "Englisch",
        "language_de": "Deutsch",
        "language_es": "Spanisch",
        "language_it": "Italienisch",
        "numbering_strategy": 'Nummerierungsstrategie',
        "strategy_global": 'Global',
        "strategy_chapter": 'Nach Kapitel',
        "config_write_failed": 'Die Konfigurationsdatei des Dokuments konnte nicht gespeichert werden:',
        "invalid_numbering_strategy": 'Nicht unterstützte Nummerierungsstrategie in der Konfigurationsdatei: {strategy}.',
        "config_save_help": 'Manuelle Einstellungen werden in der globalen SANL-Konfigurationsdatei im Benutzerprofil gespeichert. Eine bestimmte Konfigurationsdatei wird schreibgeschützt verwendet und ändert die globale Konfiguration nicht.',
        "help_header": "Hilfe",
        "window_title": "SANL - Veröffentlichung",
        "document": "Quelldokument",
        "configuration_example_title": "Beispiel für eine sanl.toml-Datei",
        "configuration_help_title": "Verarbeitungskonfiguration",
        "configuration_help": "Manuelle Konfiguration:\nVerwendet die globale sanl.toml-Datei im Windows-Benutzerprofil. Diese Datei wird automatisch erstellt, falls sie noch nicht existiert.\n\nEine bestimmte Konfigurationsdatei laden:\nVerwendet die ausgewählte TOML-Datei nur für diese Veröffentlichung. Die ausgewählte Datei ist schreibgeschützt und wird niemals geändert. Die globale Konfiguration bleibt unverändert.\n\n[[TOML_EXAMPLE]]",
        "configuration": "Verarbeitungskonfiguration",
        "automatic": "Automatisch erkennen",
        "file": "Konfigurationsdatei auswählen",
        "browse": "Durchsuchen...",
        "list_style": "Listenformatierung",
        "list_style_user": "Formatvorlagen des Scribus-Dokuments verwenden",
        "list_style_sanl": "Automatische Formatierung verwenden",
        "list_leader": "Füllzeichen",

        "list_style_help_title": "Listenformatierung",
        "list_style_help": "Formatvorlagen des Scribus-Dokuments verwenden:\nVerwendet die Absatzformate, die bereits in Ihrem Dokument definiert sind. Sie behalten die Kontrolle über die Darstellung.\n\nAutomatische Formatierung verwenden:\nErstellt und konfiguriert automatisch die Formatvorlagen, die für die Darstellung der Listen benötigt werden. Sie müssen diese Formatvorlagen nicht selbst definieren.",
        "list_leader_help_title": "Füllzeichen",
        "list_leader_help": "Legt das Zeichen fest, das den Titel eines Eintrags mit seiner Seitenzahl in Abbildungs-, Tabellen-, Illustrations- und anderen automatisch erstellten Verzeichnissen verbindet.\n\nBeispiel — Abbildungsverzeichnis:\nArchitekturschema..........................5\nAllgemeiner Aufbau..........................7",
        "leader_dot": "Punkte",
        "leader_space": "Leerzeichen",
        "leader_underscore": "Unterstriche",
        "leader_none": "Keines",
        "leader_document": "Wie im Dokument",
        "config_path_used": "Verwendete Konfigurationsdatei:",
        "cancel": "Abbrechen",
        "close": "Schließen",
        "publish": "Veröffentlichen",
        "config_dialog_title": "SANL-Konfiguration auswählen",
        "config_filetype_sanl": "SANL-Konfiguration",
        "config_filetype_toml": "TOML-Dateien",
        "config_filetype_all": "Alle Dateien",
        "select_config": "Bitte wählen Sie eine Konfigurationsdatei aus.",
        "config_not_found": "Die ausgewählte Konfigurationsdatei ist nicht vorhanden.",
        "no_document": "Derzeit ist kein Scribus-Dokument geöffnet.",
        "document_not_saved": "Das aktuelle Scribus-Dokument wurde noch nicht gespeichert.",
        "invalid_document": "Das aktuelle Dokument ist keine Scribus-.sla-Datei.",
        "executable_not_found": "SANL-Programmdatei nicht gefunden (sanl.exe).",
        "install_sanl_help": "Installieren Sie SANL oder überprüfen Sie die Installation.",
        "expected_installation": "Erwarteter Installationspfad:",
        "development_installation": "Entwicklungsinstallation:",
        "publication_failed": "SANL-Veröffentlichung fehlgeschlagen (Exit-Code {code}).",
        "output_not_found": "SANL-Veröffentlichung abgeschlossen, aber die Ausgabedatei konnte nicht ermittelt werden.",
        "open_failed": "Die Veröffentlichung war erfolgreich, aber das veröffentlichte Dokument konnte nicht geöffnet werden.",
        "copy_path": "Pfad kopieren",
        "path_copied": "Pfad in die Zwischenablage kopiert.",
        "publication_in_progress": 'Veröffentlichung läuft... Bitte warten.',
        "publication_success": "Veröffentlichung erfolgreich abgeschlossen.",
        "invalid_config_language": "Nicht unterstützte Sprache in der Konfigurationsdatei: '{language}'.",
        "invalid_config_file": "Die Spracheinstellung in der Konfigurationsdatei kann nicht gelesen werden:",
    },
    "es": {
        "tab_document": "Documento y configuración",
        "tab_formatting": "Formato",
        "publication_header": "Publicación",
        "publication_options": 'Opciones de publicación',
        "manual_configuration": 'Configuración manual',
        "specific_configuration": 'Cargar un archivo de configuración específico',
        "publication_language": 'Idioma de publicación',
        "language_fr": "Francés",
        "language_en": "Inglés",
        "language_de": "Alemán",
        "language_es": "Español",
        "language_it": "Italiano",
        "numbering_strategy": 'Estrategia de numeración',
        "strategy_global": 'Global',
        "strategy_chapter": 'Por capítulo',
        "config_write_failed": 'No se pudo guardar el archivo de configuración del documento:',
        "invalid_numbering_strategy": 'Estrategia de numeración no compatible en el archivo de configuración: {strategy}.',
        "config_save_help": 'La configuración manual se guarda en el archivo global de SANL del perfil de usuario. Un archivo específico se utiliza en modo de solo lectura y nunca modifica la configuración global.',
        "help_header": "Ayuda",
        "window_title": "SANL - Publicación",
        "document": "Documento de origen",
        "configuration_example_title": "Ejemplo de archivo sanl.toml",
        "configuration_help_title": "Configuración del proceso",
        "configuration_help": "Configuración manual:\nUtiliza el archivo global sanl.toml guardado en el perfil de usuario de Windows. Este archivo se crea automáticamente si no existe.\n\nCargar un archivo de configuración específico:\nUtiliza el archivo TOML seleccionado únicamente para esta publicación. El archivo seleccionado es de solo lectura y nunca se modifica. La configuración global permanece intacta.\n\n[[TOML_EXAMPLE]]",
        "configuration": "Configuración del proceso",
        "automatic": "Detectar automáticamente",
        "file": "Seleccionar un archivo de configuración",
        "browse": "Examinar...",
        "list_style": "Formato de las listas",
        "list_style_user": "Usar los estilos del documento de Scribus",
        "list_style_sanl": "Usar el formato automático",
        "list_leader": "Carácter de relleno",

        "list_style_help_title": "Formato de las listas",
        "list_style_help": "Usar los estilos del documento de Scribus:\nUtiliza los estilos de párrafo ya definidos en el documento. Usted conserva el control de la presentación.\n\nUsar el formato automático:\nCrea y configura automáticamente los estilos necesarios para presentar las listas. No necesita definir estos estilos manualmente.",
        "list_leader_help_title": "Carácter de relleno",
        "list_leader_help": "Determina el carácter utilizado para unir el título de cada elemento con su número de página en las listas de figuras, tablas, ilustraciones y otras listas generadas.\n\nEjemplo — Lista de figuras:\nEsquema de arquitectura..........................5\nOrganización general..........................7",
        "leader_dot": "Puntos",
        "leader_space": "Espacios",
        "leader_underscore": "Guiones bajos",
        "leader_none": "Ninguno",
        "leader_document": "El del documento",
        "config_path_used": "Archivo de configuración utilizado:",
        "cancel": "Cancelar",
        "close": "Cerrar",
        "publish": "Publicar",
        "config_dialog_title": "Seleccionar configuración SANL",
        "config_filetype_sanl": "Configuración SANL",
        "config_filetype_toml": "Archivos TOML",
        "config_filetype_all": "Todos los archivos",
        "select_config": "Seleccione un archivo de configuración.",
        "config_not_found": "El archivo de configuración seleccionado no existe.",
        "no_document": "No hay ningún documento de Scribus abierto.",
        "document_not_saved": "El documento actual de Scribus aún no se ha guardado.",
        "invalid_document": "El documento actual no es un archivo Scribus .sla.",
        "executable_not_found": "No se ha encontrado el ejecutable de SANL (sanl.exe).",
        "install_sanl_help": "Instale SANL o compruebe la instalación.",
        "expected_installation": "Ruta de instalación esperada:",
        "development_installation": "Instalación de desarrollo:",
        "publication_failed": "La publicación SANL ha fallado (código de salida {code}).",
        "output_not_found": "La publicación SANL ha finalizado, pero no se ha podido determinar el archivo de salida.",
        "open_failed": "La publicación se ha realizado correctamente, pero no se ha podido abrir el documento publicado.",
        "copy_path": "Copiar ruta",
        "path_copied": "Ruta copiada al portapapeles.",
        "publication_in_progress": 'Publicación en curso... Espere, por favor.',
        "publication_success": "Publicación completada correctamente.",
        "invalid_config_language": "Idioma no compatible en el archivo de configuración: '{language}'.",
        "invalid_config_file": "No se puede leer el idioma del archivo de configuración:",
    },
    "it": {
        "tab_document": "Documento e configurazione",
        "tab_formatting": "Formattazione",
        "publication_header": "Pubblicazione",
        "publication_options": 'Opzioni di pubblicazione',
        "manual_configuration": 'Configurazione manuale',
        "specific_configuration": 'Carica un file di configurazione specifico',
        "publication_language": 'Lingua di pubblicazione',
        "language_fr": "Francese",
        "language_en": "Inglese",
        "language_de": "Tedesco",
        "language_es": "Spagnolo",
        "language_it": "Italiano",
        "numbering_strategy": 'Strategia di numerazione',
        "strategy_global": 'Globale',
        "strategy_chapter": 'Per capitolo',
        "config_write_failed": 'Impossibile salvare il file di configurazione del documento:',
        "invalid_numbering_strategy": 'Strategia di numerazione non supportata nel file di configurazione: {strategy}.',
        "config_save_help": 'Le impostazioni manuali vengono salvate nel file globale SANL del profilo utente. Un file specifico viene utilizzato in sola lettura e non modifica mai la configurazione globale.',
        "help_header": "Aiuto",
        "window_title": "SANL - Pubblicazione",
        "document": "Documento sorgente",
        "configuration_example_title": "Esempio di file sanl.toml",
        "configuration_help_title": "Configurazione del processo",
        "configuration_help": "Configurazione manuale:\nUtilizza il file globale sanl.toml salvato nel profilo utente di Windows. Il file viene creato automaticamente se non esiste.\n\nCarica un file di configurazione specifico:\nUtilizza il file TOML selezionato solo per questa pubblicazione. Il file selezionato è in sola lettura e non viene mai modificato. La configurazione globale rimane invariata.\n\n[[TOML_EXAMPLE]]",
        "configuration": "Configurazione del processo",
        "automatic": "Rileva automaticamente",
        "file": "Seleziona un file di configurazione",
        "browse": "Sfoglia...",
        "list_style": "Formattazione degli elenchi",
        "list_style_user": "Usa gli stili del documento Scribus",
        "list_style_sanl": "Usa la formattazione automatica",
        "list_leader": "Carattere di riempimento",

        "list_style_help_title": "Formattazione degli elenchi",
        "list_style_help": "Usa gli stili del documento Scribus:\nUtilizza gli stili di paragrafo già definiti nel documento. Mantieni il controllo della presentazione.\n\nUsa la formattazione automatica:\nCrea e configura automaticamente gli stili necessari per presentare gli elenchi. Non è necessario definirli manualmente.",
        "list_leader_help_title": "Carattere di riempimento",
        "list_leader_help": "Determina il carattere utilizzato per collegare il titolo di ogni elemento al numero di pagina negli elenchi di figure, tabelle, illustrazioni e altri elenchi generati.\n\nEsempio — Elenco delle figure:\nSchema dell’architettura..........................5\nOrganizzazione generale..........................7",
        "leader_dot": "Punti",
        "leader_space": "Spazi",
        "leader_underscore": "Trattini bassi",
        "leader_none": "Nessuno",
        "leader_document": "Quello del documento",
        "config_path_used": "File di configurazione utilizzato:",
        "cancel": "Annulla",
        "close": "Chiudi",
        "publish": "Pubblica",
        "config_dialog_title": "Seleziona la configurazione SANL",
        "config_filetype_sanl": "Configurazione SANL",
        "config_filetype_toml": "File TOML",
        "config_filetype_all": "Tutti i file",
        "select_config": "Selezionare un file di configurazione.",
        "config_not_found": "Il file di configurazione selezionato non esiste.",
        "no_document": "Nessun documento Scribus è attualmente aperto.",
        "document_not_saved": "Il documento Scribus corrente non è stato ancora salvato.",
        "invalid_document": "Il documento corrente non è un file Scribus .sla.",
        "executable_not_found": "Eseguibile SANL non trovato (sanl.exe).",
        "install_sanl_help": "Installare SANL o verificare l’installazione.",
        "expected_installation": "Percorso di installazione previsto:",
        "development_installation": "Installazione di sviluppo:",
        "publication_failed": "Pubblicazione SANL non riuscita (codice di uscita {code}).",
        "output_not_found": "Pubblicazione SANL completata, ma non è stato possibile individuare il file di output.",
        "open_failed": "La pubblicazione è riuscita, ma non è stato possibile aprire il documento pubblicato.",
        "copy_path": "Copia percorso",
        "path_copied": "Percorso copiato negli appunti.",
        "publication_in_progress": 'Pubblicazione in corso... Attendere prego.',
        "publication_success": "Pubblicazione completata con successo.",
        "invalid_config_language": "Lingua non supportata nel file di configurazione: '{language}'.",
        "invalid_config_file": "Impossibile leggere l'impostazione della lingua nel file di configurazione:",
    },
}


def _language_display_name(language, interface_language):
    """Return a publication language name localized to the interface language."""
    normalized = _normalize_language(language)
    if normalized is None:
        raise ValueError("Unsupported publication language: {}".format(language))
    messages = TRANSLATIONS.get(interface_language, TRANSLATIONS["en"])
    return messages["language_{}".format(normalized)]


def _normalize_language(language):
    """Normalize a Scribus locale or SANL language code."""
    if not language:
        return None

    normalized = str(language).strip().lower().replace("-", "_")
    normalized = normalized.split("_", 1)[0]

    if normalized in SUPPORTED_LANGUAGES:
        return normalized

    return None


def _read_config_language(config_path):
    """Read the language setting from the [sanl] TOML section."""
    try:
        content = Path(config_path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise RuntimeError(
            TRANSLATIONS["en"]["invalid_config_file"] +
            "\n\n" + str(config_path) + "\n\n" + str(exc)
        )

    in_sanl_section = False
    language_value = None

    for raw_line in content.splitlines():
        line = raw_line.split("#", 1)[0].strip()

        if not line:
            continue

        section_match = re.match(r"^\[([^]]+)\]$", line)
        if section_match:
            in_sanl_section = section_match.group(1).strip() == "sanl"
            continue

        if in_sanl_section:
            match = re.match(r"^language\s*=\s*(.*?)\s*$", line)
            if match:
                value = match.group(1).strip()
                if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
                    language_value = value[1:-1]
                else:
                    raise RuntimeError(
                        TRANSLATIONS["en"]["invalid_config_file"] +
                        "\n\n" + str(config_path)
                    )
                break

    if language_value is None:
        return None

    normalized = _normalize_language(language_value)
    if normalized is None:
        raise ValueError(language_value)

    return normalized



def _read_config_settings(config_path, fallback_language):
    """Read all publication settings from the [sanl] section."""
    language = fallback_language
    strategy = "chapter"
    list_style = "user"
    list_leader = "dot"
    path = Path(config_path)
    if not path.is_file():
        return language, strategy, list_style, list_leader

    content = path.read_text(encoding="utf-8-sig")
    in_sanl_section = False
    for raw_line in content.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        section_match = re.match(r"^\[([^]]+)\]$", line)
        if section_match:
            in_sanl_section = section_match.group(1).strip() == "sanl"
            continue
        if not in_sanl_section:
            continue
        match = re.match(
            r"^(language|numbering_strategy|list_style|list_leader)\s*=\s*(.*?)\s*$",
            line,
        )
        if not match:
            continue
        key, raw_value = match.groups()
        if len(raw_value) < 2 or raw_value[0] not in ('"', "'") or raw_value[-1] != raw_value[0]:
            raise ValueError("Invalid value for {}".format(key))
        value = raw_value[1:-1].strip()
        if key == "language":
            normalized = _normalize_language(value)
            if normalized is None:
                raise ValueError("Unsupported language: {}".format(value))
            language = normalized
        elif key == "numbering_strategy":
            if value not in ("global", "chapter"):
                raise ValueError("Unsupported numbering strategy: {}".format(value))
            strategy = value
        elif key == "list_style":
            if value not in ("user", "sanl"):
                raise ValueError("Unsupported list style: {}".format(value))
            list_style = value
        elif key == "list_leader":
            if value not in ("dot", "space", "underscore", "none"):
                raise ValueError("Unsupported list leader: {}".format(value))
            list_leader = value
    return language, strategy, list_style, list_leader


def _write_document_config(
    config_path, language, numbering_strategy, list_style, list_leader
):
    """Persist all SANL publication settings while preserving other TOML content."""
    path = Path(config_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        content = path.read_text(encoding="utf-8-sig")
        newline = "\r\n" if "\r\n" in content else "\n"
        lines = content.splitlines()
    else:
        newline = "\n"
        lines = []

    values = {
        "language": 'language = "{}"'.format(language),
        "numbering_strategy": 'numbering_strategy = "{}"'.format(numbering_strategy),
        "list_style": 'list_style = "{}"'.format(list_style),
        "list_leader": 'list_leader = "{}"'.format(list_leader),
    }

    section_start = None
    for index, raw_line in enumerate(lines):
        match = re.match(r"^\s*\[([^]]+)\]\s*(?:#.*)?$", raw_line)
        if match and match.group(1).strip() == "sanl":
            section_start = index
            break

    if section_start is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append("[sanl]")
        lines.extend(values.values())
    else:
        section_end = len(lines)
        for index in range(section_start + 1, len(lines)):
            if re.match(r"^\s*\[[^]]+\]\s*(?:#.*)?$", lines[index]):
                section_end = index
                break

        found = set()
        updated = []
        for index, line in enumerate(lines):
            if section_start < index < section_end:
                key_match = re.match(
                    r"^(\s*)(language|numbering_strategy|list_style|list_leader)(\s*=).*$",
                    line,
                )
                if key_match:
                    key = key_match.group(2)
                    if key not in found:
                        updated.append(key_match.group(1) + values[key])
                        found.add(key)
                    continue
            updated.append(line)
        lines = updated

        section_end = len(lines)
        for index in range(section_start + 1, len(lines)):
            if re.match(r"^\s*\[[^]]+\]\s*(?:#.*)?$", lines[index]):
                section_end = index
                break
        missing = [values[key] for key in values if key not in found]
        lines[section_end:section_end] = missing

    temporary_path = path.with_name(path.name + ".tmp")
    temporary_path.write_text(newline.join(lines).rstrip() + newline, encoding="utf-8")
    temporary_path.replace(path)


def _configuration_candidates(document_path=None, explicit_config_path=None):
    """Return the single global configuration, unless an explicit file is selected."""
    if explicit_config_path is not None:
        return [Path(explicit_config_path)]
    return [_get_global_config_path()]


def _resolve_gui_language(document_path, scribus_language, explicit_config_path=None):
    """Resolve GUI language: Scribus, configuration, then English."""
    scribus_locale = _normalize_language(scribus_language)
    if scribus_locale is not None:
        return scribus_locale

    for candidate in _configuration_candidates(document_path, explicit_config_path):
        if not candidate.is_file():
            continue

        try:
            configured_language = _read_config_language(candidate)
        except ValueError as exc:
            invalid_language = str(exc)
            message = TRANSLATIONS["en"]["invalid_config_language"].format(
                language=invalid_language
            )
            raise RuntimeError(message)

        if configured_language is not None:
            return configured_language

        if explicit_config_path is not None:
            break

    return "en"


def _get_gui_language(document_path, explicit_config_path=None):
    """Get Scribus language and apply SANL fallback rules."""
    try:
        scribus_language = scribus.getGuiLanguage()
    except Exception:
        scribus_language = None

    return _resolve_gui_language(
        document_path,
        scribus_language,
        explicit_config_path,
    )


def _get_registered_sanl_root():
    """Read the installation directory registered by the Windows installer.

    Check both registry views so 32-bit and 64-bit Scribus installations can
    locate the same 64-bit SANL installation.
    """
    if winreg is None:
        return None

    access_flags = [0]
    for flag_name in ("KEY_WOW64_64KEY", "KEY_WOW64_32KEY"):
        flag = getattr(winreg, flag_name, 0)
        if flag and flag not in access_flags:
            access_flags.append(flag)

    for access in access_flags:
        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE, SANL_REGISTRY_KEY, 0,
                winreg.KEY_READ | access,
            ) as key:
                install_path, _ = winreg.QueryValueEx(key, SANL_REGISTRY_VALUE)
            root = Path(install_path).expanduser()
            if root.is_dir():
                return root.resolve()
        except OSError:
            continue
    return None


def _find_sanl_executable(language="en"):
    """Locate the installed SANL executable through the installer registry key.

    SANL_ROOT is an explicit developer override only. The normal user path is
    discovered from HKLM\\Software\\SANL\\InstallLocation.
    """
    candidates = []
    if SANL_ROOT_OVERRIDE is not None:
        # Explicit development override: accept either the install layout or
        # the PyInstaller build layout, without searching arbitrary locations.
        candidates.extend((
            SANL_ROOT_OVERRIDE / "sanl.exe",
            SANL_ROOT_OVERRIDE / "dist" / "sanl.exe",
        ))

    registered_root = _get_registered_sanl_root()
    if registered_root is not None:
        candidates.append(registered_root / "sanl.exe")

    for executable in candidates:
        if executable.is_file():
            return executable.resolve()

    messages = TRANSLATIONS.get(language, TRANSLATIONS["en"])
    raise RuntimeError(
        messages["executable_not_found"] + "\n"
        + messages["install_sanl_help"]
    )


def _get_sanl_working_directory(executable, document_path):
    """Use the source document directory as cwd, never Program Files."""
    executable = Path(executable).resolve()
    if executable.name.casefold() != "sanl.exe":
        raise RuntimeError("Invalid SANL executable path; expected sanl.exe.")
    return Path(document_path).resolve().parent


def _run_sanl_publish(
    document_path,
    config_path=None,
    list_style="user",
    list_leader="dot",
    language="en",
):
    """Run the SANL publish command in an isolated environment."""
    sanl_executable = _find_sanl_executable(language)
    sanl_working_directory = _get_sanl_working_directory(sanl_executable, document_path)

    command = [
        str(sanl_executable),
        "publish",
        str(document_path),
        "--list-style",
        list_style,
    ]

    if list_style == "sanl":
        command.extend(["--list-leader", list_leader])

    if config_path is not None:
        command.extend(["--config", str(config_path)])

    env = os.environ.copy()
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)

    result = subprocess.run(
        command,
        cwd=str(sanl_working_directory),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        # PyInstaller's Windows console executable otherwise opens a visible
        # console window over Scribus. Keep stdout/stderr captured silently.
        creationflags=(
            subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        ),
    )

    if result.returncode != 0:
        message = result.stderr.strip()
        if not message:
            messages = TRANSLATIONS.get(language, TRANSLATIONS["en"])
            message = messages["publication_failed"].format(
                code=result.returncode
            )
        raise RuntimeError(message)

    match = re.search(r"^Published:\s*(.+)$", result.stdout, re.MULTILINE)
    if match is None:
        raise RuntimeError(
            TRANSLATIONS.get(language, TRANSLATIONS["en"])["output_not_found"] +
            "\n\n" + result.stdout.strip()
        )

    return Path(match.group(1).strip())


class SanlPublishDialog:
    """SANL publication dialog."""

    def __init__(self, parent, document_path):
        self.parent = parent
        self.document_path = document_path
        self.output_path = None
        self.cancelled = False
        self.language = _get_gui_language(document_path)
        self.translations = TRANSLATIONS[self.language]
        self._localized_widgets = []
        self.document_config_path = _get_global_config_path()
        try:
            if not self.document_config_path.exists():
                _write_document_config(
                    self.document_config_path, self.language, "chapter", "user", "dot"
                )
            (
                self.publication_language,
                self.numbering_strategy,
                self.list_style,
                self.list_leader,
            ) = _read_config_settings(self.document_config_path, self.language)
        except Exception as exc:
            raise RuntimeError(
                "Unable to initialize the SANL configuration: {}".format(exc)
            ) from exc

        self.root = tk.Toplevel(parent)
        self.root.title(self._tr("window_title"))
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._cancel)

        self.active_config_path = self.document_config_path
        self._build_ui()
        self._set_combo_display_values()
        self._update_config_path_display()
        self._update_config_state()
        self._update_list_leader_state()

    def _tr(self, key):
        return self.translations[key]

    def _add_localized_widget(self, widget, key):
        self._localized_widgets.append((widget, key))
        return widget

    def _apply_language(self, language):
        previous_strategy = None
        if hasattr(self, "strategy_var"):
            previous_strategy = {
                self._tr("strategy_global"): "global",
                self._tr("strategy_chapter"): "chapter",
            }.get(self.strategy_var.get())
        self.language = language
        self.translations = TRANSLATIONS[language]
        self.root.title(self._tr("window_title"))
        if hasattr(self, "notebook"):
            self.notebook.tab(self.document_tab, text=self._tr("tab_document"))
            self.notebook.tab(self.formatting_tab, text=self._tr("tab_formatting"))

        for widget, key in self._localized_widgets:
            widget.configure(text=self._tr(key))

        self.list_style_combo.configure(
            values=(self._tr("list_style_user"), self._tr("list_style_sanl"))
        )
        self.list_leader_combo.configure(
            values=(
                self._tr("leader_dot"),
                self._tr("leader_space"),
                self._tr("leader_underscore"),
                self._tr("leader_none"),
            )
        )
        self.strategy_combo.configure(
            values=(self._tr("strategy_global"), self._tr("strategy_chapter"))
        )
        self.language_combo.configure(
            values=tuple(
                self._tr("language_{}".format(code))
                for code in SUPPORTED_LANGUAGES
            )
        )
        self.language_var.set(_language_display_name(self.publication_language, language))
        if previous_strategy is not None:
            strategy_labels = {
                "global": self._tr("strategy_global"),
                "chapter": self._tr("strategy_chapter"),
            }
            self.strategy_var.set(strategy_labels[previous_strategy])
        self._set_combo_display_values()
        self._update_list_leader_state()

    def _set_combo_display_values(self):
        style_labels = {
            "user": self._tr("list_style_user"),
            "sanl": self._tr("list_style_sanl"),
        }
        leader_labels = {
            "dot": self._tr("leader_dot"),
            "space": self._tr("leader_space"),
            "underscore": self._tr("leader_underscore"),
            "none": self._tr("leader_none"),
        }
        self.list_style_display.set(style_labels[self.list_style])
        if self.list_style == "user":
            self.list_leader_display.set(self._tr("leader_document"))
        else:
            self.list_leader_display.set(leader_labels[self.list_leader])

    def _create_radio_option(self, parent, text_key, value):
        """Create a radio option with a larger custom-drawn indicator."""
        frame = tk.Frame(parent, bg="#F2F5F9", cursor="hand2")
        indicator = tk.Canvas(
            frame, width=24, height=24, bg="#F2F5F9",
            highlightthickness=0, bd=0, cursor="hand2",
        )
        indicator.pack(side="left", padx=(0, 7))
        outer = indicator.create_oval(
            2, 2, 22, 22, outline="#526579", width=1.6, fill="#FFFFFF"
        )
        inner = indicator.create_oval(
            7, 7, 17, 17, outline="", fill="#3979C6",
            state="hidden",
        )
        label = self._add_localized_widget(
            tk.Label(
                frame, text=self._tr(text_key), bg="#F2F5F9",
                fg="#202020", font=("Segoe UI", 10), cursor="hand2",
            ),
            text_key,
        )
        label.pack(side="left")

        def select(event=None):
            self.config_mode.set(value)
            self._update_config_state()

        for widget in (frame, indicator, label):
            widget.bind("<Button-1>", select)

        self._config_radio_indicators[value] = (indicator, inner)
        return frame

    def _refresh_config_radios(self):
        """Refresh the selected state of custom configuration radio buttons."""
        for value, (canvas, inner) in self._config_radio_indicators.items():
            canvas.itemconfigure(
                inner,
                state="normal" if self.config_mode.get() == value else "hidden",
            )

    def _build_ui(self):
        """Build the publication dialog with separate document and formatting tabs."""
        self.root.configure(bg="#F2F5F9")

        header = tk.Frame(self.root, bg="#416FA8", padx=16, pady=11)
        header.grid(row=0, column=0, sticky="ew")
        self.header_label = self._add_localized_widget(
            tk.Label(
                header, text=self._tr("publication_header"),
                bg="#416FA8", fg="#FFFFFF",
                font=("Segoe UI", 11, "bold"), anchor="w",
            ),
            "publication_header",
        )
        self.header_label.pack(side="left")

        content = tk.Frame(self.root, bg="#F2F5F9", padx=14, pady=12)
        content.grid(row=1, column=0, sticky="nsew")

        style = ttk.Style(self.root)
        style.configure("SANL.TNotebook", background="#F2F5F9", borderwidth=0)
        style.configure(
            "SANL.TNotebook.Tab",
            font=("Segoe UI", 10),
            padding=(14, 7),
        )
        self.notebook = ttk.Notebook(content, style="SANL.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        self.document_tab = tk.Frame(self.notebook, bg="#F2F5F9", padx=18, pady=16)
        self.formatting_tab = tk.Frame(self.notebook, bg="#F2F5F9", padx=18, pady=16)
        self.notebook.add(self.document_tab, text=self._tr("tab_document"))
        self.notebook.add(self.formatting_tab, text=self._tr("tab_formatting"))

        tab = self.document_tab
        tab.columnconfigure(1, weight=1)
        label_font = ("Segoe UI", 10)
        value_font = ("Segoe UI", 10)

        document_label = self._add_localized_widget(
            tk.Label(tab, text=self._tr("document"), bg="#F2F5F9",
                     fg="#202020", font=label_font), "document"
        )
        document_label.grid(row=0, column=0, sticky="w", padx=(0, 12), pady=(2, 16))
        self.document_path_label = tk.Label(
            tab, text=self.document_path.name, bg="#F2F5F9",
            fg="#202020", font=value_font, anchor="w",
        )
        self.document_path_label.grid(
            row=0, column=1, columnspan=2, sticky="w", pady=(2, 8)
        )
        self._attach_tooltip(self.document_path_label, str(self.document_path.resolve()))

        config_path_title = self._add_localized_widget(
            tk.Label(
                tab, text=self._tr("config_path_used"), bg="#F2F5F9",
                fg="#202020", font=label_font,
            ),
            "config_path_used",
        )
        config_path_title.grid(
            row=1, column=0, sticky="w", padx=(0, 12), pady=(2, 16)
        )
        self.config_path_label = tk.Label(
            tab, text="", bg="#F2F5F9", fg="#526579",
            font=value_font, anchor="w",
        )
        self.config_path_label.grid(
            row=1, column=1, columnspan=2, sticky="w", pady=(2, 16)
        )
        self._attach_tooltip(self.config_path_label, "")

        options_header = self._add_localized_widget(
            tk.Label(tab, text=self._tr("publication_options"), bg="#F2F5F9",
                     fg="#263746", font=("Segoe UI", 10, "bold")),
            "publication_options",
        )
        options_header.grid(row=2, column=0, columnspan=3, sticky="w", pady=(0, 8))

        self.config_mode = tk.StringVar(value="manual")
        self._config_radio_indicators = {}
        manual_radio = self._create_radio_option(tab, "manual_configuration", "manual")
        manual_radio.grid(row=3, column=0, columnspan=3, sticky="w", pady=(2, 6))

        self.language_label = self._add_localized_widget(
            tk.Label(tab, text=self._tr("publication_language"), bg="#F2F5F9",
                     fg="#202020", font=label_font), "publication_language"
        )
        self.language_label.grid(row=4, column=0, sticky="w", padx=(28, 12), pady=5)
        self.language_var = tk.StringVar(
            value=_language_display_name(self.publication_language, self.language)
        )
        self.language_combo = ttk.Combobox(
            tab, textvariable=self.language_var,
            values=tuple(
                self._tr("language_{}".format(code))
                for code in SUPPORTED_LANGUAGES
            ),
            state="readonly", width=16,
        )
        self.language_combo.grid(row=4, column=1, sticky="w", pady=5)

        self.strategy_label = self._add_localized_widget(
            tk.Label(tab, text=self._tr("numbering_strategy"), bg="#F2F5F9",
                     fg="#202020", font=label_font), "numbering_strategy"
        )
        self.strategy_label.grid(row=5, column=0, sticky="w", padx=(28, 12), pady=5)
        strategy_display = (
            self._tr("strategy_global")
            if self.numbering_strategy == "global"
            else self._tr("strategy_chapter")
        )
        self.strategy_var = tk.StringVar(value=strategy_display)
        self.strategy_combo = ttk.Combobox(
            tab, textvariable=self.strategy_var,
            values=(self._tr("strategy_global"), self._tr("strategy_chapter")),
            state="readonly", width=18,
        )
        self.strategy_combo.grid(row=5, column=1, sticky="w", pady=5)

        specific_radio = self._create_radio_option(
            tab, "specific_configuration", "file"
        )
        specific_radio.grid(row=6, column=0, columnspan=3, sticky="w", pady=(14, 6))

        self.config_path = tk.StringVar()
        self.config_entry = tk.Entry(
            tab, textvariable=self.config_path, width=48,
            font=value_font, relief="solid", bd=1,
            highlightthickness=0, bg="#FFFFFF",
        )
        self.config_entry.grid(row=7, column=0, columnspan=2, sticky="ew", padx=(28, 0), pady=(2, 8))
        self.config_button = self._add_localized_widget(
            ttk.Button(tab, text=self._tr("browse"), command=self._browse_config),
            "browse",
        )
        self.config_button.grid(row=7, column=2, padx=(8, 0), pady=(2, 8))
        self.configuration_info = self._create_info_icon(
            tab,
            lambda: self._show_info("configuration_help_title", "config_save_help"),
        )
        self.configuration_info.grid(row=2, column=3, sticky="w", padx=(10, 0), pady=8)

        format_tab = self.formatting_tab
        format_tab.columnconfigure(1, weight=1)

        list_style_label = self._add_localized_widget(
            tk.Label(format_tab, text=self._tr("list_style"), bg="#F2F5F9",
                     fg="#202020", font=label_font), "list_style"
        )
        list_style_label.grid(row=0, column=0, sticky="w", padx=(0, 12), pady=10)
        # Loaded from the active configuration before the interface is built.
        self.list_style_display = tk.StringVar(value=self._tr("list_style_user"))
        self.list_style_combo = ttk.Combobox(
            format_tab, textvariable=self.list_style_display,
            values=(self._tr("list_style_user"), self._tr("list_style_sanl")),
            state="readonly", width=38,
        )
        self.list_style_combo.grid(row=0, column=1, sticky="ew", pady=10)
        self.list_style_combo.bind("<<ComboboxSelected>>", self._on_list_style_selected)
        self.list_style_info = self._create_info_icon(
            format_tab,
            lambda: self._show_info("list_style_help_title", "list_style_help"),
        )
        self.list_style_info.grid(row=0, column=2, sticky="w", padx=(10, 0), pady=10)

        list_leader_label = self._add_localized_widget(
            tk.Label(format_tab, text=self._tr("list_leader"), bg="#F2F5F9",
                     fg="#202020", font=label_font), "list_leader"
        )
        list_leader_label.grid(row=1, column=0, sticky="w", padx=(0, 12), pady=10)
        # Loaded from the active configuration before the interface is built.
        self.list_leader_display = tk.StringVar(value=self._tr("leader_dot"))
        self.list_leader_combo = ttk.Combobox(
            format_tab, textvariable=self.list_leader_display,
            values=(self._tr("leader_dot"), self._tr("leader_space"),
                    self._tr("leader_underscore"), self._tr("leader_none")),
            state="readonly", width=18,
        )
        self.list_leader_combo.grid(row=1, column=1, sticky="w", pady=10)
        self.list_leader_combo.bind("<<ComboboxSelected>>", self._on_list_leader_selected)
        self.list_leader_info = self._create_info_icon(
            format_tab,
            lambda: self._show_info("list_leader_help_title", "list_leader_help"),
        )
        self.list_leader_info.grid(row=1, column=2, sticky="w", padx=(10, 0), pady=10)

        footer = tk.Frame(self.root, bg="#F2F5F9", padx=18, pady=12)
        footer.grid(row=2, column=0, sticky="ew")
        tk.Frame(footer, bg="#D7DDE5", height=1).pack(fill="x", pady=(0, 12))
        buttons = tk.Frame(footer, bg="#F2F5F9")
        buttons.pack(side="right")
        cancel_button = self._add_localized_widget(
            ttk.Button(buttons, text=self._tr("cancel"), command=self._cancel),
            "cancel",
        )
        cancel_button.pack(side="left", padx=(0, 8))
        self.publish_button = self._add_localized_widget(
            ttk.Button(buttons, text=self._tr("publish"), command=self._publish),
            "publish",
        )
        self.publish_button.pack(side="left")
        self.root.bind("<Escape>", lambda event: self._cancel())


    def _attach_tooltip(self, widget, text):
        """Show the supplied full path while the pointer is over a widget."""
        tooltip = {"window": None}

        def show(event=None):
            if tooltip["window"] is not None:
                return
            popup = tk.Toplevel(self.root)
            popup.wm_overrideredirect(True)
            popup.configure(bg="#263746")
            label = tk.Label(
                popup,
                text=text,
                bg="#263746",
                fg="#FFFFFF",
                font=("Segoe UI", 9),
                padx=8,
                pady=5,
                justify="left",
            )
            label.pack()
            popup.update_idletasks()
            x = widget.winfo_rootx()
            y = widget.winfo_rooty() + widget.winfo_height() + 5
            popup.geometry("+%d+%d" % (x, y))
            tooltip["window"] = popup

        def hide(event=None):
            popup = tooltip.get("window")
            if popup is not None:
                popup.destroy()
                tooltip["window"] = None

        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)
        widget.bind("<Button-1>", hide)

    def _create_info_icon(self, parent, command):
        """Create a compact, clickable information icon using vector shapes."""
        canvas = tk.Canvas(
            parent,
            width=28,
            height=28,
            highlightthickness=0,
            bd=0,
            bg="#FFFFFF",
            cursor="hand2",
            takefocus=True,
        )

        circle = canvas.create_oval(
            2, 2, 26, 26,
            fill="#3979C6",
            outline="#3979C6",
            width=1,
        )

        # Draw the information symbol from shapes rather than font glyphs.
        # This keeps the icon legible across Windows and Scribus installations.
        stem = canvas.create_line(
            14, 11, 14, 19,
            fill="#FFFFFF",
            width=2.8,
            capstyle=tk.ROUND,
        )
        dot = canvas.create_oval(
            12.6, 6.5, 15.4, 9.3,
            fill="#FFFFFF",
            outline="#FFFFFF",
        )

        def on_enter(event=None):
            canvas.itemconfigure(circle, fill="#2D65A5", outline="#2D65A5")

        def on_leave(event=None):
            canvas.itemconfigure(circle, fill="#3979C6", outline="#3979C6")

        canvas.bind("<Enter>", on_enter)
        canvas.bind("<Leave>", on_leave)
        canvas.bind("<Button-1>", lambda event: command())
        canvas.bind("<Return>", lambda event: command())
        canvas.bind("<space>", lambda event: command())

        return canvas

    def _show_info(self, title_key, message_key):
        """Display help in a compact dialog matching the publication window."""
        dialog = tk.Toplevel(self.root)
        dialog.title(self._tr(title_key))
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.configure(bg="#FFFFFF")

        title_bar = tk.Frame(dialog, bg="#416FA8", padx=14, pady=10)
        title_bar.pack(fill="x")
        tk.Label(
            title_bar,
            text="ⓘ",
            bg="#416FA8",
            fg="#FFFFFF",
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", padx=(0, 9))
        tk.Label(
            title_bar,
            text=self._tr("help_header"),
            bg="#416FA8",
            fg="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        content = tk.Frame(dialog, bg="#F2F5F9", padx=24, pady=18)
        content.pack(fill="both", expand=True)
        paragraphs = self._tr(message_key).split("\n\n")
        for paragraph in paragraphs:
            if paragraph.strip() == "[[TOML_EXAMPLE]]":
                tk.Label(
                    content,
                    text=self._tr("configuration_example_title"),
                    bg="#F2F5F9",
                    fg="#263746",
                    font=("Segoe UI", 10, "bold"),
                    anchor="w",
                    justify="left",
                ).pack(fill="x", pady=(2, 5))
                example_frame = tk.Frame(
                    content, bg="#FFFFFF", bd=1, relief="solid",
                    highlightthickness=0,
                )
                example_frame.pack(fill="x", pady=(0, 12))
                example_text = (
                    '[sanl]\n'
                    f'language = "{self.language}"\n'
                    'numbering_strategy = "chapter"\n'
                    'list_style = "user"\n'
                    'list_leader = "dot"'
                )
                tk.Label(
                    example_frame,
                    text=example_text,
                    bg="#FFFFFF",
                    fg="#263746",
                    font=("Consolas", 10),
                    anchor="w",
                    justify="left",
                    padx=12,
                    pady=10,
                ).pack(fill="x")
                continue

            lines = paragraph.splitlines()
            if lines and lines[0].rstrip().endswith(":"):
                tk.Label(
                    content,
                    text=lines[0].rstrip().rstrip(":"),
                    bg="#F2F5F9",
                    fg="#263746",
                    font=("Segoe UI", 10, "bold"),
                    anchor="w",
                    justify="left",
                ).pack(fill="x", pady=(0, 3))
                body = "\n".join(lines[1:]).strip()
            else:
                body = paragraph.strip()
            if body:
                tk.Label(
                    content,
                    text=body,
                    bg="#F2F5F9",
                    fg="#303030",
                    font=("Segoe UI", 10),
                    anchor="w",
                    justify="left",
                    wraplength=820,
                ).pack(fill="x", pady=(0, 12))

        footer = tk.Frame(dialog, bg="#E9EEF5", padx=14, pady=10)
        footer.pack(fill="x")
        close_button = ttk.Button(
            footer, text=self._tr("close"), command=dialog.destroy
        )
        close_button.pack(side="right")
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
        dialog.update_idletasks()
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + max(0, (self.root.winfo_width() - dialog.winfo_width()) // 2),
            self.root.winfo_rooty() + max(0, (self.root.winfo_height() - dialog.winfo_height()) // 2),
        ))
        dialog.grab_set()
        close_button.focus_set()
        dialog.wait_window()

    def _on_list_style_selected(self, event=None):
        """Convert the localized list style selection to its internal value."""
        selected = self.list_style_combo.get()
        if selected == self._tr("list_style_user"):
            self.list_style = "user"
        else:
            self.list_style = "sanl"
        self._set_combo_display_values()
        self._update_list_leader_state()

    def _on_list_leader_selected(self, event=None):
        """Convert the localized list leader selection to its internal value."""
        selected = self.list_leader_combo.get()
        mapping = {
            self._tr("leader_dot"): "dot",
            self._tr("leader_space"): "space",
            self._tr("leader_underscore"): "underscore",
            self._tr("leader_none"): "none",
        }
        self.list_leader = mapping[selected]

    def _update_config_path_display(self):
        """Display the exact configuration file currently used."""
        path = self.active_config_path
        self.config_path_label.configure(text=str(path))
        self._attach_tooltip(self.config_path_label, str(path))

    def _load_configuration_into_controls(self, config_path):
        """Load all four settings from a selected configuration file."""
        (
            self.publication_language,
            self.numbering_strategy,
            self.list_style,
            self.list_leader,
        ) = _read_config_settings(config_path, self.language)
        self.active_config_path = Path(config_path)
        self.language_var.set(
            _language_display_name(self.publication_language, self.language)
        )
        strategy_labels = {
            "global": self._tr("strategy_global"),
            "chapter": self._tr("strategy_chapter"),
        }
        self.strategy_var.set(strategy_labels[self.numbering_strategy])
        self._set_combo_display_values()
        self._update_list_leader_state()
        self._update_config_path_display()

    def _update_config_state(self):
        """Enable manual settings or the specific configuration file selector."""
        manual = self.config_mode.get() == "manual"
        manual_state = "readonly" if manual else "disabled"
        self.language_combo.configure(state=manual_state)
        self.strategy_combo.configure(state=manual_state)
        if manual:
            self.active_config_path = self.document_config_path
            try:
                self._load_configuration_into_controls(self.document_config_path)
            except (OSError, UnicodeError, ValueError) as exc:
                messagebox.showerror("SANL", str(exc), parent=self.root)
            self.config_entry.grid_remove()
            self.config_button.grid_remove()
        else:
            self.config_entry.grid()
            self.config_button.grid()
            selected = self.config_path.get().strip()
            if selected and Path(selected).is_file():
                try:
                    self._load_configuration_into_controls(Path(selected))
                except (OSError, UnicodeError, ValueError) as exc:
                    messagebox.showerror("SANL", str(exc), parent=self.root)
            else:
                self.config_path_label.configure(text="")
        self.list_style_combo.configure(state="readonly" if manual else "disabled")
        self._update_list_leader_state()
        self._refresh_config_radios()

    def _update_list_leader_state(self):
        """Update list leader availability for the active configuration mode."""
        if self.config_mode.get() == "file" or self.list_style == "user":
            state = "disabled"
        else:
            state = "readonly"
        self.list_leader_combo.configure(state=state)

    def _browse_config(self):
        """Select a SANL configuration file."""
        filename = filedialog.askopenfilename(
            parent=self.root,
            title=self._tr("config_dialog_title"),
            initialdir=str(self.document_path.parent),
            filetypes=[
                (self._tr("config_filetype_sanl"), "sanl.toml"),
                (self._tr("config_filetype_toml"), "*.toml"),
                (self._tr("config_filetype_all"), "*.*"),
            ],
        )

        if filename:
            self.config_path.set(filename)
            try:
                self._load_configuration_into_controls(Path(filename))
            except Exception as exc:
                messagebox.showerror("SANL", str(exc), parent=self.root)
                return
            self._apply_language(self.language)

    def _publish(self):
        """Save manual settings when selected, then publish the document."""
        config_path = None
        publication_language = self.language

        if self.config_mode.get() == "file":
            value = self.config_path.get().strip()
            if not value:
                messagebox.showwarning("SANL", self._tr("select_config"), parent=self.root)
                return
            config_path = Path(value)
            if not config_path.is_file():
                messagebox.showwarning("SANL", self._tr("config_not_found"), parent=self.root)
                return
            try:
                (
                    publication_language,
                    numbering_strategy,
                    configured_list_style,
                    configured_list_leader,
                ) = _read_config_settings(config_path, self.language)
                self.publication_language = publication_language
                self.numbering_strategy = numbering_strategy
                self.list_style = configured_list_style
                self.list_leader = configured_list_leader
                self._set_combo_display_values()
            except Exception as exc:
                messagebox.showerror("SANL", str(exc), parent=self.root)
                return
        else:
            language_labels = {
                self._tr("language_{}".format(code)): code
                for code in SUPPORTED_LANGUAGES
            }
            publication_language = language_labels.get(self.language_var.get())
            if publication_language is None:
                messagebox.showerror(
                    "SANL",
                    self._tr("invalid_config_language").format(
                        language=self.language_var.get()
                    ),
                    parent=self.root,
                )
                return
            strategy_labels = {
                self._tr("strategy_global"): "global",
                self._tr("strategy_chapter"): "chapter",
            }
            numbering_strategy = strategy_labels.get(self.strategy_var.get())
            if numbering_strategy is None:
                messagebox.showerror(
                    "SANL", self._tr("invalid_numbering_strategy").format(
                        strategy=self.strategy_var.get()
                    ), parent=self.root
                )
                return
            try:
                _write_document_config(
                    self.document_config_path,
                    publication_language,
                    numbering_strategy,
                    self.list_style,
                    self.list_leader,
                )
                # Always pass the global configuration explicitly.
                # Otherwise the SANL engine may load another sanl.toml
                # from its working directory or next to the source document.
                config_path = self.document_config_path
            except Exception as exc:
                messagebox.showerror(
                    "SANL",
                    self._tr("config_write_failed") + "\n\n" + str(self.document_config_path) + "\n\n" + str(exc),
                    parent=self.root,
                )
                return
            self.publication_language = publication_language

        # Run the external SANL process outside Tk's UI thread. The progress
        # window remains responsive while Scribus publication is in progress.
        self.publish_button.configure(state="disabled")
        self.root.protocol("WM_DELETE_WINDOW", lambda: None)

        progress_window = tk.Toplevel(self.root)
        progress_window.title("SANL")
        progress_window.resizable(False, False)
        progress_window.transient(self.root)
        progress_window.protocol("WM_DELETE_WINDOW", lambda: None)

        progress_frame = tk.Frame(progress_window, bg="#FFFFFF", padx=28, pady=24)
        progress_frame.pack(fill="both", expand=True)

        tk.Label(
            progress_frame,
            text=self._tr("publication_in_progress"),
            bg="#FFFFFF",
            fg="#202020",
            font=("Segoe UI", 11),
            anchor="w",
            justify="left",
        ).pack(fill="x", pady=(0, 18))

        progress_bar = ttk.Progressbar(
            progress_frame,
            mode="indeterminate",
            length=340,
        )
        progress_bar.pack(fill="x")
        progress_bar.start(12)

        progress_window.update_idletasks()
        width = max(390, progress_window.winfo_reqwidth())
        height = progress_window.winfo_reqheight()
        x = self.root.winfo_rootx() + max(0, (self.root.winfo_width() - width) // 2)
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - height) // 2)
        progress_window.geometry(f"{width}x{height}+{x}+{y}")
        progress_window.grab_set()
        progress_window.lift()

        result_queue = queue.Queue()

        def publication_worker():
            try:
                result = _run_sanl_publish(
                    self.document_path,
                    config_path=config_path,
                    list_style=self.list_style,
                    list_leader=self.list_leader,
                    language=publication_language,
                )
                result_queue.put((True, result))
            except Exception as exc:
                result_queue.put((False, exc))

        threading.Thread(
            target=publication_worker,
            name="SANL-Publication",
            daemon=True,
        ).start()

        def check_publication_result():
            try:
                succeeded, result = result_queue.get_nowait()
            except queue.Empty:
                self.root.after(100, check_publication_result)
                return

            try:
                progress_bar.stop()
                progress_window.grab_release()
                progress_window.destroy()
            except tk.TclError:
                pass

            if not succeeded:
                self.root.protocol("WM_DELETE_WINDOW", self._cancel)
                self.publish_button.configure(state="normal")
                messagebox.showerror("SANL", str(result), parent=self.root)
                return

            self.output_path = result
            self.root.destroy()

        self.root.after(100, check_publication_result)

    def _cancel(self):
        """Cancel the publication."""
        self.cancelled = True
        self.root.destroy()

    def show(self):
        """Show the dialog and wait for completion."""
        self.root.grab_set()
        self.root.focus_force()
        self.root.wait_window()
        return self.output_path


def _safe_destroy_tk(root):
    """Destroy a Tk root if it still exists; safe during partial initialization."""
    if root is None:
        return
    try:
        if root.winfo_exists():
            root.destroy()
    except Exception:
        # Tk may already have been destroyed, or initialization may be partial.
        pass


def publish_current_document():
    """Publish the current Scribus document with SANL."""
    if not scribus.haveDoc():
        try:
            startup_language = _normalize_language(scribus.getGuiLanguage()) or "en"
        except Exception:
            startup_language = "en"
        _show_message(
            "SANL",
            TRANSLATIONS[startup_language]["no_document"],
            scribus.ICON_WARNING,
        )
        return

    document_path = Path(scribus.getDocName())

    try:
        language = _get_gui_language(document_path)
    except Exception as exc:
        _show_message("SANL", str(exc), scribus.ICON_WARNING)
        return

    translations = TRANSLATIONS[language]

    if not document_path.exists():
        _show_message("SANL", translations["document_not_saved"], scribus.ICON_WARNING)
        return

    if document_path.suffix.lower() != ".sla":
        _show_message("SANL", translations["invalid_document"], scribus.ICON_WARNING)
        return

    # Keep the hidden Tk root under explicit ownership. If Tk creation, dialog
    # construction, or display fails, clean up and return control to Scribus.
    tk_root = None
    dialog = None
    try:
        tk_root = tk.Tk()
        tk_root.withdraw()
        dialog = SanlPublishDialog(tk_root, document_path)
        output_path = dialog.show()
        language = dialog.language
    except Exception as exc:
        _safe_destroy_tk(tk_root)
        _show_message(
            "SANL",
            "Unable to initialize the SANL publication window.\n\n" + str(exc),
            scribus.ICON_WARNING,
        )
        return

    if output_path is None:
        _safe_destroy_tk(tk_root)
        return

    translations = TRANSLATIONS.get(language, TRANSLATIONS["en"])

    try:
        scribus.openDoc(str(output_path))
    except Exception as exc:
        _safe_destroy_tk(tk_root)
        _show_message(
            "SANL",
            translations["open_failed"] + "\n\n" + str(output_path) + "\n\n" + str(exc),
            scribus.ICON_WARNING,
        )
        return

    try:
        _show_publication_success(tk_root, output_path, language)
    except Exception as exc:
        _safe_destroy_tk(tk_root)
        _show_message(
            "SANL",
            translations["publication_success"] + "\n\n" +
            str(output_path) + "\n\n" + str(exc),
            scribus.ICON_WARNING,
        )


def _find_scribus_window_handles(excluded_handle):
    """Find all visible, enabled top-level windows owned by the Scribus process."""
    if os.name != "nt":
        return []

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    enum_callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows.argtypes = [enum_callback, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD),
    ]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.IsWindowEnabled.argtypes = [wintypes.HWND]
    user32.IsWindowEnabled.restype = wintypes.BOOL
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND

    process_id = kernel32.GetCurrentProcessId()
    ga_root = 2
    excluded_top_level = user32.GetAncestor(excluded_handle, ga_root)
    handles = []

    @enum_callback
    def collect(hwnd, unused):
        try:
            if hwnd == excluded_top_level:
                return True
            if not user32.IsWindowVisible(hwnd) or not user32.IsWindowEnabled(hwnd):
                return True

            owner_pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner_pid))
            if owner_pid.value == process_id:
                handles.append(hwnd)
        except Exception:
            pass
        return True

    user32.EnumWindows(collect, 0)
    return handles


def _set_native_window_enabled(hwnd, enabled):
    """Enable or disable a native Windows window without changing its state otherwise."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.EnableWindow.argtypes = [wintypes.HWND, wintypes.BOOL]
    user32.EnableWindow.restype = wintypes.BOOL
    user32.EnableWindow(hwnd, bool(enabled))


def _show_publication_success(root, output_path, language):
    """Reuse the existing Tk root for a compact, copyable success dialog."""
    translations = TRANSLATIONS[language]

    root.title("SANL")
    root.configure(bg="#F2F5F9")
    root.resizable(False, False)
    root.protocol("WM_DELETE_WINDOW", root.destroy)

    content = tk.Frame(root, bg="#FFFFFF", padx=24, pady=22)
    content.pack(fill="both", expand=True)

    tk.Label(
        content,
        text=translations["publication_success"],
        bg="#FFFFFF",
        fg="#202020",
        font=("Segoe UI", 12),
        anchor="w",
    ).pack(fill="x", pady=(0, 18))

    path_row = tk.Frame(content, bg="#FFFFFF")
    path_row.pack(fill="x")
    path_row.grid_columnconfigure(0, weight=1)

    path_text = tk.Text(
        path_row,
        height=3,
        wrap="word",
        font=("Segoe UI", 10),
        bg="#FFFFFF",
        fg="#202020",
        relief="solid",
        bd=1,
        padx=9,
        pady=8,
        highlightthickness=1,
        highlightbackground="#B8C5D4",
        highlightcolor="#416FA8",
    )
    path_text.insert("1.0", str(output_path))
    path_text.configure(state="disabled")
    path_text.grid(row=0, column=0, sticky="nsew")

    feedback = tk.Label(
        content,
        text="",
        bg="#FFFFFF",
        fg="#526579",
        font=("Segoe UI", 9),
        anchor="w",
    )

    def copy_output_path(event=None):
        root.clipboard_clear()
        root.clipboard_append(str(output_path))
        root.update()
        feedback.configure(text=translations["path_copied"])

    copy_icon = tk.Canvas(
        path_row,
        width=44,
        height=44,
        bg="#E8EEF6",
        highlightthickness=1,
        highlightbackground="#B8C5D4",
        cursor="hand2",
        takefocus=1,
    )
    copy_icon.grid(row=0, column=1, sticky="n", padx=(12, 0))
    copy_icon.create_rectangle(
        17, 7, 32, 27, outline="#416FA8", width=2, fill="#FFFFFF"
    )
    copy_icon.create_rectangle(
        11, 13, 26, 34, outline="#416FA8", width=2, fill="#FFFFFF"
    )
    copy_icon.bind("<Button-1>", copy_output_path)
    copy_icon.bind("<Return>", copy_output_path)
    copy_icon.bind("<space>", copy_output_path)

    feedback.pack(fill="x", pady=(8, 0))

    footer = tk.Frame(root, bg="#E9EEF6", padx=18, pady=12)
    footer.pack(fill="x")

    tk.Button(
        footer,
        text="OK",
        command=root.destroy,
        font=("Segoe UI", 10),
        padx=24,
        pady=4,
    ).pack(side="right")

    root.update_idletasks()
    window_width = 900
    window_height = max(230, root.winfo_reqheight())
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = max(0, (screen_width - window_width) // 2)
    y = max(0, (screen_height - window_height) // 2)
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.deiconify()
    root.lift()
    root.focus_force()

    # Tk grabs do not make a Scribus/Qt window modal. On Windows, temporarily
    # disable the Scribus main window and restore it unconditionally afterward.
    disabled_scribus_windows = []
    try:
        if os.name == "nt":
            disabled_scribus_windows = _find_scribus_window_handles(root.winfo_id())
            for window_handle in disabled_scribus_windows:
                _set_native_window_enabled(window_handle, False)

        root.grab_set()
        root.wait_window(root)
    finally:
        for window_handle in disabled_scribus_windows:
            try:
                _set_native_window_enabled(window_handle, True)
            except Exception:
                pass


def _show_message(title, message, icon=scribus.ICON_INFORMATION):
    """Display a Scribus message box."""
    scribus.messageBox(title, message, icon, scribus.BUTTON_OK)


def main():
    """Run the SANL Scribus publication script."""
    publish_current_document()


if __name__ == "__main__":
    main()
