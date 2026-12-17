from pathlib import Path
import pandas as pd

from src.database import SessionLocal
from src.db_models import Employee

DATA_DIR = Path("data")
SIRH_PATH = DATA_DIR / "extrait_sirh.csv"
SONDAGE_PATH = DATA_DIR / "extrait_sondage.csv"
EVAL_PATH = DATA_DIR / "extrait_eval.csv"

COLS_TO_DROP = [
    "nombre_heures_travailless",
    "nombre_employee_sous_responsabilite",
    "ayant_enfants",
]


def build_clean_dataset() -> pd.DataFrame:
    """Charge, fusionne et nettoie les 3 sources CSV du Projet 4."""
    df_sirh = pd.read_csv(SIRH_PATH)
    df_sondage = pd.read_csv(SONDAGE_PATH)
    df_eval = pd.read_csv(EVAL_PATH)

    # 1. Harmonisation des clés de jointure
    df_eval["id_employee"] = df_eval["eval_number"].str.replace("E_", "", regex=False).astype(int)
    df_sondage = df_sondage.rename(columns={"code_sondage": "id_employee"})

    # 2. Fusion des 3 tables sur id_employee
    df = pd.merge(df_sirh, df_sondage, on="id_employee", how="inner")
    df = pd.merge(df, df_eval.drop(columns=["eval_number"]), on="id_employee", how="inner")

    # 3. Suppression des colonnes constantes
    df = df.drop(columns=COLS_TO_DROP, errors="ignore")

    # 4. Nettoyage de l'augmentation de salaire ('11%' -> 11.0)
    if df["augementation_salaire_precedente"].dtype == "object":
        df["augementation_salaire_precedente"] = df["augementation_salaire_precedente"].apply(
            lambda x: float(str(x).replace("%", "").strip()) if pd.notnull(x) else None
        )

    # 5. Encodage binaire de la cible ('Oui' -> 1, 'Non' -> 0)
    df["a_quitte_l_entreprise_binaire"] = df["a_quitte_l_entreprise"].map({"Oui": 1, "Non": 0})

    return df


def load_dataset() -> None:
    """Insère les 1 470 collaborateurs nettoyés dans la table PostgreSQL 'employees'."""
    df = build_clean_dataset()
    db = SessionLocal()
    try:
        existing_count = db.query(Employee).count()
        if existing_count > 0:
            print(f"La table 'employees' contient déjà {existing_count} lignes. Insertion ignorée.")
            return

        records = []
        for _, row in df.iterrows():
            row_dict = row.where(pd.notnull(row), None).to_dict()
            records.append(
                Employee(
                    id_employee=int(row_dict["id_employee"]),
                    age=int(row_dict["age"]),
                    genre=str(row_dict["genre"]),
                    revenu_mensuel=float(row_dict["revenu_mensuel"]),
                    statut_marital=str(row_dict["statut_marital"]),
                    departement=str(row_dict["departement"]),
                    poste=str(row_dict["poste"]),
                    a_quitte_l_entreprise=int(row_dict["a_quitte_l_entreprise_binaire"]),
                    raw_features=row_dict,
                )
            )

        db.bulk_save_objects(records)
        db.commit()
        print(f"Succès : {len(records)} collaborateurs insérés dans la table 'employees'.")
    except Exception as exc:
        db.rollback()
        raise exc
    finally:
        db.close()


if __name__ == "__main__":
    load_dataset()
