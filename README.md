# 🏭 **Supervision SCADA Industrielle**

> **Système de supervision industrielle (SCADA) modulaire et multi-marques**  
> Architecture microservices : **Symfony 7.3** (Interface Web) + **FastAPI Python** (API Modbus)

---

## 🎯 **Vue d'ensemble du projet**

Ce projet implémente une solution SCADA complète pour l'industrie 4.0, avec une architecture moderne séparant les responsabilités :

- **🌐 Interface Web** : Application Symfony pour l'IHM utilisateur  
- **🔌 API Modbus** : Microservice Python pour la communication industrielle  
- **🗄️ Base de données** : MySQL avec Doctrine ORM pour la persistance  
- **🛡️ Sécurité** : Authentification hiérarchisée avec 5 niveaux d'accès  

## 📁 **Structure du projet**

```
📁 20_PC_SUPERVISION/
├── 📁 scada01/                    # 🌐 Interface Web Symfony 7.3
│   ├── src/Controller/            # Contrôleurs par niveau d'accès
│   ├── src/Entity/                # Entités métier (Device, Gateway, etc.)
│   ├── templates/                 # Interfaces Twig (operate, tech, admin)
│   ├── config/                    # Configuration Symfony
│   └── README.md                  # Documentation spécifique Symfony
├── 📁 scada-modbus-api/          # 🔌 API Modbus Python FastAPI
│   ├── modbus_api.py             # Point d'entrée FastAPI
│   ├── requirements.txt          # Dépendances Python
│   └── .venv/                    # Environnement virtuel Python
├── 📁 .vscode/                   # Configuration VS Code
├── 🐳 docker-compose.yml         # Orchestration des services (futur)
└── 📋 README.md                  # Cette documentation
```

## 🧩 **Niveaux d'accès utilisateur**

| Niveau | Rôle Symfony         | Email de test             | Mot de passe      | Accès principal           |
|--------|----------------------|---------------------------|-------------------|---------------------------|
| **N0** | `PUBLIC_ACCESS`      | ------------------------- | ----------------- | Page de connexion         |
| **N1** | `ROLE_VIEWER`        | `operator@example.com`    | `Operator123!`    | Supervision, Start/Stop   |
| **N2** | `ROLE_TECH`          | `tech@example.com`        | `Tech123!`        | Configuration technique   |
| **N3** | `ROLE_ADMIN`         | `admin@example.com`       | `Admin123!`       | Gestion complète          |
| **N4** | `ROLE_SUPER_ADMIN`   | `super@example.com`       | `Super123!`       | Accès système complet     |

## 🚀 **Démarrage rapide**

### 1️⃣ **Pré-requis**
- **PHP 8.4+** avec extensions (curl, pdo_mysql, intl)
- **Python 3.13+** avec pip
- **MySQL 8.4+** (Laragon V8.3 recommandé)
- **Composer** pour PHP
- **Node.js** (optionnel, pour les assets)

### 2️⃣ **Installation**

```powershell
# Cloner le projet
git clone https://github.com/GuillaumeC31/scada01.git
cd 20_PC_SUPERVISION

# Installation Symfony
cd scada01
composer install
php bin/console doctrine:database:create
php bin/console doctrine:migrations:migrate
php bin/console doctrine:fixtures:load

# Installation API Python
cd ../scada-modbus-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3️⃣ **Lancement des services**

```powershell
# Terminal 1 : API Modbus Python (Port 8889)
cd scada-modbus-api
.venv\Scripts\activate
python modbus_api.py

# Terminal 2 : Interface Web Symfony (Port 8000)
cd scada01
php -S localhost:8000 -t public
```

### 4️⃣ **Accès aux interfaces**

- **🌐 Interface Web** : http://localhost:8000  
- **🔌 API Documentation** : http://localhost:8889/docs  
- **💊 Health Check API** : http://localhost:8889/health  

## 🔧 **Architecture technique**

### **Microservices**

| Service | Technologie | Port | Responsabilité |
|---------|-------------|------|----------------|
| **Web Interface** | Symfony 7.3 | 8000 | IHM, authentification, CRUD |
| **Modbus API** | FastAPI Python | 8889 | Communication Modbus RTU/TCP |
| **Database** | MySQL 8.4 | 3306 | Persistance des données |

### **Entités métier**

```mermaid
erDiagram
    User ||--o{ Device : manages
    Brand ||--o{ Model : has
    Model ||--o{ Device : defines
    Model ||--o{ RegisterMap : contains
    Gateway ||--o{ Device : connects
    
    User {
        string email
        string password
        array roles
    }
    
    Device {
        string name
        int unitId
        string location
        boolean isActive
    }
    
    Gateway {
        string name
        string host
        int port
        string type
    }
```

## 🛡️ **Sécurité et authentification**

### **Hiérarchie des rôles**
```yaml
role_hierarchy:
  ROLE_TECH:        [ROLE_VIEWER]
  ROLE_ADMIN:       [ROLE_TECH, ROLE_VIEWER]  
  ROLE_SUPER_ADMIN: [ROLE_ADMIN, ROLE_TECH, ROLE_VIEWER]
```

### **Contrôle d'accès**
- **Voters Symfony** : `DeviceVoter`, `EntityManageVoter`
- **Garde-fous** : Protection SUPER_ADMIN, auto-suppression interdite
- **Audit** : Traçabilité des actions critiques

## 🔌 **Communication Modbus**

### **Protocoles supportés**
- **Modbus RTU** : RS-485 via convertisseurs Waveshare
- **Modbus TCP** : Ethernet direct
- **RTU over TCP** : RS-485 tunnelé sur Ethernet

### **Infrastructure Waveshare**
```
📡 Réseau 192.168.1.x
├── 192.168.1.200:4196 (Convertisseur 1)
├── 192.168.1.201:4196 (Convertisseur 2)  
├── 192.168.1.202:4196 (Convertisseur 3)
├── 192.168.1.203:4196 (Convertisseur 4)
├── 192.168.1.204:4196 (Convertisseur 5)
└── 192.168.1.205:4196 (Convertisseur 6)
```

## 📊 **Fonctionnalités par niveau**

### **👀 N1 - Opérateur (ROLE_VIEWER)**
- ✅ Visualisation temps réel des appareils
- ✅ Commandes Start/Stop/Programme
- ✅ Tableau de bord de supervision
- ✅ Lecture des valeurs et statuts

### **🔧 N2 - Technicien (ROLE_TECH)**
- ✅ Configuration des appareils
- ✅ Calibration des capteurs
- ✅ Diagnostics réseau et appareils
- ✅ Tests de connectivité
- ✅ Lecture/écriture des registres

### **⚙️ N3 - Administrateur (ROLE_ADMIN)**
- ✅ Gestion CRUD complète
- ✅ Configuration des passerelles
- ✅ Gestion des utilisateurs
- ✅ Paramétrage des modèles d'appareils
- ✅ Administration du système

### **🔑 N4 - Super Admin (ROLE_SUPER_ADMIN)**
- ✅ Accès complet au système
- ✅ Maintenance et développement
- ✅ Configuration avancée
- ✅ Outils de débogage

## 🚀 **Développement et contribution**

### **Environnement de développement**
```powershell
# Tests Symfony
cd scada01
php bin/phpunit

# Tests API Python  
cd scada-modbus-api
python -m pytest

# Linter et formatage
composer run-script fix-cs
black modbus_api.py
```

### **Structure des commits**
```
feat(web): ajout interface diagnostics technicien
fix(api): correction timeout connexion Modbus  
docs(readme): mise à jour architecture microservices
```

## 🔮 **Roadmap et évolutions**

### **Phase 1 - Fondations** ✅
- [x] Architecture microservices
- [x] Authentification multi-niveaux
- [x] Communication Modbus RTU/TCP
- [x] Interfaces de base

### **Phase 2 - Enrichissement** 🚧
- [ ] Historisation InfluxDB + Grafana
- [ ] Notifications temps réel (WebSockets)
- [ ] API REST complète avec JWT
- [ ] Containerisation Docker

### **Phase 3 - Production** 📋
- [ ] Clustering et haute disponibilité
- [ ] Monitoring avancé (Prometheus)
- [ ] Backup automatisé
- [ ] Documentation API complète

## 📞 **Support et documentation**

- **📖 Documentation Symfony** : `scada01/README.md`
- **🔌 Documentation API** : http://localhost:8889/docs
- **🐛 Issues GitHub** : https://github.com/GuillaumeC31/scada01/issues
- **📧 Contact** : guillaume.couget@example.com

## 📄 **Licence**

```
Projet interne SCADA — © Guillaume C.
Structure et code distribués à usage professionnel et formateur.
```

---

> **💡 Conseil** : Pour une expérience optimale, utilisez **VS Code** avec les extensions Symfony, Python et Docker.