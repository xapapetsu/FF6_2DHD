# Builds the mod and copies it into the game. local\env.ps1 may hold settings for this PC, such as another TEMP folder.
param([string]$GameDir)
if (Test-Path "$PSScriptRoot\local\env.ps1") { . "$PSScriptRoot\local\env.ps1" }
if (-not $GameDir) { $GameDir = $env:FF6_GAME }; if (-not $GameDir) { 'Which game folder? Use -GameDir "<your game folder>" or set FF6_GAME.'; exit 1 }
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'; $env:DOTNET_NOLOGO = '1'
dotnet build "$PSScriptRoot\FF6TwoDHD.csproj" -c Release -v q "-p:GameDir=$GameDir"
if ($LASTEXITCODE -ne 0) { exit 1 }
& "$PSScriptRoot\check-calls.ps1" -Dll "$PSScriptRoot\bin\Release\net6.0\FF6TwoDHD.dll" -Game $GameDir; if ($LASTEXITCODE) { exit 1 }
$dest = Join-Path $GameDir 'BepInEx\plugins\FF6TwoDHD'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item "$PSScriptRoot\bin\Release\net6.0\FF6TwoDHD.dll" $dest -Force -ErrorAction Stop
Copy-Item "$PSScriptRoot\native\bin\ff6fx.dll" "$dest\ff6fx.native" -Force -ErrorAction Stop   # another name, so the mod loader does not take it for a mod
New-Item -ItemType Directory -Force "$dest\maps" | Out-Null
Get-ChildItem "$PSScriptRoot\worlds" -ErrorAction SilentlyContinue | Where-Object { $old = Get-Item "$dest\maps\$($_.Name)" -ErrorAction SilentlyContinue; -not $old -or $old.Length -ne $_.Length -or $old.LastWriteTimeUtc -ne $_.LastWriteTimeUtc } | Copy-Item -Destination "$dest\maps" -Force -ErrorAction Stop      # only what has changed: Windows scans every new file when the game opens it for the first time, and the town alone has 340 MB
Get-Item "$dest\FF6TwoDHD.dll" | ForEach-Object { "Installed $($_.FullName) ($($_.Length) bytes)" }
