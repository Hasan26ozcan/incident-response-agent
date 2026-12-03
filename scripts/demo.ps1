# One-command demo (Windows). Offline by default; add -Live to use the real model from .env.
param([switch]$Live, [string]$Incident = "LAB-004")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$py = if (Test-Path ".\.venv\Scripts\python.exe") { ".\.venv\Scripts\python.exe" } else { "python" }
$argsList = @("scripts\demo.py", "--incident", $Incident)
if ($Live) { $argsList += "--live" }
& $py @argsList
exit $LASTEXITCODE
