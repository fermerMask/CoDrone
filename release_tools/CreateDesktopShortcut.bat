@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$desktop=[Environment]::GetFolderPath('Desktop'); $target=(Resolve-Path '.\CoDroneEduJaEditor.exe').Path; $icon=$target; $lnk=Join-Path $desktop 'CoDrone EDU JA Editor.lnk'; $w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut($lnk); $s.TargetPath=$target; $s.WorkingDirectory=(Get-Location).Path; $s.IconLocation=$icon; $s.Description='CoDrone EDU JA Blockly Editor'; $s.Save(); Write-Host 'Created shortcut:' $lnk"
pause
