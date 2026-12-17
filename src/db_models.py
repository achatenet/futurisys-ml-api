from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import relationship
from src.database import Base


class Employee(Base):
    """Table contenant le dataset historique des collaborateurs (référence ML)."""

    __tablename__ = "employees"

    id_employee = Column(Integer, primary_key=True, index=True, autoincrement=False)
    age = Column(Integer, nullable=False)
    genre = Column(String(10), nullable=False)
    revenu_mensuel = Column(Float, nullable=False)
    statut_marital = Column(String(30), nullable=False)
    departement = Column(String(50), nullable=False, index=True)
    poste = Column(String(100), nullable=False)
    a_quitte_l_entreprise = Column(Integer, nullable=False)  # Cible historique (0 ou 1)
    raw_features = Column(JSON, nullable=False)  # Toutes les variables du dataset

    # Relation 1-N : un employé peut avoir plusieurs prédictions associées
    predictions = relationship("PredictionLog", back_populates="employee")


class PredictionLog(Base):
    """Table de journalisation des entrées et sorties du modèle ML."""

    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    employee_id = Column(
        Integer,
        ForeignKey("employees.id_employee", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    input_data = Column(JSON, nullable=False)
    prediction = Column(Integer, nullable=False)
    label = Column(String(50), nullable=False)
    probabilite_depart = Column(Float, nullable=False)
    seuil_decision = Column(Float, nullable=False)
    model_version = Column(String(20), default="0.4.1", nullable=False)

    employee = relationship("Employee", back_populates="predictions")
