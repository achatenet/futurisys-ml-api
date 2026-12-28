# Futurisys — API de prédiction de l'attrition RH (POC)

## Présentation du projet

Ce projet met en production le modèle de classification binaire issu du Projet 4 (cas **TechNova Partners**) via une API REST développée avec **FastAPI**, afin d'anticiper le risque de départ des collaborateurs pour le client **Futurisys**.

Il constitue un *Proof of Concept* (POC) MLOps complet incluant :
- Validation stricte des données entrantes via **Pydantic**
- Authentification par clé API (`X-API-Key`) et gestion sécurisée des secrets
- Base de données **PostgreSQL** (SQLAlchemy) hébergeant le dataset historique et la journalisation des prédictions
- Suite de tests unitaires, fonctionnels et SGBD (**Pytest**, **95 % de couverture** sur `src/`)
- Pipeline CI/CD automatisé avec **GitHub Actions**
- Documentation interactive **Swagger / OpenAPI** et fiche modèle ([docs/MODEL_CARD.md](docs/MODEL_CARD.md))

Les standards de code, de nommage Git et d'expérimentation ML sont détaillés dans [STANDARDS.md](STANDARDS.md).

## Architecture du dépôt

```text
futurisys-ml-api/
├── .github/workflows/ci-cd.yml   # Pipeline CI/CD GitHub Actions
├── data/                         # 3 CSV RH sources (inclus pour la reproductibilité du POC)
├── docs/
│   ├── schema_bdd.png            # Diagramme ERD de la base PostgreSQL
│   └── MODEL_CARD.md             # Documentation technique, performances et maintenance du modèle
├── models/
│   └── model.joblib              # Pipeline scikit-learn sérialisé (prétraitement + Random Forest)
├── scripts/
│   ├── init_db.py                # Création des tables PostgreSQL
│   └── load_dataset.py           # ETL : fusion, nettoyage et ingestion des 3 CSV
├── src/
│   ├── database.py               # Connexion SQLAlchemy et session get_db
│   ├── db_models.py              # Modèles ORM (Employee, PredictionLog)
│   ├── features.py               # Feature engineering (4 ratios métier)
│   ├── main.py                   # Application FastAPI, endpoints et logging BDD
│   └── schemas.py                # Contrats d'entrée/sortie Pydantic
├── tests/
│   ├── conftest.py               # Fixtures Pytest et base SQLite en mémoire isolée
│   ├── test_api_and_db.py        # Tests fonctionnels API + contraintes SGBD
│   ├── test_model_load.py        # Vérification du chargement de model.joblib
│   └── test_unit.py              # Tests unitaires (Pydantic et feature engineering)
├── .env.example                  # Modèle des variables d'environnement requises
├── .gitignore                    # Exclusion des secrets, caches et artefacts de couverture
├── .python-version               # Version Python cible (3.12)
├── pyproject.toml                # Dépendances et configuration du projet (uv)
├── requirements.txt              # Export pip utilisé par la CI GitHub Actions
├── STANDARDS.md                  # Conventions de code, Git et ML
└── uv.lock                       # Verrou des versions exactes
```

## Installation locale

### Prérequis
- Python **3.12**
- **uv** (ou `pip`)
- **PostgreSQL** (version 16 ou 17) installé et démarré en local, avec une base `futurisys_db` créée

### Étapes d'installation

```bash
# 1. Cloner le dépôt
git clone git@github.com:achatenet/futurisys-ml-api.git
cd futurisys-ml-api

# 2. Créer et activer l'environnement virtuel (PowerShell sous Windows)
uv venv
.venv\Scripts\Activate.ps1

# 3. Installer les dépendances
uv pip install -r requirements.txt
```

### Configuration des variables d'environnement

Copier `.env.example` en `.env` à la racine du projet et renseigner les valeurs locales (ce fichier est ignoré par Git) :

```env
APP_ENV=development
API_KEY=remplacer_par_une_cle_secrete_locale
DATABASE_URL=postgresql+psycopg2://utilisateur:mot_de_passe@localhost:5432/futurisys_db
```

### Initialisation et alimentation de la base PostgreSQL

```bash
uv run python -m scripts.init_db
uv run python -m scripts.load_dataset
```

## Utilisation de l'API

### Démarrer le serveur en local

```bash
uv run uvicorn src.main:app --reload
```

La documentation interactive **Swagger / OpenAPI** est ensuite accessible à l'adresse : `http://127.0.0.1:8000/docs` (schéma brut JSON : `/openapi.json`).

### Endpoints disponibles

| Méthode | Endpoint | Authentification | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Non | Vérifie la disponibilité du service |
| `POST` | `/predict` | En-tête `X-API-Key` | Prédit le risque de départ d'un collaborateur et enregistre la trace en base |

### Exemple d'appel (`curl`)

```bash
curl -X POST "[http://127.0.0.1:8000/predict](http://127.0.0.1:8000/predict)" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: votre_cle_api" \
  -d '{
    "age": 35,
    "genre": "M",
    "revenu_mensuel": 4500,
    "statut_marital": "Marié(e)",
    "departement": "Consulting",
    "poste": "Consultant",
    "nombre_experiences_precedentes": 2,
    "annee_experience_totale": 10,
    "annees_dans_l_entreprise": 4,
    "annees_depuis_la_derniere_promotion": 1,
    "annes_sous_responsable_actuel": 3,
    "nombre_participation_pee": 1,
    "nb_formations_suivies": 3,
    "distance_domicile_travail": 10,
    "niveau_education": 4,
    "domaine_etude": "Infra & Cloud",
    "frequence_deplacement": "Occasionnel",
    "satisfaction_employee_environnement": 3,
    "note_evaluation_precedente": 3,
    "niveau_hierarchique_poste": 2,
    "satisfaction_employee_nature_travail": 3,
    "satisfaction_employee_equipe": 4,
    "satisfaction_employee_equilibre_pro_perso": 3,
    "heure_supplementaires": "Non",
    "augementation_salaire_precedente": 12.0
  }'
```

Exemple de réponse JSON (`200 OK`) :

```json
{
  "prediction": 0,
  "label": "Collaborateur stable",
  "probabilite_depart": 0.18,
  "seuil_decision": 0.35
}
```

### Codes d'erreur gérés
- `401 Unauthorized` / `403 Forbidden` : clé `X-API-Key` absente ou invalide
- `422 Unprocessable Entity` : donnée manquante, hors bornes ou hors catégorie autorisée (validation Pydantic)

## Authentification, gestion des accès et sécurité

- **Authentification API** : les appels à `POST /predict` exigent l'en-tête HTTP `X-API-Key` comparé à la variable d'environnement `API_KEY`.
- **Gestion des secrets** : aucun secret ni identifiant BDD n'est présent dans le code source. Les valeurs locales restent dans `.env` (exclu via `.gitignore`) et celles de la CI dans **GitHub Secrets** (`secrets.API_KEY`). Un fichier `.env.example` documente uniquement les clés attendues.
- **Validation des entrées** : le schéma Pydantic (`src/schemas.py`) contraint les types, plages numériques (`ge`, `le`, `gt`) et valeurs autorisées (`Literal`), limitant les données aberrantes et les risques d'injection.
- **Sécurité BDD** : requêtes paramétrées via l'ORM SQLAlchemy (protection contre les injections SQL).
- **Durcissement prévu pour une mise en production** : exposition uniquement derrière **HTTPS/TLS**, rotation régulière des clés API, compte PostgreSQL dédié au principe de **moindre privilège** (sans droits d'administration), stockage chiffré des sauvegardes et, si des comptes utilisateurs sont ajoutés pour un portail RH, authentification OAuth2/JWT avec hachage sécurisé des mots de passe (`bcrypt`/`argon2`).

## Architecture de la base de données et traitement des données

![Schéma de la base de données](docs/schema_bdd.png)

### Processus ETL et stockage

1. **Extraction & transformation (`scripts/load_dataset.py`)** : lit les 3 fichiers CSV bruts dans `data/` (`extrait_sirh.csv`, `extrait_sondage.csv`, `extrait_eval.csv`), harmonise les clés de jointure (`id_employee`, `code_sondage`, `eval_number` nettoyé du préfixe `E_`), supprime les 3 colonnes à variance nulle (`nombre_heures_travailless`, `nombre_employee_sous_responsabilite`, `ayant_enfants`), convertit `augementation_salaire_precedente` en nombre flottant et encode la cible (`Oui`/`Non` → `1`/`0`).
2. **Modèle hybride relationnel + JSON (`src/db_models.py`)** :
   - **`employees`** : table de référence historique (1 470 collaborateurs). Clé primaire `id_employee` (non auto-incrémentée), 7 colonnes analytiques typées (`departement` indexé) et la colonne JSON `raw_features` regroupant toutes les variables nettoyées pour préserver l'intégrité du dataset.
   - **`prediction_logs`** : table de journalisation des inférences. Horodatage `created_at` (UTC, indexé), clé étrangère optionnelle `employee_id` vers `employees.id_employee` (`ON DELETE SET NULL`, indexée), payload `input_data` (JSON), `prediction`, `label`, `probabilite_depart`, `seuil_decision` et `model_version`.

Ce choix hybride garde un schéma ERD lisible tout en restant souple face à l'ajout de nouvelles features. Les index sur `departement`, `created_at` et `employee_id` facilitent les requêtes analytiques et le suivi de la charge.

> **Note RGPD / Données** : les 3 CSV fictifs (~220 Ko au total) sont versionnés dans `data/` uniquement pour garantir la reproductibilité du POC. En contexte réel avec des données RH personnelles, ce répertoire serait exclu de Git et stocké dans un espace sécurisé à accès restreint avec une politique de rétention définie.

## Besoins analytiques, tableaux de bord et feuille de route SI RH

La base PostgreSQL alimente directement les besoins de suivi métier et de pilotage MLOps décrits dans la feuille de route issue du Projet 4 :

- **Tableaux de bord RH (BI — Power BI / Metabase / Tableau)** : suivi du taux de collaborateurs classés à risque par `departement` et `poste`, évolution temporelle via `created_at` et comparaison des distributions de `prediction_logs` par rapport à `employees` (détection de *data drift*).
- **Trajectoire opérationnelle envisagée (V2)** :
  1. **Mois 1 (Pilote)** : déploiement de l'alerte sur le département pilote Consulting / Data.
  2. **Mois 2 (Appropriation RH)** : ajout d'un champ JSON `top_factors` exposant les facteurs SHAP locaux pour accompagner les entretiens RH.
  3. **Mois 3 (Intégration portail SIRH)** : ajout d'un endpoint `POST /predict/batch` (ou tâche planifiée trimestrielle) et d'une notification proactive (email / webhook) au-delà du seuil `0.35`.
  4. **Mois 6 (Bilan & réentraînement)** : ajout du retour terrain (`depart_effectif`, `date_depart`) pour mesurer la performance réelle et déclencher un réentraînement.

## Tests automatisés et couverture de code

La suite de tests s'exécute sur une base **SQLite en mémoire** (`tests/conftest.py`) avec activation de `PRAGMA foreign_keys=ON` afin de tester les contraintes `ON DELETE SET NULL` sans altérer la base PostgreSQL locale.

```bash
uv run pytest -v --cov=src --cov-report=term-missing --cov-report=html
```

Derniers résultats obtenus : **17 tests réussis en 0,81 s** (1 avertissement de dépréciation interne à `starlette.testclient`/`httpx`), couverture globale de **95 %** :

| Fichier | Instructions | Non couvertes | Couverture |
| :--- | :---: | :---: | :---: |
| `src/__init__.py` | 0 | 0 | 100 % |
| `src/database.py` | 15 | 4 | 73 % |
| `src/db_models.py` | 28 | 0 | 100 % |
| `src/features.py` | 13 | 0 | 100 % |
| `src/main.py` | 40 | 3 | 92 % |
| `src/schemas.py` | 33 | 0 | 100 % |
| **TOTAL** | **129** | **7** | **95 %** |

*(Les quelques lignes non couvertes correspondent principalement à `get_db()`, surchargée par la session de test dans `conftest.py`, et au bloc de lancement local en fin de `src/main.py`.)*

## CI/CD et déploiement

Le workflow [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml) gère automatiquement les environnements :
- **Développement / Test (`ci-tests`)** : déclenché à chaque `push` sur `main` ou `feature/**` et sur les *Pull Requests* vers `main`. Installe Python 3.12 et `requirements.txt`, injecte `APP_ENV=test` et `secrets.API_KEY`, puis lance `pytest -v --cov=src --cov-report=term-missing`.
- **Production (`cd-deploy`)** : s'exécute uniquement sur `main` après validation de `ci-tests` (`needs: ci-tests`).

**Déploiement du POC** : conformément à la mise à jour de la mission (10 septembre 2026) consécutive au passage payant de Hugging Face Spaces, l'API et la base PostgreSQL sont déployées et présentées en **local** (`uvicorn` + PostgreSQL 17). L'architecture sans état de l'API (configuration externalisée par variables d'environnement) permettrait ensuite une conteneurisation Docker vers un hébergeur cloud standard.

## Justification des choix techniques

| Composant | Choix retenu | Justification |
| :--- | :--- | :--- |
| Framework API | **FastAPI** | Performant, typage Python natif, génération automatique Swagger/OpenAPI |
| Validation | **Pydantic** | Rejet immédiat des payloads incohérents avant l'appel au modèle |
| Modèle ML | **Random Forest optimisée (`seuil=0.35`)** | Compromis rappel/alertes supérieur à la régression logistique (voir [MODEL_CARD.md](docs/MODEL_CARD.md)) |
| Base de données | **PostgreSQL + SQLAlchemy** | Robuste, relationnel + support JSON natif, requêtes ORM sécurisées |
| Gestionnaire Python | **uv** (export `requirements.txt`) | Installations rapides et reproductibles en local ; compatibilité native `pip` dans la CI |
| Tests | **Pytest + SQLite en mémoire** | Isolation complète, exécution rapide (< 1 s) et reproductibilité sans serveur PostgreSQL en CI |
