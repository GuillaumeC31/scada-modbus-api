# Script de démarrage simplifié pour SCADA
Write-Host "🏭 Démarrage du système SCADA" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

# Vérification des prérequis
Write-Host "`n📋 Vérification des prérequis..." -ForegroundColor Yellow

# Vérifier Python
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonVersion = python --version
    Write-Host "✅ Python: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python non trouvé" -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour continuer quand même"
}

# Vérifier PHP
if (Get-Command php -ErrorAction SilentlyContinue) {
    $phpVersion = php --version | Select-Object -First 1
    Write-Host "✅ PHP trouvé" -ForegroundColor Green
} else {
    Write-Host "❌ PHP non trouvé" -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour continuer quand même"
}

Write-Host "`n🐍 Démarrage de l'API Modbus..." -ForegroundColor Yellow
Set-Location "modbus-api"

# Installer les dépendances si Python est disponible
if (Get-Command python -ErrorAction SilentlyContinue) {
    Write-Host "📦 Installation des dépendances..." -ForegroundColor Blue
    pip install fastapi uvicorn pymodbus 2>$null

    Write-Host "🚀 Démarrage API Modbus sur port 8889..." -ForegroundColor Green
    Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "modbus_api:app", "--host", "127.0.0.1", "--port", "8889" -WindowStyle Minimized
    Start-Sleep -Seconds 3
}

Set-Location ".."
Write-Host "`n🌐 Configuration Symfony..." -ForegroundColor Yellow
Set-Location "scada01"

# Installer dépendances Symfony si PHP disponible
if (Get-Command composer -ErrorAction SilentlyContinue) {
    if (!(Test-Path "vendor")) {
        Write-Host "📦 Installation dépendances Symfony..." -ForegroundColor Blue
        composer install --no-dev
    }
}

Write-Host "`n🚀 Démarrage serveur web..." -ForegroundColor Green

if (Get-Command symfony -ErrorAction SilentlyContinue) {
    Write-Host "🌐 Interface SCADA: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "🔌 API Modbus: http://localhost:8889" -ForegroundColor Cyan
    Write-Host "`nAppuyez sur Ctrl+C pour arrêter" -ForegroundColor Yellow
    symfony serve --port=8000
} elseif (Get-Command php -ErrorAction SilentlyContinue) {
    Write-Host "🌐 Interface SCADA: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "🔌 API Modbus: http://localhost:8889" -ForegroundColor Cyan
    Write-Host "`nAppuyez sur Ctrl+C pour arrêter" -ForegroundColor Yellow
    php -S localhost:8000 -t public
} else {
    Write-Host "❌ Impossible de démarrer le serveur web" -ForegroundColor Red
}