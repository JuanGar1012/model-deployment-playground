def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "database" in payload["checks"]


def test_models_endpoint(client):
    response = client.get("/models")

    assert response.status_code == 200
    payload = response.json()
    assert payload["default_model_id"] == "echo-v1"
    assert len(payload["models"]) >= 2


def test_predict_v1(client):
    response = client.post(
        "/predict",
        json={
            "model_id": "echo-v1",
            "input_text": "deployment smoke test",
            "options": {"transform": "reverse"},
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["api_version"] == "v1"
    assert payload["prediction"]["output_text"] == "tset ekoms tnemyolped"


def test_predict_v2_and_recent_requests(client):
    response = client.post(
        "/api/v2/predict",
        json={
            "model_id": "sentiment-keyword-v1",
            "input_text": "The service is fast and reliable.",
        },
    )

    assert response.status_code == 200
    prediction = response.json()
    assert prediction["api_version"] == "v2"
    assert prediction["prediction"]["label"] == "positive"

    recent = client.get("/recent-requests?limit=5")
    assert recent.status_code == 200
    items = recent.json()["items"]
    assert len(items) >= 1
    assert items[0]["model_id"] == "sentiment-keyword-v1"


def test_predict_unknown_model_returns_structured_error(client):
    response = client.post(
        "/predict",
        json={"model_id": "missing-model", "input_text": "hello"},
    )

    assert response.status_code == 404
    payload = response.json()
    assert payload["error"] == "model_not_found"


def test_metrics_accumulate_requests(client):
    client.get("/health")
    client.post("/predict", json={"model_id": "echo-v1", "input_text": "ping"})

    response = client.get("/metrics")

    assert response.status_code == 200
    payload = response.json()
    assert payload["http"]["total_requests"] >= 2
    assert payload["inference"]["total_requests"] >= 1
