# Model Card — Prédiction de l'attrition RH (Futurisys / TechNova Partners)

## 1. Vue d'ensemble
- **Objectif** : estimer la probabilité de départ volontaire d'un collaborateur pour permettre une action RH préventive.
- **Type de problème** : classification binaire supervisée (`0` = Resté, `1` = Parti).
- **Artefact déployé** : `models/model.joblib` (pipeline scikit-learn comprenant `ColumnTransformer` + `RandomForestClassifier`).
- **Source** : modèle entraîné et sélectionné dans le cadre du Projet 4.

## 2. Données d'entraînement
- **Sources** : 3 extractions internes (`extrait_sirh.csv`, `extrait_sondage.csv`, `extrait_eval.csv`) fusionnées sur `id_employee`.
- **Volume** : 1 470 collaborateurs (237 départs soit **16,1 %**, 1 233 restés soit **83,9 %**).
- **Découpage** : train **80 %** (1 176) / test **20 %** (294), stratification conjointe `departement` + cible (`StratifiedKFold`, 5 plis pour la validation croisée).
- **Variables retenues** : 26 features explicatives après suppression des 3 constantes, retrait de 5 variables colinéaires et création de 4 ratios métier (`ratio_temps_sous_manager`, `vitesse_promotion`, `revenu_par_annee_experience`, `stabilite_externe`).
- **Prétraitement** : `StandardScaler` sur les variables numériques et ordinales (ajusté uniquement sur le train) et `OneHotEncoder(drop='first', handle_unknown='ignore')` sur les variables catégorielles.

## 3. Modèle et hyperparamètres retenus
Après comparaison face à un `DummyClassifier` et une `LogisticRegression`, la forêt aléatoire élaguée par `GridSearchCV` (score `f1` en validation croisée 5 plis) a été retenue :
- `n_estimators = 200`
- `max_depth = 6`
- `min_samples_leaf = 4`
- `class_weight = "balanced"`
- **F1-score moyen en validation croisée** : `0.4904`

## 4. Performances sur le jeu de test (294 collaborateurs, 47 départs réels)

| Modèle / Seuil | Rappel (Parti) | Précision (Parti) | F1-score (Parti) | Départs détectés | Départs manqués | Fausses alertes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Random Forest optimisée (seuil `0.50`) | ~48,9 % | ~59,0 % | ~0,53 | 23 / 47 | 24 | 16 |
| Régression Logistique balanced (seuil `0.35`) | 85 % | 28 % | 0,43 | 40 / 47 | 7 | 101 |
| **Random Forest optimisée (seuil `0.35`, retenu)** | **81 %** | **33 %** | **0,47** | **38 / 47** | **9** | **78** |

**Justification du seuil à `0.35`** : dans un contexte ESN, un faux négatif (démission non anticipée) coûte nettement plus cher qu'un faux positif (entretien de suivi managérial bienveillant). À volume de détection quasi équivalent à la régression logistique (38 contre 40), la Random Forest optimisée réduit les fausses alertes RH de **23 %** (78 contre 101).

## 5. Explicabilité (Permutation Importance & SHAP)
Les trois principaux facteurs influençant le score sont :
1. **`heure_supplementaires`** : facteur dominant (un volume d'heures supplémentaires augmente fortement le risque).
2. **`nombre_participation_pee`** : facteur protecteur majeur (l'épargne salariale fidélise).
3. **`revenu_mensuel`** : un salaire inférieur à la moyenne du poste/ancienneté accroît le risque de départ.

## 6. Limites, biais et usage responsable
- **Aide à la décision uniquement** : le modèle ne doit jamais déclencher de décision RH automatisée (sanction, refus d'évolution) ; il sert à prioriser des entretiens d'écoute.
- **Taille du jeu de données** : 1 470 profils dont un faible effectif sur le département Ressources Humaines (63 collaborateurs), ce qui peut rendre les prédictions moins stables sur ce segment.
- **Risque de biais historiques** : le modèle reproduit les dynamiques passées présentes dans les données (écart de rémunération, horaires) ; un suivi périodique par genre, âge et département est recommandé.
- **Sensibilité des variables d'entrée** : les données RH relèvent du RGPD et doivent être minimisées, sécurisées et encadrées par un accès restreint.

## 7. Protocole de maintenance et de mise à jour
- **Surveillance continue** : comparaison mensuelle ou trimestrielle des distributions de `prediction_logs` face à `employees` (*data drift*) et suivi du taux d'alertes dépassant `0.35`.
- **Évaluation métier (tous les 6 mois)** : croisement des prédictions historisées avec les départs effectifs pour recalculer Rappel, Précision et F1 réel.
- **Critères de réentraînement** : baisse significative du Rappel/F1 métier, dérive marquée des distributions d'entrée ou évolution majeure des effectifs/grilles salariales.
- **Versioning** : chaque réentraînement donne lieu à un nouvel artefact validé en tests Pytest, à l'incrément de `model_version` dans `src/db_models.py` et à un nouveau tag Git.
