from src.database import Base, engine
from src.db_models import PredictionLog  # noqa: F401 (nécessaire pour enregistrer la table)


def init_db() -> None:
    """Crée toutes les tables définies dans Base.metadata si elles n'existent pas."""
    Base.metadata.create_all(bind=engine)
    print("Base de données initialisée avec succès (table 'prediction_logs' prête).")


if __name__ == "__main__":
    init_db()