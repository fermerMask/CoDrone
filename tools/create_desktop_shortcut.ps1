$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$ShortcutPath = Join-Path ([Environment]::GetFolderPath("Desktop")) "CoDrone EDU JA Editor.lnk"
$TargetPath = Join-Path $ProjectRoot "start_app.bat"
$IconPath = Join-Path $ProjectRoot "assets\codrone_edu_ja.ico"

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $TargetPath
$Shortcut.WorkingDirectory = $ProjectRoot
$Shortcut.Description = "Start CoDrone EDU JA Blockly Editor"
if (Test-Path $IconPath) {
  $Shortcut.IconLocation = $IconPath
}
$Shortcut.Save()
Write-Host "Created shortcut: $ShortcutPath"
