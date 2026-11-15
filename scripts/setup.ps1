param([switch]$Start)
$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$appRoot = Join-Path $repoRoot "app_latest"
$venv = Join-Path $repoRoot ".venv"
if (-not (Test-Path $venv)) { python -m venv $venv }
$python = Join-Path $venv "Scripts\python.exe"
& $python -m pip install --upgrade pip
& $python -m pip install -r (Join-Path $appRoot "requirements.txt")
$envFile = Join-Path $appRoot ".env"
if ((-not (Test-Path $envFile)) -or ((Get-Content -Raw $envFile).Trim().Length -eq 0)) {
    Copy-Item (Join-Path $appRoot ".env.example") $envFile
    Write-Host "已创建 app_latest/.env。请填写 DEEPSEEK_API_KEY 后再启动。" -ForegroundColor Yellow
}
if ($Start) {
    Push-Location $appRoot
    try { & $python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload }
    finally { Pop-Location }
}
