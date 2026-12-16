from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, Integer, JSON, String
from src.database import Base


class PredictionLog(Base):
    """Table de journalisation des entrées et sorties du modèle ML."""

    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    input_data = Column(JSON, nullable=False)
    prediction = Column(Integer, nullable=False)
    label = Column(String(50), nullable=False)
    probabilite_depart = Column(Float, nullable=False)
    seuil_decision = Column(Float, nullable=False)
    model_version = Column(String(20), default="0.4.0", nullable=False)