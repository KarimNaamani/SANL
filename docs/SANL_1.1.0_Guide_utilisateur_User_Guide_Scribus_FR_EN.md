# SANL 1.1.0 --- Guide utilisateur Scribus

## Version française

Ce guide présente la publication d'un document Scribus contenant des
balises SANL.

### 1. Installation

1.  Téléchargez `SANL-Setup-1.1.0.exe` depuis les Releases GitHub de
    SANL.
2.  Exécutez l'installateur.
3.  Vérifiez le répertoire des scripts Scribus proposé pour
    l'intégration.
4.  Terminez l'installation. Redémarrez Scribus s'il était ouvert.

L'installation place le moteur `sanl.exe` et le script de publication
dans leurs emplacements respectifs et ajoute SANL au menu **Scripts**.

### 2. Préparer le document

1.  Ouvrez le fichier `.sla` dans Scribus.
2.  Enregistrez le document source.
3.  Vérifiez que les balises SANL présentes sont correctement écrites.

SANL produit un nouveau document `.sla` publié : le fichier source n'est
pas écrasé.

### 3. Lancer la publication

Dans Scribus, ouvrez **Scripts** et choisissez le script de publication
SANL (`sanl_publish.py`). La fenêtre SANL s'ouvre.

### 4. Document et configuration

Dans l'onglet **Document et configuration** : - **Détection
automatique** : utilise la configuration découverte par SANL. -
**Sélectionner un fichier de configuration** : permet de choisir un
fichier `sanl.toml`.

Le fichier de configuration permet notamment de régler la langue des
diagnostics et la stratégie de numérotation. Sans configuration
personnelle, conservez la détection automatique et les valeurs par
défaut.

### 5. Mise en forme des listes

Dans l'onglet **Mise en forme des listes** :

**Style de liste** - **Utiliser les styles du document Scribus** :
conserve les styles de paragraphe du document. - **Mise en forme
automatique** : SANL crée et configure les styles nécessaires.

**Caractère de remplissage** - **Points (`dot`)** :
`Titre de figure........................5` - **Espaces (`space`)** -
**Underscores (`underscore`)** - **Aucun (`none`)**

### 6. Publier

1.  Vérifiez les paramètres.
2.  Cliquez sur **Publier**.
3.  Attendez la fin de la progression.
4.  SANL ouvre le document publié dans Scribus.

Selon les balises du document, SANL produit la numérotation, les
références croisées et les listes prises en charge (figures, tableaux et
équations).

### 7. Erreurs

En présence d'une erreur bloquante, SANL arrête la publication. Le
diagnostic peut indiquer le code, la page, la ligne, la colonne et un
extrait de contexte, selon les informations disponibles.

Corrigez la balise dans le document source, enregistrez, puis relancez
la publication. Le document source reste intact.

### 8. Configuration utilisateur

La configuration utilisateur est préservée lors de la désinstallation,
afin de pouvoir retrouver ses préférences lors d'une réinstallation.

------------------------------------------------------------------------

## English version

This guide explains how to publish a Scribus document containing SANL
markers.

### 1. Installation

1.  Download `SANL-Setup-1.1.0.exe` from SANL's GitHub Releases.
2.  Run the installer.
3.  Check the Scribus Scripts directory selected for integration.
4.  Complete installation. Restart Scribus if it was running.

The installer places `sanl.exe` and the publication script in their
respective locations and adds SANL to Scribus' **Scripts** menu.

### 2. Prepare the document

1.  Open the `.sla` file in Scribus.
2.  Save the source document.
3.  Check that the SANL markers are correctly written.

SANL creates a new published `.sla` document; the source file is not
overwritten.

### 3. Launch publication

In Scribus, open **Scripts** and select the SANL publication script
(`sanl_publish.py`). The SANL window opens.

### 4. Document and configuration

In the **Document and configuration** tab: - **Detect automatically**:
uses the configuration discovered by SANL. - **Select a configuration
file**: lets you choose a `sanl.toml` file.

The configuration can set, among other things, the diagnostic language
and numbering strategy. If you have no personal configuration, keep
automatic detection and the defaults.

### 5. List formatting

In the **List formatting** tab:

**List style** - **Use Scribus document styles**: keeps the document's
paragraph styles. - **Use automatic formatting**: SANL creates and
configures the required styles.

**List leader** - **Dots (`dot`)**:
`Figure title........................5` - **Spaces (`space`)** -
**Underscores (`underscore`)** - **None (`none`)**

### 6. Publish

1.  Review the settings.
2.  Click **Publish**.
3.  Wait for the progress to finish.
4.  SANL opens the published document in Scribus.

Depending on the markers in the document, SANL generates numbering,
cross-references, and supported lists (figures, tables, and equations).

### 7. Errors

If a blocking error is found, SANL stops publication. The diagnostic may
provide an error code, page, line, column, and context excerpt, where
available.

Correct the marker in the source document, save it, and publish again.
The source document remains intact.

### 8. User configuration

The user configuration is preserved when SANL is uninstalled, so
preferences can be reused after reinstalling.
