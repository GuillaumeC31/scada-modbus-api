# Service de démarrage pour l'API SCADA Modbus
# À utiliser avec NSSM ou comme script de démarrage

$apiPath = "D:\20_PC_SUPERVISION\modbus-api"
$pythonExe = "$apiPath\.venv\Scripts\python.exe"

# Configuration pour production
$env:PYTHONPATH = $apiPath
Set-Location $apiPath

Write-Host "🚀 Démarrage de l'API SCADA Modbus en production..." -ForegroundColor Green
Write-Host "📡 URL: http://0.0.0.0:8000" -ForegroundColor Cyan
Write-Host "📝 Documentation: http://localhost:8000/docs" -ForegroundColor Cyan

# Démarrage avec gestion des erreurs
try {
    & $pythonExe -m uvicorn modbus_api:app --host 0.0.0.0 --port 8000 --workers 1
} catch {
    Write-Host "❌ Erreur de démarrage: $_" -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour continuer..."
}