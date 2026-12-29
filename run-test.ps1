# Closes the running game, rebuilds the mod, starts the game again and waits for the mod to load.
param([string]$GameDir)
if (Test-Path "$PSScriptRoot\local\env.ps1") { . "$PSScriptRoot\local\env.ps1" }
if (-not $GameDir) { $GameDir = $env:FF6_GAME }; if (-not $GameDir) { 'Which game folder? Use -GameDir "<your game folder>" or set FF6_GAME.'; exit 1 }
Get-Process 'FINAL FANTASY VI' -ErrorAction SilentlyContinue | ForEach-Object { $null = $_.CloseMainWindow(); if (-not $_.WaitForExit(8000)) { 'The game did not close; stopping here.'; exit 1 } }
& "$PSScriptRoot\build.ps1" -GameDir $GameDir
if ($LASTEXITCODE) { exit 1 }
Start-Sleep -Seconds 2
$log = "$GameDir\BepInEx\LogOutput.log"; $before = Get-Date
Start-Process 'steam://rungameid/1173820'
$sw = [Diagnostics.Stopwatch]::StartNew()
while ($sw.Elapsed.TotalSeconds -lt 60) {
  if ((Test-Path $log) -and (Get-Item $log).LastWriteTime -gt $before -and (Select-String -Path $log -Pattern 'Chainloader startup complete' -Quiet -ErrorAction SilentlyContinue)) { break }
  Start-Sleep -Milliseconds 500
}
Select-String -Path $log -Pattern 'FF6 2D-HD|\[Error|\[Fatal' | ForEach-Object { $_.Line }
"Ready after $([math]::Round($sw.Elapsed.TotalSeconds))s"
