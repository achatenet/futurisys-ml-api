# Standards de Code et d'Expérimentation ML — Futurisys

## 1. Standards de code et workflow Git
- **Langage & style** : Python 3.12, respect de la norme PEP 8, fonctions modulaires et documentées (docstrings + type hints).
- **Gestion des dépendances** : Gérée avec `uv` et exportée dans `requirements.txt` à chaque ajout de paquet.
- **Branches & Commits** :
  - Branche `main` protégée : développement exclusivement sur des branches dédiées (`feature/...`, `fix/...`, `docs/...`).
  - Messages de commit au format *Conventional Commits* (`feat:`, `fix:`, `ci:`, `test:`, `docs:`, `chore:`).
  - Validation obligatoire du pipeline GitHub Actions (`ci-tests`) avant toute fusion (Pull Request).
- **Sécurité** : Aucun secret versionné (`.env` dans `.gitignore`, modèle dans `.env.example`, secrets CI/CD dans GitHub Secrets).

## 2. Standards d'expérimentation Machine Learning
- **Reproductibilité** : `random_state=42` systématique sur les découpages (`train_test_split`, `StratifiedKFold`) et les modèles.
- **Préparation des données** : Découpage stratifié (Département + Cible) avant tout `StandardScaler` / `OneHotEncoder` pour éviter toute fuite de données (*data leakage*).
- **Sérialisation** : Export exclusif d'un `sklearn.pipeline.Pipeline` complet (prétraitement + classifieur) au format `.joblib` dans `models/`.
- **Évaluation métier** : Comparaison systématique face à une baseline (`DummyClassifier`) sur le F1-Score, le Rappel (classe minoritaire *Départ = 1*) et la PR-AUC, avec seuil de décision métier fixé à `0.35`.