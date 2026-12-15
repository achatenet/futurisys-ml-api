# Futurisys – API de classification ML (POC)

## Présentation du projet
Ce projet expose le modèle de classification issu du Projet 4 via une API FastAPI, avec traçabilité des prédictions dans PostgreSQL, tests automatisés Pytest et pipeline CI/CD GitHub Actions.

## Architecture du projet
- `src/` : Code source de l'API, schémas Pydantic et connecteur BDD
- `models/` : Pipeline ML sérialisé (`.joblib`)
- `scripts/` : Scripts d'initialisation de la base de données
- `tests/` : Tests unitaires et fonctionnels

## Installation locale
```bash
git clone git@github.com:achatenet/futurisys-ml-api.git
cd futurisys-ml-api
uv venv
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt

## Standards de code et d'expérimentation ML
voir fichier STANDARDS.md
