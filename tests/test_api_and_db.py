from src.db_models import Employee, PredictionLog


def test_health_endpoint(client):
    """L'endpoint /health répond 200 sans authentification."""
    response = client.get("/health")
    assert response.status_code == 200


def test_predict_unauthorized_without_api_key(client, valid_employee_payload):
    """Un appel sans clé API est refusé (401 ou 403)."""
    response = client.post("/predict", json=valid_employee_payload)
    assert response.status_code in (401, 403)


def test_predict_unauthorized_wrong_api_key(client, valid_employee_payload):
    """Un appel avec une mauvaise clé API est refusé."""
    response = client.post(
        "/predict",
        json=valid_employee_payload,
        headers={"X-API-Key": "mauvaise-cle"},
    )
    assert response.status_code in (401, 403)


def test_predict_validation_error(client, api_headers, valid_employee_payload):
    """Des données invalides retournent une erreur 422 Unprocessable Entity."""
    bad_payload = {**valid_employee_payload, "age": 12}
    response = client.post("/predict", json=bad_payload, headers=api_headers)
    assert response.status_code == 422


def test_predict_success_and_db_logging(
    client, api_headers, valid_employee_payload, db_session
):
    """Une prédiction valide retourne 200 et est journalisée dans prediction_logs."""
    response = client.post("/predict", json=valid_employee_payload, headers=api_headers)
    assert response.status_code == 200

    body = response.json()
    assert body["prediction"] in (0, 1)
    assert 0.0 <= body["probabilite_depart"] <= 1.0
    assert body["seuil_decision"] == 0.35

    # Vérification de l'insertion en base
    logs = db_session.query(PredictionLog).all()
    assert len(logs) == 1
    assert logs[0].prediction == body["prediction"]
    assert logs[0].input_data["age"] == valid_employee_payload["age"]


def test_db_employee_crud_and_set_null_constraint(db_session, valid_employee_payload):
    """Vérifie insertion, relation 1-N et contrainte ON DELETE SET NULL sur le SGBD."""
    emp = Employee(
        id_employee=9999,
        age=valid_employee_payload["age"],
        genre=valid_employee_payload["genre"],
        revenu_mensuel=float(valid_employee_payload["revenu_mensuel"]),
        statut_marital=valid_employee_payload["statut_marital"],
        departement=valid_employee_payload["departement"],
        poste=valid_employee_payload["poste"],
        a_quitte_l_entreprise=0,
        raw_features=valid_employee_payload,
    )
    db_session.add(emp)
    db_session.commit()

    log = PredictionLog(
        employee_id=9999,
        input_data=valid_employee_payload,
        prediction=0,
        label="Stable",
        probabilite_depart=0.18,
        seuil_decision=0.35,
    )
    db_session.add(log)
    db_session.commit()

    # Suppression de l'employé : le log doit être conservé avec employee_id = None
    db_session.delete(emp)
    db_session.commit()

    db_session.expire_all()
    remaining_log = db_session.query(PredictionLog).filter_by(id=log.id).first()
    assert remaining_log is not None
    assert remaining_log.employee_id is None
