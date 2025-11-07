#!/usr/bin/env python3
"""
Test simple de l'API Modbus SCADA
"""

import requests
import time

def test_api():
    print("🧪 Test de l'API Modbus SCADA")
    print("=" * 40)
    
    api_url = "http://127.0.0.1:8889"
    
    # Test de santé
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        data = response.json()
        print(f"✅ API Health: {data}")
        return True
    except Exception as e:
        print(f"❌ API non accessible: {e}")
        return False

if __name__ == "__main__":
    if test_api():
        print("✅ API opérationnelle")
    else:
        print("❌ API non disponible")