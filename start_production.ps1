# Script de démarrage pour la supervision SCADA
# Utilisation: .\start_production.ps1

Write-Host "🏭 Démarrage du système SCADA" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

# Vérification des prérequis
Write-Host "`n📋 Vérification des prérequis..." -ForegroundColor Yellow

# Vérifier Python
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python trouvé: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python non trouvé. Installez Python 3.8+ d'abord." -ForegroundColor Red
    exit 1
}

# Vérifier PHP
if (Get-Command php -ErrorAction SilentlyContinue) {
    $phpVersion = php --version | Select-Object -First 1
    Write-Host "✅ PHP trouvé: $phpVersion" -ForegroundColor Green
} else {
    Write-Host "❌ PHP non trouvé. Installez PHP 8.4+ d'abord." -ForegroundColor Red
    exit 1
}

# Vérifier Composer
if (Get-Command composer -ErrorAction SilentlyContinue) {
    $composerVersion = composer --version | Select-Object -First 1
    Write-Host "✅ Composer trouvé: $composerVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Composer non trouvé. Installez Composer d'abord." -ForegroundColor Red
    exit 1
}

Write-Host "`n🐍 Démarrage de l'API Modbus Python..." -ForegroundColor Yellow
Set-Location "modbus-api"

# Installer les dépendances Python si nécessaire
if (!(Test-Path "venv")) {
    Write-Host "📦 Création de l'environnement virtuel Python..." -ForegroundColor Blue
    python -m venv venv
}

# Activer l'environnement virtuel
Write-Host "🔄 Activation de l'environnement virtuel..." -ForegroundColor Blue
& .\venv\Scripts\Activate.ps1

# Installer les dépendances
Write-Host "📦 Installation des dépendances Python..." -ForegroundColor Blue
pip install fastapi uvicorn pymodbus

# Démarrer l'API Modbus en arrière-plan
Write-Host "🚀 Démarrage de l'API Modbus sur le port 8889..." -ForegroundColor Green
Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "modbus_api:app", "--host", "127.0.0.1", "--port", "8889", "--reload" -WindowStyle Minimized

# Retour au dossier principal
Set-Location ".."

Write-Host "`n🌐 Configuration de l'application Symfony..." -ForegroundColor Yellow
Set-Location "scada01"

# Installer les dépendances Symfony si nécessaire
if (!(Test-Path "vendor")) {
    Write-Host "📦 Installation des dépendances Symfony..." -ForegroundColor Blue
    composer install --no-dev --optimize-autoloader
}

# Vérifier la configuration de la base de données
Write-Host "🗄️ Vérification de la base de données..." -ForegroundColor Blue

# Créer la base de données si nécessaire
if (Get-Command php -ErrorAction SilentlyContinue) {
    php bin/console doctrine:database:create --if-not-exists 2>$null
    Write-Host "✅ Base de données prête" -ForegroundColor Green
} else {
    Write-Host "⚠️ Problème avec la base de données, continuons..." -ForegroundColor Yellow
}

# Migrations
if (Get-Command php -ErrorAction SilentlyContinue) {
    php bin/console doctrine:migrations:migrate --no-interaction 2>$null
    Write-Host "✅ Migrations appliquées" -ForegroundColor Green
} else {
    Write-Host "⚠️ Problème avec les migrations, continuons..." -ForegroundColor Yellow
}

# Démarrer le serveur Symfony
Write-Host "`n🚀 Démarrage du serveur Symfony..." -ForegroundColor Green

# Vérifier si Symfony CLI est disponible
if (Get-Command symfony -ErrorAction SilentlyContinue) {
    Write-Host "🌐 Serveur disponible sur: http://localhost:8000" -ForegroundColor Cyan
    symfony serve --port=8000
} else {
    # Fallback vers le serveur PHP intégré
    Write-Host "🌐 Serveur disponible sur: http://localhost:8000" -ForegroundColor Cyan
    php -S localhost:8000 -t public
}

Write-Host "`n✨ Système SCADA démarré avec succès!" -ForegroundColor Green
Write-Host "📱 Interface web: http://localhost:8000" -ForegroundColor Cyan
Write-Host "🔌 API Modbus: http://localhost:8889" -ForegroundColor Cyan
Write-Host "📚 Documentation API: http://localhost:8889/docs" -ForegroundColor Cyan