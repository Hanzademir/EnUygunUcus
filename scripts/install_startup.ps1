# UcuzaKaç'ı Windows başlangıcına (Startup) ekler.
$repoRoot = Split-Path -Parent $PSScriptRoot
$startupDir = [Environment]::GetFolderPath("Startup")
$shortcutPath = Join-Path $startupDir "UcuzakacRadar.lnk"
$batPath = Join-Path $repoRoot "scripts\start_tray.bat"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $batPath
$shortcut.WorkingDirectory = $repoRoot
$shortcut.WindowStyle = 7  # Minimized
$icoPath = Join-Path $repoRoot "assets\logo.ico"
if (Test-Path $icoPath) { $shortcut.IconLocation = $icoPath }
$shortcut.Save()

Write-Host "UcuzaKaç Windows başlangıcına eklendi: $shortcutPath" -ForegroundColor Green
