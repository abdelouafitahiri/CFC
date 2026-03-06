# Centre de Formation Continue (CFC) — Application Web Python/Flask

## Architecture Technique

| Composant            | Technologie                                 |
|----------------------|---------------------------------------------|
| **Backend**          | Python 3.11+ / Flask 3.x                    |
| **ORM**              | SQLAlchemy 2.x + Flask-SQLAlchemy           |
| **Migration BDD**    | Flask-Migrate (Alembic)                     |
| **Frontend**         | Jinja2 + Bootstrap 5 + Bootstrap Icons      |
| **Base de données**  | PostgreSQL (prod) / SQLite (dev)            |
| **Authentification** | Flask-Login + Flask-Bcrypt (hash BCrypt)    |
| **Autorisation**     | RBAC (Role-Based Access Control) – décorateurs personnalisés |
| **Planification**    | Flask-APScheduler (Cron Jobs)               |
| **Notifications**    | Flask-Mail + notifications système en BDD   |
| **CSRF**             | Flask-WTF (CSRFProtect)                     |

---

## Structure du projet

```
src/
├── run.py                          # Point d'entrée (flask run)
├── config.py                       # Configuration (dev/prod/test)
├── requirements.txt                # Dépendances Python
├── .env.example                    # Variables d'environnement
│
├── app/
│   ├── __init__.py                 # Factory create_app()
│   ├── extensions.py               # Extensions Flask partagées
│   ├── decorators.py               # Décorateurs RBAC
│   ├── commands.py                 # Commandes CLI (init-db, seed)
│   ├── scheduler.py                # Tâches planifiées (fermeture auto)
│   │
│   ├── models/                     # Modèles SQLAlchemy (Entités)
│   │   ├── __init__.py
│   │   ├── enums.py                # RoleType, EtatFormation, EtatInscription, TypeNotification
│   │   ├── utilisateur.py          # Utilisateur (UserMixin)
│   │   ├── role.py                 # Role + table role_permission
│   │   ├── permission.py           # Permission
│   │   ├── etablissement.py        # Établissement
│   │   ├── formation.py            # Formation + table formation_coordinateur
│   │   ├── periode_inscription.py  # PériodeInscription
│   │   ├── inscription.py          # Inscription (cycle de vie complet)
│   │   ├── document.py             # Document (pièces jointes)
│   │   ├── notification.py         # Notification
│   │   ├── annee_universitaire.py  # AnnéeUniversitaire
│   │   └── configuration.py        # Configuration (paramètres globaux)
│   │
│   ├── services/                   # Couche métier (logique)
│   │   ├── __init__.py
│   │   ├── utilisateur_service.py  # Gestion comptes, authentification
│   │   ├── formation_service.py    # Gestion formations, catalogue
│   │   ├── inscription_service.py  # Pré-inscription, soumission, validation
│   │   ├── notification_service.py # Notifications système + email
│   │   ├── etablissement_service.py# Gestion établissements
│   │   └── document_service.py     # Upload, suppression de fichiers
│   │
│   ├── routes/                     # Routes (Blueprints Flask)
│   │   ├── __init__.py
│   │   ├── auth.py                 # Connexion, inscription, déconnexion
│   │   ├── main.py                 # Accueil, catalogue public
│   │   ├── admin.py                # Super Admin + Admin Établissement
│   │   ├── formation.py            # Routes publiques formations
│   │   ├── inscription.py          # Détail inscription
│   │   ├── candidat.py             # Espace candidat (dossier, pré-inscription)
│   │   ├── coordinateur.py         # Coordinateur (ouvrir/fermer inscriptions)
│   │   └── notification.py         # Notifications utilisateur
│   │
│   ├── templates/                  # Templates Jinja2
│   │   ├── base.html               # Layout principal (navbar, footer)
│   │   ├── auth/                   # login.html, inscription.html
│   │   ├── main/                   # index.html, catalogue.html, detail_formation.html
│   │   ├── admin/                  # dashboard, établissements, formations, validation
│   │   ├── coordinateur/           # dashboard, ouvrir_inscriptions
│   │   ├── candidat/               # dashboard, dossier
│   │   ├── notifications/          # liste.html
│   │   ├── formations/             # liste.html, detail.html
│   │   ├── inscriptions/           # detail.html
│   │   └── errors/                 # 403.html, 404.html
│   │
│   └── static/                     # Fichiers statiques
│       └── css/style.css
│
└── uploads/                        # Dossier des fichiers uploadés
```

---

## Installation & Lancement

### 1. Prérequis
- Python 3.11+
- pip

### 2. Installation

```bash
cd CFC-Application/src

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate          # Linux/Mac
# ou : venv\Scripts\activate      # Windows

# Installer les dépendances
pip install -r requirements.txt

# Copier la configuration
cp .env.example .env
# Éditer .env avec vos paramètres
```

### 3. Initialisation de la base de données

```bash
# Créer les tables
flask init-db

# Insérer les données initiales (rôles, permissions, super admin)
flask seed
```

### 4. Lancement

```bash
flask run
# ou :
python run.py
```

L'application sera accessible sur **http://localhost:5000**.

### 5. Compte Super Admin par défaut
- **Email** : `admin@cfc.usms.ac.ma`
- **Mot de passe** : `admin123`

> Changez ce mot de passe en production !

---

## RBAC — Contrôle d'accès par rôle

| Rôle                   | Permissions principales                                           |
|------------------------|-------------------------------------------------------------------|
| **SUPER_ADMIN**        | Tout : établissements, utilisateurs, formations, config, reporting |
| **ADMIN_ETABLISSEMENT**| Formations (CRUD, publier, archiver), valider/refuser inscriptions |
| **COORDINATEUR**       | Ouvrir/fermer inscriptions, voir les inscriptions de ses formations |
| **CANDIDAT**           | Consulter catalogue, pré-inscription, soumettre dossier, confirmer |

---

## Scénarios implémentés

| # | Scénario                                           | Route principale                    |
|---|---------------------------------------------------|-------------------------------------|
| A | Coordinateur ouvre les inscriptions                | `POST /coordinateur/formations/<id>/ouvrir-inscriptions` |
| B | Candidat se pré-inscrit + soumet dossier           | `POST /candidat/preinscrire/<id>` + `POST /candidat/inscriptions/<id>/dossier` |
| C | Admin valide/refuse une inscription                | `POST /admin/etablissement/inscriptions/<id>/valider` |
| D | Fermeture automatique (cron minuit)                | `scheduler.py` — `fermeture_auto_inscriptions` |

---

## Cycle de vie

### Formation
```
BROUILLON → PUBLIEE → ARCHIVEE
    ↑           ↓ (si 0 inscriptions)
    ←───────────┘
```

### Inscription
```
PRE_INSCRIPTION → DOSSIER_SOUMIS → EN_COURS_VALIDATION → ACCEPTEE → INSCRIT
                                                        → REFUSEE
PRE_INSCRIPTION → REFUSEE (fermeture auto)
```

---

## Correspondance avec les diagrammes UML

Ce code implémente fidèlement les modèles UML du dossier `modelisation/` :
- **02-class-diagram.puml** → `app/models/`
- **03a-sequence** (Scénario A) → `app/routes/coordinateur.py`
- **03b-sequence** (Scénario B) → `app/routes/candidat.py`
- **03c-sequence** (Scénario C) → `app/routes/admin.py`
- **03d-sequence** (Scénario D) → `app/scheduler.py`
- **04a/04b-state** → Transitions dans `app/models/inscription.py` et `formation.py`
- **05-activity** → Parcours dans `app/routes/candidat.py`
