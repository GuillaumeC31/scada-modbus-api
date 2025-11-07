#!/usr/bin/env python3
"""
Test spécifique pour l'infrastructure SCADA avec convertisseurs Waveshare
Architecture:
- 192.168.1.200 : RS232/485/422 TO ETH (B) - Port 4196
- 192.168.1.201-204 : 4CH-RS485 to ETH (B) canaux 1-4 - Port 4196
- 192.168.1.205 : Module 8 E/S - Port 4196
Tous en Modbus TCP to RTU
"""

import asyncio
import json
import requests
import time
from typing import List, Dict

class ScadaAPITester:
    def __init__(self, api_base_url: str = "http://127.0.0.1:9000"):
        self.base_url = api_base_url
        
    def test_health(self) -> bool:
        """Test de santé de l'API"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            data = response.json()
            print(f"✅ API Health: {data}")
            return True
        except Exception as e:
            print(f"❌ API Health Error: {e}")
            return False
    
    def test_waveshare_scan(self) -> Dict:
        """Test de scan sur tous les convertisseurs Waveshare"""
        waveshare_ips = [
            "192.168.1.200",  # RS232/485/422 TO ETH (B)
            "192.168.1.201",  # 4CH-RS485 canal 1
            "192.168.1.202",  # 4CH-RS485 canal 2
            "192.168.1.203",  # 4CH-RS485 canal 3
            "192.168.1.204",  # 4CH-RS485 canal 4
            "192.168.1.205",  # Module 8 E/S
        ]
        
        payload = {
            "ips": waveshare_ips,
            "unit_start": 1,
            "unit_end": 10,  # Scan unités 1-10 sur chaque convertisseur
            "port": 4196,
            "transport": "rtu_over_tcp",
            "per_unit_timeout_ms": 1000,  # 1s timeout pour réseaux industriels
            "pause_ms": 100,  # 100ms entre unités
            "try_mei": True,
            "try_hr": [0, 1, 100, 1000],  # Registres holdings typiques
            "try_ir": [0, 1, 30000]  # Registres d'entrées typiques
        }
        
        try:
            print(f"\n🔍 Scan des convertisseurs Waveshare...")
            response = requests.post(
                f"{self.base_url}/scan", 
                json=payload, 
                timeout=120  # 2 minutes max pour le scan complet
            )
            data = response.json()
            print(f"✅ Scan terminé en {data['elapsed_s']}s")
            
            # Analyse des résultats
            detected_devices = [d for d in data['devices'] if d['detected']]
            failed_connections = [d for d in data['devices'] if d.get('error', '').startswith('connect_failed')]
            
            print(f"📊 Résultats:")
            print(f"   - Appareils détectés: {len(detected_devices)}")
            print(f"   - Connexions échouées: {len(failed_connections)}")
            
            # Détail par convertisseur
            for ip in waveshare_ips:
                ip_devices = [d for d in data['devices'] if d['ip'] == ip and d['detected']]
                print(f"   - {ip}: {len(ip_devices)} appareil(s)")
            
            return data
            
        except Exception as e:
            print(f"❌ Erreur scan Waveshare: {e}")
            return {}
    
    def test_dio_module(self, ip: str = "192.168.1.205", unit: int = 1) -> Dict:
        """Test des E/S digitales sur le module 8 E/S"""
        payload = {
            "ip": ip,
            "port": 4196,
            "unit": unit,
            "transport": "rtu_over_tcp",
            "timeout_ms": 1000,
            "di_count": 8,  # 8 entrées digitales
            "coil_count": 8  # 8 sorties (bobines)
        }
        
        try:
            print(f"\n🔌 Test E/S digitales sur {ip} unité {unit}...")
            response = requests.post(f"{self.base_url}/dio", json=payload, timeout=10)
            data = response.json()
            
            if data.get('ok'):
                print(f"✅ E/S lues avec succès:")
                print(f"   - Entrées digitales: {data['di']}")
                print(f"   - Bobines (sorties): {data['coils']}")
            else:
                print(f"❌ Erreur E/S: {data.get('error')}")
            
            return data
            
        except Exception as e:
            print(f"❌ Erreur test E/S: {e}")
            return {}
    
    def test_tcp_connectivity(self) -> None:
        """Test de connectivité TCP vers tous les convertisseurs"""
        waveshare_ips = [
            "192.168.1.200", "192.168.1.201", "192.168.1.202", 
            "192.168.1.203", "192.168.1.204", "192.168.1.205"
        ]
        
        print(f"\n🌐 Test connectivité TCP...")
        for ip in waveshare_ips:
            try:
                payload = {"ip": ip, "port": 4196}
                response = requests.post(f"{self.base_url}/tcp-check", json=payload, timeout=5)
                data = response.json()
                status = "✅" if data.get('ok') else "❌"
                print(f"   {status} {ip}:4196")
            except Exception as e:
                print(f"   ❌ {ip}:4196 - Erreur: {e}")
    
    def generate_symfony_config(self, scan_results: Dict) -> str:
        """Génère une configuration pour l'interface Symfony"""
        if not scan_results or 'devices' not in scan_results:
            return "# Aucun résultat de scan disponible"
        
        config = [
            "# Configuration SCADA pour Symfony 7.3",
            "# Appareils Modbus détectés",
            "",
            "scada:",
            "  modbus_api_url: 'http://127.0.0.1:8889'",
            "  devices:"
        ]
        
        detected_devices = [d for d in scan_results['devices'] if d['detected']]
        
        for device in detected_devices:
            config.extend([
                f"    - name: '{device.get('vendor', 'Unknown')} {device.get('product', 'Device')}'",
                f"      ip: '{device['ip']}'",
                f"      unit: {device['unit']}",
                f"      port: 4196",
                f"      transport: 'rtu_over_tcp'",
                f"      notes: '{device.get('notes', '')}'",
                ""
            ])
        
        return "\n".join(config)

def main():
    print("🏭 Test SCADA - Convertisseurs Waveshare")
    print("=" * 60)
    
    tester = ScadaAPITester()
    
    # 1. Test de santé API
    if not tester.test_health():
        print("❌ API non disponible - Assurez-vous qu'elle tourne sur http://127.0.0.1:8889")
        return
    
    # 2. Test connectivité TCP
    tester.test_tcp_connectivity()
    
    # 3. Scan complet des appareils
    scan_results = tester.test_waveshare_scan()
    
    # 4. Test E/S sur le module dédié
    tester.test_dio_module()
    
    # 5. Génération config Symfony
    if scan_results:
        print(f"\n📝 Configuration pour Symfony:")
        print("-" * 40)
        symfony_config = tester.generate_symfony_config(scan_results)
        print(symfony_config)
        
        # Sauvegarde dans un fichier
        with open("symfony_scada_config.yaml", "w", encoding="utf-8") as f:
            f.write(symfony_config)
        print(f"\n💾 Configuration sauvée dans 'symfony_scada_config.yaml'")
    
    print(f"\n✨ Tests terminés")

if __name__ == "__main__":
    main()