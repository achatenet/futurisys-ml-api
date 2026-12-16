import os
from pathlib import Path
import joblib
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from src.database import Base, engine, get_db
from src.db_models import PredictionLog
from src.features import build_features_dataframe
from src.schemas import EmployeeInput, PredictionOutput

# 2. Initialisation (configuration, modèle, base de données)
load_dotenv()

API_KEY = os.getenv("API_KEY")
DECISION_THRESHOLD = 0.35
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "model.joblib"

app = FastAPI(
    title="Futurisys ML API",
    description="API de prédiction du risque de départ (attrition) des collaborateurs.",
    version="0.3.0",
)

# 3. Chargement du pipeline ML au démarrage
model = joblib.load(MODEL_PATH)
Base.metadata.create_all(bind=engine) # S'assure que les tables existent au démarrage de l'API

# 4. Sécurité (verify_api_key)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """Vérifie la clé API envoyée dans l'en-tête HTTP X-API-Key."""
    if not API_KEY or api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Clé API invalide ou manquante.",
        )
    return api_key

# 5. Endpoints
@app.get("/health", tags=["Monitoring"])
def health_check():
    """Vérifie que l'API est en ligne et que le modèle est chargé."""
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/predict", response_model=PredictionOutput, tags=["Prédiction"])
def predict_attrition(
    employee: EmployeeInput,
    _: str = Depends(verify_api_key),
    db: Session = Depends(get_db),
):
    """Prédit le risque de départ d'un collaborateur avec le seuil métier 0.35."""
    try:
        features_df = build_features_dataframe(employee)
        proba = float(model.predict_proba(features_df)[0, 1])
        prediction = int(proba >= DECISION_THRESHOLD)
        label = "Risque de départ" if prediction == 1 else "Collaborateur stable"

        # Enregistrement dans la base de données
        log_entry = PredictionLog(
            input_data=employee.model_dump(),
            prediction=prediction,
            label=label,
            probabilite_depart=round(proba, 4),
            seuil_decision=DECISION_THRESHOLD,
        )
        db.add(log_entry)
        db.commit()

        return PredictionOutput(
            prediction=prediction,
            label=label,
            probabilite_depart=round(proba, 4),
            seuil_decision=DECISION_THRESHOLD,
        )
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la prédiction : {exc}",
        )