from pathlib import Path
import joblib

def test_model_file_exists_and_loads():
    """Vérifie que le pipeline ML sérialisé existe et se charge sans erreur."""
    project_root = Path(__file__).resolve().parent.parent
    model_path = project_root / "models" / "model.joblib"

    assert model_path.exists(), f"Le fichier {model_path} est introuvable."
    model = joblib.load(model_path)
    assert hasattr(model, "predict"), "L'objet chargé ne possède pas de méthode predict()."