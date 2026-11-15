$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$appRoot = Join-Path $repoRoot "app_latest"
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) { throw "请先运行 scripts/setup.ps1 安装依赖。" }
Push-Location $appRoot
try { & $python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload }
finally { Pop-Location }
