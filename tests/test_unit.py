import pytest
from pydantic import ValidationError

from src.features import build_features_dataframe
from src.schemas import EmployeeInput


def test_employee_input_valid(valid_employee_payload):
    """Un payload conforme est accepté par Pydantic."""
    employee = EmployeeInput(**valid_employee_payload)
    assert employee.age == 35
    assert employee.departement == "Consulting"


@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("age", 15),  # < 18
        ("age", 85),  # > 70
        ("revenu_mensuel", -500),  # <= 0
        ("genre", "X"),  # hors Literal
        ("departement", "Finance"),  # hors Literal
        ("heure_supplementaires", "Peut-être"),  # hors Literal
        ("satisfaction_employee_equipe", 5),  # > 4
    ],
)
def test_employee_input_invalid_values(valid_employee_payload, field, invalid_value):
    """Pydantic rejette les valeurs hors bornes ou hors catégories autorisées."""
    payload = {**valid_employee_payload, field: invalid_value}
    with pytest.raises(ValidationError):
        EmployeeInput(**payload)


def test_build_features_dataframe_columns_and_ratios(valid_employee_payload):
    """Vérifie le calcul des 4 ratios métier et l'absence de valeurs nulles."""
    employee = EmployeeInput(**valid_employee_payload)
    df = build_features_dataframe(employee)

    assert len(df) == 1
    assert not df.isnull().any().any()
    assert df["ratio_temps_sous_manager"].iloc[0] == pytest.approx(3 / (4 + 1))
    assert df["vitesse_promotion"].iloc[0] == pytest.approx(1 / (4 + 1))
    assert df["revenu_par_annee_experience"].iloc[0] == pytest.approx(4500 / (10 + 1))
    assert df["stabilite_externe"].iloc[0] == pytest.approx((10 - 4) / (2 + 1))


def test_build_features_dataframe_zero_division_safety(valid_employee_payload):
    """Vérifie qu'un junior sans expérience ni ancienneté ne provoque pas de division par zéro."""
    payload = {
        **valid_employee_payload,
        "nombre_experiences_precedentes": 0,
        "annee_experience_totale": 0,
        "annees_dans_l_entreprise": 0,
        "annees_depuis_la_derniere_promotion": 0,
        "annes_sous_responsable_actuel": 0,
    }
    df = build_features_dataframe(EmployeeInput(**payload))
    assert not df.isnull().any().any()
