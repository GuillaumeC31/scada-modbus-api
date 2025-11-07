#!/usr/bin/env python3
"""Test simple de l'API SCADA Modbus avec requests"""

import requests
import json
import time

def test_api():
    base_url = "http://127.0.0.1:8888"
    
    print("🚀 Test de l'API SCADA Modbus")
    print(f"📡 URL de base: {base_url}")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n🔍 Test 1: Health Check")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Health: {response.json()}")
    except Exception as e:
        print(f"❌ Erreur Health: {e}")
    
    # Test 2: TCP Check 
    print("\n🔍 Test 2: TCP Check (localhost:80)")
    try:
        payload = {"ip": "127.0.0.1", "port": 80}
        response = requests.post(f"{base_url}/tcp-check", json=payload, timeout=5)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ TCP Check: {response.json()}")
    except Exception as e:
        print(f"❌ Erreur TCP Check: {e}")
    
    # Test 3: Scan Modbus (simulation)
    print("\n🔍 Test 3: Scan Modbus (simulation locale)")
    try:
        payload = {
            "ips": ["127.0.0.1"],
            "unit_start": 1,
            "unit_end": 2,
            "port": 502,
            "transport": "tcp",
            "per_unit_timeout_ms": 500,
            "pause_ms": 50
        }
        response = requests.post(f"{base_url}/scan", json=payload, timeout=10)
        print(f"✅ Status: {response.status_code}")
        result = response.json()
        print(f"✅ Scan trouvé {len(result['devices'])} résultats en {result['elapsed_s']}s")
        for device in result['devices'][:3]:  # Affiche les 3 premiers
            print(f"   📍 {device['ip']}:{device['unit']} - Détecté: {device['detected']} - Erreur: {device.get('error', 'Aucune')}")
    except Exception as e:
        print(f"❌ Erreur Scan: {e}")
    
    # Test 4: DIO (Digital I/O)
    print("\n🔍 Test 4: Digital I/O (test structure)")
    try:
        payload = {
            "ip": "127.0.0.1",
            "port": 502,
            "unit": 1,
            "transport": "tcp",
            "timeout_ms": 500,
            "di_count": 4,
            "coil_count": 4
        }
        response = requests.post(f"{base_url}/dio", json=payload, timeout=5)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ DIO: {response.json()}")
    except Exception as e:
        print(f"❌ Erreur DIO: {e}")
    
    # Test 5: Exemple Waveshare
    print("\n🔍 Test 5: Simulation Waveshare (port 4196)")
    try:
        payload = {
            "ips": ["192.168.1.100"],
            "unit_start": 1,
            "unit_end": 1,
            "port": 4196,
            "transport": "rtu_over_tcp",
            "per_unit_timeout_ms": 700
        }
        response = requests.post(f"{base_url}/scan", json=payload, timeout=5)
        print(f"✅ Status: {response.status_code}")
        result = response.json()
        print(f"✅ Waveshare scan: {len(result['devices'])} résultats")
        if result['devices']:
            device = result['devices'][0]
            print(f"   📍 {device['ip']}:{device['unit']} - Erreur: {device.get('error', 'Aucune')}")
    except Exception as e:
        print(f"❌ Erreur Waveshare: {e}")
    
    print("\n✨ Tests terminés")

if __name__ == "__main__":
    test_api()