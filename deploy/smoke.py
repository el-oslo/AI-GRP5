"""Create a CI-only model fixture or verify the running Compose stack."""

import hashlib
import json
import sys
from pathlib import Path

import httpx
import joblib
import pandas as pd
from sklearn.dummy import DummyRegressor
from streamlit.testing.v1 import AppTest

EXAMPLE = {
    "GrLivArea": 1600, "OverallQual": 7, "YearBuilt": 2005, "BedroomAbvGr": 3,
    "FullBath": 2, "GarageCars": 2, "Neighborhood": "NAmes", "LotArea": 8500,
    "TotalBsmtSF": 900,
}


def fixture(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    artifact = path / "candidate.joblib"
    model = DummyRegressor(strategy="constant", constant=123456)
    joblib.dump(model.fit(pd.DataFrame([EXAMPLE]), [100000]), artifact)
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    (path / "manifest.json").write_text(json.dumps({
        "model_version": "ci-fixture", "algorithm": "dummy", "schema_version": "1",
        "artifact_sha256": digest, "approval_status": "fixture",
    }), encoding="utf-8")
    print(digest)


def smoke() -> None:
    api = "http://127.0.0.1:8000"
    with httpx.Client(timeout=10) as client:
        client.get("http://127.0.0.1:8080/_stcore/health").raise_for_status()
        client.get(f"{api}/ready").raise_for_status()
        result = client.post(f"{api}/api/v1/predict", json=EXAMPLE)
        result.raise_for_status()
        assert result.json()["prediction_usd"] == 123456
        assert result.json()["model_version"] == "ci-fixture"
        assert client.post(f"{api}/api/v1/predict", json={}).status_code == 422
        assert client.get("http://127.0.0.1:8080/api/v1/model/info").status_code == 404
    ui = AppTest.from_file("frontend/app.py", default_timeout=30).run()
    assert not ui.exception and not ui.error
    ui.button[0].click().run()
    assert not ui.exception and not ui.error
    assert ui.metric[0].value == "$123,456 USD"


if __name__ == "__main__":
    if len(sys.argv) == 2:
        fixture(Path(sys.argv[1]))
    else:
        smoke()
