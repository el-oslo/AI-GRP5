import hashlib
import json

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.dummy import DummyRegressor

from backend.app import app

PAYLOAD = {
    "GrLivArea": 1600, "OverallQual": 7, "YearBuilt": 2005, "BedroomAbvGr": 3,
    "FullBath": 2, "GarageCars": 2, "Neighborhood": "NAmes", "LotArea": 8500,
    "TotalBsmtSF": 900,
}


@pytest.fixture
def configure_model(tmp_path, monkeypatch):
    def configure(value=123_456.0, status="pending"):
        artifact = tmp_path / "fixture.joblib"
        estimator = DummyRegressor(strategy="constant", constant=value)
        estimator.fit(pd.DataFrame([PAYLOAD]), np.array([100_000.0]))
        joblib.dump(estimator, artifact)
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        manifest = tmp_path / "manifest.json"
        manifest.write_text(json.dumps({
            "schema_version": "1", "model_version": "fixture", "algorithm": "dummy",
            "artifact_sha256": digest, "approval_status": status,
            "development_cv": {}, "held_out_test": {},
        }), encoding="utf-8")
        monkeypatch.setenv("HOUSEPREDICT_MODEL", str(artifact))
        monkeypatch.setenv("HOUSEPREDICT_MANIFEST", str(manifest))
        monkeypatch.setenv("HOUSEPREDICT_MODEL_SHA256", digest)
    return configure


def test_prediction_and_metadata(configure_model):
    configure_model()
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 200
        response = client.post("/api/v1/predict", json=PAYLOAD)
        assert response.status_code == 200
        assert response.json()["prediction_usd"] == 123_456
        assert response.json()["model_version"] == "fixture"
        assert response.json()["currency"] == "USD"
        assert response.json()["request_id"]
        assert set(client.get("/api/v1/model/info").json()["inputs"]) == set(PAYLOAD)
        assert client.get("/api/v1/model/metrics").status_code == 503


@pytest.mark.parametrize("changes", [
    {"Neighborhood": "Unknown"}, {"OverallQual": 11}, {"LotArea": True},
    {"GarageCars": 1.5}, {"SalePrice": 1}, {"YearBuilt": None},
])
def test_prediction_validates_input(changes):
    with TestClient(app) as client:
        assert client.post("/api/v1/predict", json=PAYLOAD | changes).status_code == 422
        assert client.post("/api/v1/predict", json={}).status_code == 422


def test_digest_mismatch_keeps_service_unready(configure_model, monkeypatch):
    configure_model()
    monkeypatch.setenv("HOUSEPREDICT_MODEL_SHA256", "0" * 64)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
        assert client.post("/api/v1/predict", json=PAYLOAD).status_code == 503


def test_nonfinite_input_returns_validation_error():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/predict",
            content=json.dumps(PAYLOAD | {"GrLivArea": float("inf")}),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 422


def test_negative_prediction_returns_generic_error(configure_model):
    configure_model(-1)
    with TestClient(app) as client:
        response = client.post("/api/v1/predict", json=PAYLOAD)
        assert response.status_code == 500
        assert response.json() == {"detail": "Prediction failed"}


def test_approved_metrics_have_split_labels(configure_model):
    configure_model(status="approved")
    with TestClient(app) as client:
        assert set(client.get("/api/v1/model/metrics").json()) == {
            "model_version", "development_cv", "held_out_test",
        }


def test_release_environment_rejects_pending_model(configure_model, monkeypatch):
    configure_model()
    monkeypatch.setenv("HOUSEPREDICT_REQUIRE_APPROVED", "1")
    with TestClient(app) as client:
        assert client.get("/ready").status_code == 503
