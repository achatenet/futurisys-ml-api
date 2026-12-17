# Futurisys – API de classification ML (POC)

## Présentation du projet
Ce projet expose le modèle de classification issu du Projet 4 via une API FastAPI, avec traçabilité des prédictions dans PostgreSQL, tests automatisés Pytest et pipeline CI/CD GitHub Actions.

## Architecture du projet
- `src/` : Code source de l'API, schémas Pydantic et connecteur BDD
- `models/` : Pipeline ML sérialisé (`.joblib`)
- `scripts/` : Scripts d'initialisation de la base de données
- `tests/` : Tests unitaires et fonctionnels
- `docs/` : Documentation
- `data/` : Fichiers CSV RH bruts

## Installation locale
```bash
git clone git@github.com:achatenet/futurisys-ml-api.git
cd futurisys-ml-api
uv venv
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## Standards de code et d'expérimentation ML
Voir le fichier [STANDARDS.md](STANDARDS.md).

## Architecture de la base de données
![Schéma de la base de données](docs/schema_bdd.png)

La base PostgreSQL (`futurisys_db`) repose sur deux tables reliées par une clé étrangère (`1-N`) :

- **`employees`** : dataset historique de référence (1 470 collaborateurs), construit par fusion et nettoyage des 3 fichiers CSV RH (`data/`) via `scripts/load_dataset.py`. Les variables clés sont indexées en colonnes SQL et l'ensemble des features est conservé dans la colonne JSON `raw_features`.
- **`prediction_logs`** : journalisation systématique des appels au modèle ML (entrées JSON, prédiction, probabilité, seuil et version du modèle) via l'API `src/main.py`. Reliée de manière optionnelle à `employees` via `employee_id` (`ON DELETE SET NULL`).

### Initialisation et chargement en local
```bash
uv run python -m scripts.init_db
uv run python -m scripts.load_dataset


