from typing import Literal
from pydantic import BaseModel, Field


class EmployeeInput(BaseModel):
    """Données brutes d'un collaborateur envoyées à l'API."""

    age: int = Field(..., ge=18, le=70, description="Âge du collaborateur")
    genre: Literal["M", "F"]
    revenu_mensuel: int = Field(..., gt=0, description="Revenu mensuel en EUR")
    statut_marital: Literal["Célibataire", "Marié(e)", "Divorcé(e)"]
    departement: Literal["Commercial", "Consulting", "Ressources Humaines"]
    poste: str = Field(..., min_length=2, description="Intitulé du poste")
    nombre_experiences_precedentes: int = Field(..., ge=0)
    annee_experience_totale: int = Field(..., ge=0)
    annees_dans_l_entreprise: int = Field(..., ge=0)
    annees_depuis_la_derniere_promotion: int = Field(..., ge=0)
    annes_sous_responsable_actuel: int = Field(..., ge=0)
    nombre_participation_pee: int = Field(..., ge=0, le=3)
    nb_formations_suivies: int = Field(..., ge=0)
    distance_domicile_travail: int = Field(..., ge=0)
    niveau_education: int = Field(..., ge=1, le=5)
    domaine_etude: Literal[
        "Infra & Cloud",
        "Transformation Digitale",
        "Marketing",
        "Entrepreunariat",
        "Ressources Humaines",
        "Autre",
    ]
    frequence_deplacement: Literal["Aucun", "Occasionnel", "Frequent"]
    satisfaction_employee_environnement: int = Field(..., ge=1, le=4)
    note_evaluation_precedente: int = Field(..., ge=1, le=4)
    niveau_hierarchique_poste: int = Field(..., ge=1, le=5)
    satisfaction_employee_nature_travail: int = Field(..., ge=1, le=4)
    satisfaction_employee_equipe: int = Field(..., ge=1, le=4)
    satisfaction_employee_equilibre_pro_perso: int = Field(..., ge=1, le=4)
    heure_supplementaires: Literal["Oui", "Non"]
    augementation_salaire_precedente: float = Field(
        ..., ge=0, le=100, description="Pourcentage d'augmentation (ex: 11.0 pour 11%)"
    )


class PredictionOutput(BaseModel):
    """Réponse structurée retournée par l'API."""

    prediction: int = Field(..., description="0 = Resté, 1 = Risque de départ")
    label: str = Field(..., description="Interprétation métier")
    probabilite_depart: float = Field(..., ge=0.0, le=1.0)
    seuil_decision: float = Field(default=0.35)