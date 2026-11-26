# 🎓 DOSSIER DE SOUTENANCE & EXPLICATION DÉTAILLÉE
## MINI-PROJET DEVOPS 2026-2027 — DSI3 (H. HADDAJI)
### Sujet : Développement, conteneurisation et déploiement d'une application web avec Docker et GitHub Actions

---

## 📌 RÉPONSE DIRECTE AU "NB" FONDAMENTAL DU SUJET

> **Règle d'or de l'enseignant :** *"Vous n'êtes pas notés uniquement sur le résultat final. Il faut aussi que vous sachiez expliquer le rôle de chaque étape, notamment la différence entre la construction, la publication et le déploiement d'une image Docker."*

Voici le tableau comparatif et les explications exactes à fournir oralement :

| Critère | 1. Construction (`Build`) | 2. Publication (`Push`) | 3. Déploiement (`Deploy`) |
|---|---|---|---|
| **Commande clé** | `docker build -t gestion-incidents:latest .` | `docker push ghcr.io/<user>/gestion-incidents:latest` | `docker compose -f compose.deploy.yaml up -d` |
| **Où ça se passe ?** | Sur la machine locale ou dans le runner GitHub Actions (CI) | Entre le runner CI et le registre GitHub Packages (GHCR) | Sur le serveur de production ou la machine cible |
| **Entrée** | Code source (`app/`), `requirements.txt`, `Dockerfile` | L'image binaire construite et taguée | Le fichier `compose.deploy.yaml` et l'image depuis GHCR |
| **Sortie** | Une image Docker binaire locale (couches immuables) | Un package public ou privé disponible sur le web | Un conteneur vivant qui répond sur le port 5000 |
| **Analogie industrielle** | Fabriquer une voiture à l'usine | Livrer la voiture chez le concessionnaire | Conduire la voiture sur la route avec les passagers |

### 🔍 Pourquoi ces 3 étapes doivent rester strictement séparées ?
1. **La machine de production ne doit JAMAIS reconstruire l'image :**  
   Si on fait un `docker build` sur le serveur de prod, on dépend de la connexion internet du serveur, des outils de compilation, et on risque d'obtenir une image différente de celle testée en CI.
2. **Immuabilité (principe DevOps) :**  
   L'image testée à 100% lors du job `test` est **exactement** celle qui est stockée sur GHCR avec son tag SHA (`github.sha`), puis tirée (`docker pull`) en production.

---

## 🗺️ VUE D'ENSEMBLE DES 7 MISSIONS DU SUJET

```
Mission 1 : Code Web Flask + SQLite
    │
    ▼
Mission 2 : Gestion Git (branches, commit, merge dans main)
    │
    ▼ (git push / Pull Request)
Mission 5 : CI GitHub Actions (.github/workflows/ci.yml)
    │       ├── 1. Checkout
    │       ├── 2. Setup Python & Dépendances
    │       ├── 3. Tests Pytest (43/43 passés)
    │       ├── 4. Validation compose config
    │       └── 5. Build Docker Image (validation)
    │
    ▼ (uniquement si tests réussis sur main)
Mission 6 : CD GitHub Actions (.github/workflows/cd.yml)
    │       ├── Connexion GHCR avec GITHUB_TOKEN
    │       └── Push Image : `latest` + `sha-<commit>`
    │
    ▼ (sur la machine de déploiement)
Mission 7 : Déploiement de l'application
            ├── `docker compose -f compose.deploy.yaml pull`
            └── `docker compose -f compose.deploy.yaml up -d`
```

---

## 📝 EXPLICATION MISSION PAR MISSION

### Mission 1 – Développement de l'application web
* **Objectif :** Créer une application de gestion des incidents pour l'établissement scolaire.
* **Attributs obligatoires présents dans le code (`app/models.py`) :**
  - `id` : Numéro unique automatique.
  - `title` : Titre de l'incident.
  - `description` : Détail de la panne.
  - `service` : Lieu ou service concerné (salle, laboratoire, réseau...).
  - `priority` : Faible (`low`), Moyenne (`medium`), Élevée (`high`), Critique (`critical`).
  - `status` : Nouveau/Ouvert (`open`), En cours (`in_progress`), Résolu (`resolved`), Fermé (`closed`).
  - `reported_by` : Nom de l'étudiant ou enseignant.
* **Fonctionnalités réelles opérationnelles (`app/routes.py`) :**
  1. Ajouter un incident (`GET/POST /incidents/new`) avec validation.
  2. Afficher la liste (`GET /incidents`) avec barre de recherche et filtres de statut/priorité.
  3. Consulter les détails (`GET /incidents/<id>`).
  4. Modifier le statut et les données (`GET/POST /incidents/<id>/edit`).
  5. Supprimer un incident (`POST /incidents/<id>/delete`) avec modale de confirmation.
  6. Tableau de bord (`GET /`) avec statistiques globales.

### Mission 2 – Gestion du projet avec Git & GitHub
* **Initialisation et branches :**
  - Branche principale : `main`.
  - Branche de travail requise : `feature/gestion-incidents`.
  - Fusion effectuée avec traçabilité dans l'historique Git (`git log`).
* **Fichiers de gouvernance :**
  - `.gitignore` complet excluant `.env`, `__pycache__/`, `*.db`, `venv/`.
  - `README.md` détaillé avec architecture et commandes.

### Mission 3 – Conteneurisation avec Docker
* **Fichier `Dockerfile` multi-stage :**
  - **Stage 1 (Builder) :** installe les packages sans alourdir l'image finale.
  - **Stage 2 (Runtime) :** `python:3.11-slim`, création d'un utilisateur non-root `appuser` (bonne pratique de sécurité), exposition du port 5000.
  - Serveur WSGI : **Gunicorn** au lieu du serveur de développement Flask.
  - `HEALTHCHECK` configuré sur `/health`.

### Mission 4 – Orchestration avec Docker Compose
* **Fichier `compose.yaml` (et `docker-compose.yml`) :**
  - Service `web` mappé sur `5000:5000`.
  - Politique de redémarrage `restart: unless-stopped`.
  - Volume nommé persistant `db_data:/home/appuser/app/data` : la base SQLite ne disparaît pas lors d'un `docker compose down`.

### Mission 5 – Intégration Continue (CI) avec GitHub Actions
* **Fichier `.github/workflows/ci.yml` :**
  - Déclencheurs : `push` et `pull_request` sur `main` et `develop`.
  - Matrice de test sur Python 3.11 et 3.12.
  - Exécution de **43 tests Pytest** couvrant modèle, routes web, et API REST.
  - Validation Docker Compose (`docker compose config -q`).
  - Construction test de l'image Docker.
* **Expérimentation obligatoire (erreur & correction) :**
  - Pour montrer l'échec en TP : changer dans `app/routes.py` la réponse de `/health` de `200` à `500`. Pousser sur GitHub -> le test échoue -> le pipeline devient rouge.
  - Remettre `200` et repousser -> le pipeline redevient vert.

### Mission 6 – Publication dans GHCR (CD)
* **Fichier `.github/workflows/cd.yml` :**
  - Nécessite la réussite préalable des tests (`needs: test`).
  - Utilise `GITHUB_TOKEN` avec permission `packages: write`.
  - Génère au minimum deux tags indispensables :
    1. `:latest` (version courante).
    2. `:${{ github.sha }}` (empreinte exacte du commit pour la traçabilité).

### Mission 7 – Déploiement avec `compose.deploy.yaml`
* **Fichier `compose.deploy.yaml` :**
  - Ne contient aucune directive `build: .`.
  - Télécharge directement l'image préconstruite : `image: ghcr.io/<utilisateur>/gestion-incidents:latest`.
  - Procédure de mise à jour en production :
    ```bash
    docker compose -f compose.deploy.yaml pull
    docker compose -f compose.deploy.yaml up -d
    ```

---

## 💡 RÉPONSES AUX 10 QUESTIONS DE SYNTHÈSE (Section 6 du PDF)

1. **Différence entre Git et GitHub ?**  
   *Git* est l'outil logiciel en ligne de commande de gestion de versions local. *GitHub* est une plateforme cloud d'hébergement de dépôts Git avec des fonctionnalités collaboratives (Pull Requests, CI/CD Actions, registre Packages).

2. **Rôle d'un Dockerfile ?**  
   C'est la "recette de fabrication" contenant l'ensemble des instructions séquentielles permettant d'assembler une image Docker autonome (OS de base, dépendances, code, ports, commande de démarrage).

3. **Différence entre image et conteneur ?**  
   Une *image* est un modèle statique, figé et en lecture seule (la classe). Un *conteneur* est une instance vivante et isolée en cours d'exécution de cette image (l'objet).

4. **Intérêt de Docker Compose ?**  
   Permet de décrire en Infrastructure-as-Code (IaC) et de piloter en une seule commande (`docker compose up / down`) l'ensemble des services, réseaux, variables et volumes d'une application multi-conteneurs.

5. **Quel événement déclenche le workflow CI ?**  
   Un événement `push` ou une `pull_request` ciblant la branche `main` (ou `develop`).

6. **Pourquoi les tests doivent réussir avant la publication de l'image ?**  
   Pour garantir le principe de "Fail Fast" et empêcher qu'une version défaillante ou contenant des régressions ne soit distribuée dans le registre et déployée en production.

7. **Quel est le rôle de GHCR ?**  
   GitHub Container Registry sert de registre centralisé de stockage et de distribution d'images Docker prêtes à l'emploi, sécurisé et directement lié au dépôt GitHub.

8. **Pourquoi utiliser un tag correspondant au SHA du commit ?**  
   Le tag `:latest` est mutable (il change à chaque build). Le tag `:${{ github.sha }}` garantit une traçabilité absolue et permet d'effectuer un rollback immédiat vers la version exacte d'un commit précis en cas d'incident.

9. **Différence entre `docker build` et `docker pull` ?**  
   `docker build` compile et assemble localement une image à partir du code source et du Dockerfile. `docker pull` télécharge une image déjà construite depuis un registre distant sans avoir besoin du code source.

10. **Étapes nécessaires pour déployer automatiquement sur un serveur distant ?**  
    Dans le pipeline CD :
    - Configurer une clé SSH privée dans les **GitHub Secrets** (`SSH_PRIVATE_KEY`, `SERVER_HOST`).
    - Établir une connexion sécurisée vers le serveur distant (via une action SSH).
    - Copier le fichier `compose.deploy.yaml`.
    - Exécuter à distance : `docker compose -f compose.deploy.yaml pull && docker compose -f compose.deploy.yaml up -d`.
