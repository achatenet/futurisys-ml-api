import pandas as pd
from src.schemas import EmployeeInput


def build_features_dataframe(payload: EmployeeInput) -> pd.DataFrame:
    """Transforme l'entrée Pydantic en DataFrame de 26 colonnes pour le Pipeline."""
    data = payload.model_dump()

    # Calcul des 4 variables de Feature Engineering (identiques au Projet 4)
    annees_ent = data["annees_dans_l_entreprise"]
    exp_totale = data["annee_experience_totale"]

    data["ratio_temps_sous_manager"] = data["annes_sous_responsable_actuel"] / (annees_ent + 1)
    data["vitesse_promotion"] = data["annees_depuis_la_derniere_promotion"] / (annees_ent + 1)
    data["revenu_par_annee_experience"] = data["revenu_mensuel"] / (exp_totale + 1)
    data["stabilite_externe"] = (exp_totale - annees_ent) / (data["nombre_experiences_precedentes"] + 1)

    # Retrait des 3 colonnes brutes remplacées par les ratios
    for col in [
        "annes_sous_responsable_actuel",
        "annees_depuis_la_derniere_promotion",
        "annee_experience_totale",
    ]:
        data.pop(col)

    return pd.DataFrame([data])