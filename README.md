# 🔌 **SCADA Modbus API** - FastAPI Python

> **Microservice Python pour communication industrielle Modbus RTU/TCP**  
> Partie API du système de supervision SCADA

---

## 🎯 **Objectif**

Cette API FastAPI gère la communication avec les équipements industriels via le protocole Modbus :

- **🔌 Modbus RTU** : RS-485 via convertisseurs série/Ethernet
- **🌐 Modbus TCP** : Communication Ethernet directe  
- **🔄 RTU over TCP** : RS-485 tunnelé sur réseau Ethernet
- **📊 API REST** : Interface standardisée pour l'application web

## 🏗️ **Architecture**

```
📁 scada-modbus-api/
├── 🚀 modbus_api.py          # Point d'entrée FastAPI  
├── 📋 requirements.txt       # Dépendances Python
├── 🐍 .venv/                # Environnement virtuel
├── ⚙️ config.py             # Configuration (futur)
└── 📖 README.md             # Cette documentation
```

## 🔧 **Installation**

### 1️⃣ **Environnement Python**
```powershell
# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Installer les dépendances
pip install -r requirements.txt
```

### 2️⃣ **Dépendances principales**
- **FastAPI** : Framework web asynchrone
- **pymodbus** : Communication Modbus RTU/TCP
- **uvicorn** : Serveur ASGI haute performance
- **pydantic** : Validation et sérialisation des données

## 🚀 **Lancement**

```powershell
# Démarrage standard
python modbus_api.py

# Démarrage avec rechargement automatique  
uvicorn modbus_api:app --reload --host 127.0.0.1 --port 8889
```

**🌐 Accès** : http://127.0.0.1:8889

## 📡 **API Endpoints**

### **🩺 Health Check**
```http
GET /health
```
Vérification de l'état de l'API

### **🔍 Scan Network**
```http
GET /scan/{gateway_ip}:{port}
```
Scanner les appareils Modbus sur une passerelle

### **📖 Read Registers**
```http
POST /read
Content-Type: application/json

{
  "gateway": "192.168.1.200:4196",
  "unit_id": 1,
  "address": 40001,
  "count": 10,
  "register_type": "holding"
}
```

### **✏️ Write Register**
```http
POST /write
Content-Type: application/json

{
  "gateway": "192.168.1.200:4196", 
  "unit_id": 1,
  "address": 40001,
  "value": 1234,
  "register_type": "holding"
}
```

### **⚡ Digital I/O**
```http
POST /dio
Content-Type: application/json

{
  "gateway": "192.168.1.200:4196",
  "unit_id": 1, 
  "address": 1,
  "action": "read|write",
  "value": true
}
```

### **🔗 TCP Check**
```http
POST /tcp-check
Content-Type: application/json

{
  "host": "192.168.1.200",
  "port": 4196,
  "timeout": 5
}
```

## 🏭 **Infrastructure Modbus**

### **Convertisseurs Waveshare RTU/TCP**
```
📡 Réseau 192.168.1.x
├── 🔌 192.168.1.200:4196 ── RS-485 ── [Appareils 1-5]
├── 🔌 192.168.1.201:4196 ── RS-485 ── [Appareils 6-10]  
├── 🔌 192.168.1.202:4196 ── RS-485 ── [Appareils 11-15]
├── 🔌 192.168.1.203:4196 ── RS-485 ── [Appareils 16-20]
├── 🔌 192.168.1.204:4196 ── RS-485 ── [Appareils 21-25]
└── 🔌 192.168.1.205:4196 ── RS-485 ── [Appareils 26-30]
```

### **Configuration série**
- **Baud Rate** : 9600, 19200, 38400, 115200
- **Data Bits** : 8
- **Parity** : None, Even, Odd  
- **Stop Bits** : 1, 2
- **Flow Control** : None, RTS/CTS

## 🔧 **Intégration Symfony**

L'API est consommée par l'application Symfony via le service `ModbusApiService` :

```php
// scada01/src/Service/ModbusApiService.php
$response = $this->httpClient->request('POST', 
    'http://127.0.0.1:8889/read', [
    'json' => [
        'gateway' => '192.168.1.200:4196',
        'unit_id' => 1,
        'address' => 40001,
        'count' => 1
    ]
]);
```

## 🧪 **Tests et développement**

### **Tests manuels**
```powershell
# Test health check
curl http://127.0.0.1:8889/health

# Test lecture registre
curl -X POST http://127.0.0.1:8889/read \
  -H "Content-Type: application/json" \
  -d "{\"gateway\":\"192.168.1.200:4196\",\"unit_id\":1,\"address\":40001,\"count\":1}"
```

### **Documentation interactive**
- **Swagger UI** : http://127.0.0.1:8889/docs
- **ReDoc** : http://127.0.0.1:8889/redoc

## 📊 **Monitoring et logs**

```powershell
# Logs en temps réel avec niveau debug
uvicorn modbus_api:app --log-level debug

# Monitoring des requêtes
tail -f api.log
```

## 🔮 **Évolutions prévues**

### **Phase 1** 🚧
- [ ] Configuration dynamique via fichier YAML
- [ ] Mise en cache Redis pour performances
- [ ] Authentification JWT avec l'interface web
- [ ] Logs structurés (JSON) pour monitoring

### **Phase 2** 📋  
- [ ] Support Modbus ASCII et RTU
- [ ] WebSockets pour notifications temps réel
- [ ] Clustering et load balancing
- [ ] Historisation des échanges Modbus

## 🐳 **Containerisation**

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8889
CMD ["uvicorn", "modbus_api:app", "--host", "0.0.0.0", "--port", "8889"]
```

## 📞 **Support**

- **🐛 Issues** : https://github.com/GuillaumeC31/scada-modbus-api/issues
- **📖 Documentation Modbus** : https://pymodbus.readthedocs.io/
- **📧 Contact** : guillaume.couget@example.com

---

> **⚡ Performance** : API optimisée pour l'industrie avec temps de réponse < 100ms