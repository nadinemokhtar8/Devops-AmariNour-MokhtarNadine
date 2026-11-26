# 🛡️ Gestionnaire d'Incidents IT

Application web de gestion des incidents informatiques, développée dans le cadre du **Mini-Projet DevOps 2026**.

---

## 📋 Description

Cette application permet aux équipes IT de **créer, consulter, modifier et supprimer** des incidents informatiques. Elle intègre une interface web moderne, une API REST, une base de données persistante, des tests automatisés, une conteneurisation Docker et un pipeline CI/CD GitHub Actions.

---

## 🎯 Objectifs du projet

- Développer une application web fonctionnelle de gestion d'incidents IT
- Mettre en pratique les principes DevOps : intégration continue, livraison continue, conteneurisation
- Automatiser les tests, la construction et le déploiement de l'application

---

## 🧰 Technologies utilisées

| Couche | Technologie | Justification |
|---|---|---|
| Backend | **Python Flask 3.0** | Léger, rapide, idéal pour une API REST universitaire |
| Base de données | **SQLite + SQLAlchemy 2.0** | Zéro configuration, persistance fichier, parfait pour les projets d'apprentissage |
| Frontend | **HTML5 + Bootstrap 5 + JS** | Interface responsive sans framework complexe |
| Tests | **Pytest + pytest-cov** | Standard Python, très lisible |
| Serveur WSGI | **Gunicorn** | Serveur de production pour Flask |
| Conteneurisation | **Docker** (multi-stage) | Image légère et sécurisée |
| Orchestration | **Docker Compose** | Simplicité pour le déploiement local |
| CI | **GitHub Actions** | Gratuit, natif GitHub, facile à comprendre |
| CD | **GitHub Actions + GHCR** | Publication automatique des images Docker |
| VCS | **Git + GitHub** | Standard industrie |

---

## 🏗️ Architecture

```
Client (Navigateur)
        │  HTTP
        ▼
┌─────────────────────────────────┐
│   Flask Application (Gunicorn)  │
│  ┌─────────┐  ┌──────────────┐ │
│  │  Routes │  │  API REST    │ │
│  │  (HTML) │  │  (/api/...)  │ │
│  └────┬────┘  └──────┬───────┘ │
│       └──────┬────────┘        │
│         ┌────▼────┐            │
│         │ Models  │            │
│         │ (ORM)   │            │
│         └────┬────┘            │
└──────────────┼──────────────── ┘
               │ SQLAlchemy
         ┌─────▼──────┐
         │   SQLite   │
         │  (fichier) │
         └────────────┘
```

---

## 📁 Structure du projet

```
incident-manager/
│
├── app/                        # Code source de l'application
│   ├── __init__.py             # Application factory (create_app)
│   ├── models.py               # Modèle Incident (SQLAlchemy)
│   ├── routes.py               # Routes web + API REST
│   ├── static/
│   │   ├── css/style.css       # Styles personnalisés
│   │   └── js/app.js           # JavaScript (validation, modales)
│   └── templates/
│       ├── base.html           # Template de base (navbar, footer)
│       ├── index.html          # Tableau de bord
│       ├── list.html           # Liste des incidents
│       ├── form.html           # Formulaire création/édition
│       ├── detail.html         # Détail d'un incident
│       └── partials/
│           ├── priority_badge.html
│           └── status_badge.html
│
├── tests/                      # Tests automatisés
│   ├── conftest.py             # Fixtures partagées (Pytest)
│   ├── test_models.py          # Tests unitaires du modèle
│   ├── test_routes.py          # Tests d'intégration des routes HTML
│   └── test_api.py             # Tests d'intégration de l'API REST
│
├── .github/
│   └── workflows/
│       ├── ci.yml              # Workflow CI (tests + build)
│       └── cd.yml              # Workflow CD (publication GHCR)
│
├── Dockerfile                  # Image Docker multi-stage
├── docker-compose.yml          # Orchestration Docker Compose
├── run.py                      # Point d'entrée de l'application
├── requirements.txt            # Dépendances de production
├── requirements-dev.txt        # Dépendances de test
├── pytest.ini                  # Configuration Pytest
├── .gitignore                  # Fichiers ignorés par Git
├── .env.example                # Variables d'environnement (exemple)
└── README.md                   # Ce fichier
```

---

## ⚙️ Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key-...` | Clé secrète Flask (obligatoire en prod) |
| `DATABASE_URL` | `sqlite:///incidents.db` | URL de connexion à la base de données |
| `FLASK_ENV` | `production` | Environnement Flask |
| `FLASK_DEBUG` | `0` | Mode debug (0 = désactivé) |

Copiez `.env.example` en `.env` et adaptez les valeurs avant le déploiement.

---

## 🚀 Installation et lancement local (sans Docker)

### Prérequis
- Python 3.11+
- pip

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/<votre-username>/incident-manager.git
cd incident-manager

# 2. Créer un environnement virtuel
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate # Linux/macOS

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
python run.py
```

Ouvrez votre navigateur sur [http://localhost:5000](http://localhost:5000)

---

## 🧪 Lancer les tests

```bash
# Installer les dépendances de test
pip install -r requirements-dev.txt

# Lancer tous les tests
pytest

# Avec rapport de couverture
pytest --cov=app --cov-report=term-missing

# Tests en mode verbeux
pytest -v
```

**Résultat attendu : 43 tests passés ✅**

---

## 🐳 Docker

### Construire l'image

```bash
docker build -t incident-manager:latest .
```

### Lancer le conteneur

```bash
docker run -p 5000:5000 \
  -e SECRET_KEY=mon-secret-fort \
  -v incident_data:/home/appuser/app/data \
  incident-manager:latest
```

Ouvrez [http://localhost:5000](http://localhost:5000)

### Vérifier la santé du conteneur

```bash
docker ps                                # État du conteneur
curl http://localhost:5000/health        # Réponse JSON {"status": "ok"}
```

---

## 🐙 Docker Compose

### Lancer avec Compose

```bash
# Démarrer les services en arrière-plan
docker compose up -d

# Voir les logs
docker compose logs -f

# Arrêter les services
docker compose down

# Arrêter ET supprimer les volumes (réinitialise la BDD)
docker compose down -v
```

### Variables personnalisables

```bash
SECRET_KEY=mon-secret docker compose up -d
```

---

## 🔄 CI/CD avec GitHub Actions

### Workflow CI (`.github/workflows/ci.yml`)

Déclenché à chaque **push** ou **pull request** sur `main` / `develop`.

**Étapes :**
1. Checkout du code
2. Installation de Python (3.11 et 3.12 en matrice)
3. Installation des dépendances
4. Exécution des tests avec couverture
5. Construction de l'image Docker (validation du Dockerfile)

### Workflow CD (`.github/workflows/cd.yml`)

Déclenché à chaque **push sur `main`** ou création d'un **tag `v*.*.*`**.

**Étapes :**
1. Checkout du code
2. Authentification à GitHub Container Registry (GHCR)
3. Génération des métadonnées Docker (tags automatiques)
4. Construction et publication de l'image sur `ghcr.io`

### Configuration requise (GitHub)

Aucun secret manuel n'est nécessaire : le workflow CD utilise le `GITHUB_TOKEN` automatique.

Pour activer GHCR :
1. Allez dans `Settings > Packages` sur GitHub
2. Assurez-vous que les packages sont activés pour votre organisation/compte

---

## 🌐 API REST

| Méthode | Endpoint | Description |
|---|---|---|
| `GET` | `/api/incidents` | Liste tous les incidents |
| `POST` | `/api/incidents` | Crée un nouvel incident |
| `GET` | `/api/incidents/<id>` | Récupère un incident |
| `PUT` | `/api/incidents/<id>` | Met à jour un incident |
| `DELETE` | `/api/incidents/<id>` | Supprime un incident |
| `GET` | `/health` | Vérification de santé |

**Exemple de création via curl :**
```bash
curl -X POST http://localhost:5000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Panne réseau",
    "description": "Le commutateur principal est hors service.",
    "service": "Réseau",
    "reported_by": "Alice Martin",
    "priority": "critical"
  }'
```

---

## 📊 Modèle de données : Incident

| Champ | Type | Description | Valeurs possibles |
|---|---|---|---|
| `id` | Integer | Identifiant unique (auto) | — |
| `title` | String(200) | Titre de l'incident | — |
| `description` | Text | Description détaillée | — |
| `service` | String(100) | Service/système affecté | — |
| `priority` | String | Priorité | `low`, `medium`, `high`, `critical` |
| `status` | String | Statut | `open`, `in_progress`, `resolved`, `closed` |
| `reported_by` | String(100) | Nom du rapporteur | — |
| `created_at` | DateTime | Date de création (auto) | — |
| `updated_at` | DateTime | Date de modification (auto) | — |

---

## 👥 Répartition du travail (Binôme)

| Tâche | Membre 1 | Membre 2 |
|---|---|---|
| **TP1** – Git, GitHub, structure du projet | ✅ | — |
| **Atelier 2** – Dockerfile, conteneurisation | ✅ | — |
| **Atelier 3** – Docker Compose, volumes | — | ✅ |
| **Application** – Modèle, routes, templates | ✅ | ✅ |
| **API REST** – Endpoints JSON | ✅ | — |
| **Tests** – test_models, test_api | ✅ | — |
| **Tests** – test_routes, conftest | — | ✅ |
| **Atelier 4** – GitHub Actions CI | — | ✅ |
| **Atelier 5** – GitHub Actions CD, GHCR | — | ✅ |
| **Documentation** – README, schémas | ✅ | ✅ |

---

## ⚠️ Limitations connues

- La base de données SQLite ne supporte pas la concurrence élevée (adapté à un projet universitaire ; remplacer par PostgreSQL pour la production).
- L'authentification utilisateur n'est pas implémentée (tous les utilisateurs ont accès en lecture/écriture).
- Le déploiement vers GHCR nécessite un compte GitHub et un dépôt public ou privé avec packages activés.

---

## 🎓 Guide de démonstration

Pour la présentation à votre professeur :

```bash
# 1. Montrer la structure du projet
tree /F  # (Windows) ou find . -type f (Linux)

# 2. Lancer l'application
python run.py

# 3. Démontrer les fonctionnalités (navigateur sur http://localhost:5000)
#    - Tableau de bord avec statistiques
#    - Création d'un incident (priorité critique)
#    - Liste avec filtres et recherche
#    - Modification du statut
#    - Suppression avec confirmation

# 4. Montrer les tests
pytest -v

# 5. Construire l'image Docker
docker build -t incident-manager:latest .

# 6. Lancer avec Docker Compose
docker compose up -d
# Ouvrir http://localhost:5000

# 7. Montrer les workflows CI/CD (sur GitHub)
#    .github/workflows/ci.yml   → Tests automatiques
#    .github/workflows/cd.yml   → Publication GHCR
```

---

## 📄 Licence

Projet universitaire – Mini-Projet DevOps 2026
.