; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{4AA47BBE-5219-55F5-82D5-0AB8AA7CED90}
AppName=LED Golf
AppVersion={#AppVersion}
AppVerName=LED Golf {#AppVersion}
DefaultDirName={autopf}\LED Golf
DefaultGroupName=LED Golf
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDGolfSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDGolf.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDGolf\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Golf"; Filename: "{app}\LEDGolf.exe"
Name: "{autodesktop}\LED Golf"; Filename: "{app}\LEDGolf.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDGolf.exe"; Description: "&Play LED Golf now"; Flags: nowait postinstall skipifsilent
