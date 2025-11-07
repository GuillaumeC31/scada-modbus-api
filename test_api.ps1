# Test PowerShell pour l'API SCADA Modbus
$baseUrl = "http://127.0.0.1:8888"

Write-Host "🚀 Test de l'API SCADA Modbus" -ForegroundColor Green
Write-Host "📡 URL de base: $baseUrl" -ForegroundColor Cyan
Write-Host "=" * 50

# Test 1: Health Check
Write-Host "`n🔍 Test 1: Health Check" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Method GET
    Write-Host "✅ Health: $($response | ConvertTo-Json)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur Health: $_" -ForegroundColor Red
}

# Test 2: TCP Check 
Write-Host "`n🔍 Test 2: TCP Check (localhost:80)" -ForegroundColor Yellow
try {
    $body = @{
        ip = "127.0.0.1"
        port = 80
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$baseUrl/tcp-check" -Method POST -Body $body -ContentType "application/json"
    Write-Host "✅ TCP Check: $($response | ConvertTo-Json)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur TCP Check: $_" -ForegroundColor Red
}

# Test 3: Scan Modbus
Write-Host "`n🔍 Test 3: Scan Modbus (simulation locale)" -ForegroundColor Yellow
try {
    $body = @{
        ips = @("127.0.0.1")
        unit_start = 1
        unit_end = 2
        port = 502
        transport = "tcp"
        per_unit_timeout_ms = 500
        pause_ms = 50
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$baseUrl/scan" -Method POST -Body $body -ContentType "application/json"
    Write-Host "✅ Scan: $($response | ConvertTo-Json -Depth 4)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur Scan: $_" -ForegroundColor Red
}

# Test 4: DIO (Digital I/O)
Write-Host "`n🔍 Test 4: Digital I/O (test structure)" -ForegroundColor Yellow
try {
    $body = @{
        ip = "127.0.0.1"
        port = 502
        unit = 1
        transport = "tcp"
        timeout_ms = 500
        di_count = 4
        coil_count = 4
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$baseUrl/dio" -Method POST -Body $body -ContentType "application/json"
    Write-Host "✅ DIO: $($response | ConvertTo-Json -Depth 4)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur DIO: $_" -ForegroundColor Red
}

# Test 5: Exemple Waveshare (simulation)
Write-Host "`n🔍 Test 5: Simulation Waveshare (port 4196)" -ForegroundColor Yellow
try {
    $body = @{
        ips = @("192.168.1.100")
        unit_start = 1
        unit_end = 1
        port = 4196
        transport = "rtu_over_tcp"
        per_unit_timeout_ms = 700
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$baseUrl/scan" -Method POST -Body $body -ContentType "application/json"
    Write-Host "✅ Waveshare Scan: $($response | ConvertTo-Json -Depth 4)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur Waveshare: $_" -ForegroundColor Red
}

Write-Host "`n✨ Tests terminés" -ForegroundColor Green