#!/usr/bin/env python3
"""Script de test pour l'API SCADA Modbus"""

import asyncio
import json
import aiohttp
import sys

async def test_api():
    base_url = "http://127.0.0.1:8888"
    
    async with aiohttp.ClientSession() as session:
        # Test 1: Health check
        print("🔍 Test 1: Health Check")
        try:
            async with session.get(f"{base_url}/health") as resp:
                data = await resp.json()
                print(f"✅ Health: {data}")
        except Exception as e:
            print(f"❌ Erreur Health: {e}")
        
        # Test 2: TCP Check (localhost)
        print("\n🔍 Test 2: TCP Check (localhost:80)")
        try:
            payload = {"ip": "127.0.0.1", "port": 80}
            async with session.post(f"{base_url}/tcp-check", json=payload) as resp:
                data = await resp.json()
                print(f"✅ TCP Check: {data}")
        except Exception as e:
            print(f"❌ Erreur TCP Check: {e}")
        
        # Test 3: Scan (simulation avec une IP locale)
        print("\n🔍 Test 3: Scan Modbus (IP locale)")
        try:
            payload = {
                "ips": ["127.0.0.1"],
                "unit_start": 1,
                "unit_end": 2,
                "port": 502,
                "transport": "tcp",
                "per_unit_timeout_ms": 500
            }
            async with session.post(f"{base_url}/scan", json=payload) as resp:
                data = await resp.json()
                print(f"✅ Scan: {json.dumps(data, indent=2)}")
        except Exception as e:
            print(f"❌ Erreur Scan: {e}")
        
        # Test 4: DIO (sera en erreur mais teste la structure)
        print("\n🔍 Test 4: Digital I/O (test de structure)")
        try:
            payload = {
                "ip": "127.0.0.1",
                "port": 502,
                "unit": 1,
                "transport": "tcp",
                "timeout_ms": 500
            }
            async with session.post(f"{base_url}/dio", json=payload) as resp:
                data = await resp.json()
                print(f"✅ DIO: {json.dumps(data, indent=2)}")
        except Exception as e:
            print(f"❌ Erreur DIO: {e}")

if __name__ == "__main__":
    print("🚀 Test de l'API SCADA Modbus")
    print("📡 Assurez-vous que l'API tourne sur http://127.0.0.1:8888")
    print("="*50)
    
    try:
        asyncio.run(test_api())
    except KeyboardInterrupt:
        print("\n🛑 Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n💥 Erreur générale: {e}")
        sys.exit(1)
    
    print("\n✨ Tests terminés")