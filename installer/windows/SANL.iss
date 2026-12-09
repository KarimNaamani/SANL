#define MyAppName "SANL"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "SANL Project"
#define MyAppExeName "sanl.exe"

; À compiler depuis la racine du projet SANL.
; Fichiers attendus :
;   dist\sanl.exe
;   scribus\sanl_publish.py

[Setup]
AppId={{8F1D51A7-3B4D-4D0A-9C7D-2A0A8E110110}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\SANL
DefaultGroupName=SANL
DisableProgramGroupPage=yes
OutputDir=Output
OutputBaseFilename=SANL-Setup-{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
UninstallDisplayName=SANL {#MyAppVersion}
UninstallFilesDir={app}\Uninstall
ChangesEnvironment=no

[Files]
Source: "..\..\dist\sanl.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\Scribus\share\scripts\sanl_publish.py"; DestDir: "{code:GetScribusScriptsDir}"; DestName: "sanl_publish.py"; Flags: ignoreversion

[Registry]
Root: HKLM; Subkey: "Software\SANL"; ValueType: string; ValueName: "InstallLocation"; ValueData: "{app}"; Flags: uninsdeletevalue
Root: HKLM; Subkey: "Software\SANL"; ValueType: string; ValueName: "ScribusScriptsDir"; ValueData: "{code:GetScribusScriptsDir}"; Flags: uninsdeletevalue

[UninstallDelete]
Type: files; Name: "{reg:HKLM\Software\SANL,ScribusScriptsDir}\sanl_publish.py"

[Run]
Filename: "{app}\sanl.exe"; Parameters: "--version"; StatusMsg: "Vérification de l'installation de SANL..."; Flags: runhidden waituntilterminated

[Code]
var
  ScribusPage: TInputDirWizardPage;
  DetectedScribusScriptsDir: String;

function IsScribusScriptsDir(const Dir: String): Boolean;
begin
  Result := Dir <> '';
  if Result then
    Result := DirExists(AddBackslash(Dir)) and
      FileExists(AddBackslash(ExtractFileDir(Dir)) + 'scribus.exe');
end;

function FindScribusInstallDir(): String;
var
  Candidate: String;
begin
  Result := '';

  { Emplacements courants de Scribus 1.6.x et 1.7.x. }
  Candidate := ExpandConstant('{autopf}\Scribus 1.6.5\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.6.4\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.6.3\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.6.2\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.6.1\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.6.0\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus 1.7.0\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  Candidate := ExpandConstant('{autopf}\Scribus\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;

  { Installation utilisateur éventuelle. }
  Candidate := ExpandConstant('{localappdata}\Programs\Scribus\share\scripts');
  if DirExists(Candidate) then begin Result := Candidate; exit; end;
end;

function GetScribusScriptsDir(Param: String): String;
begin
  Result := ScribusPage.Values[0];
end;

procedure InitializeWizard();
var
  InitialDir: String;
begin
  DetectedScribusScriptsDir := FindScribusInstallDir();

  ScribusPage := CreateInputDirPage(
    wpSelectDir,
    'Intégration avec Scribus',
    'Sélection du répertoire des scripts Scribus',
    'SANL installe automatiquement son script dans le répertoire share\scripts de Scribus.' + #13#10 +
    'Vérifiez le chemin proposé ou sélectionnez le répertoire share\scripts de votre installation.',
    False,
    ''
  );

  InitialDir := DetectedScribusScriptsDir;
  if InitialDir = '' then
    InitialDir := ExpandConstant('{autopf}\Scribus 1.6.5\share\scripts');

  ScribusPage.Add('Répertoire des scripts Scribus :');
  ScribusPage.Values[0] := InitialDir;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  ScriptsDir: String;
begin
  Result := True;

  if CurPageID = ScribusPage.ID then
  begin
    ScriptsDir := Trim(ScribusPage.Values[0]);

    if ScriptsDir = '' then
    begin
      MsgBox(
        'Veuillez indiquer le répertoire share\scripts de Scribus.',
        mbError, MB_OK
      );
      Result := False;
      exit;
    end;

    if not DirExists(ScriptsDir) then
    begin
      MsgBox(
        'Le répertoire sélectionné est introuvable :' + #13#10 + ScriptsDir + #13#10#13#10 +
        'Sélectionnez le répertoire share\scripts de votre installation Scribus.',
        mbError, MB_OK
      );
      Result := False;
      exit;
    end;
  end;
end;
