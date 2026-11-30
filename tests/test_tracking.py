import json

import pytest

pytest.importorskip("mlflow")

from housepredict.tracking import track


def test_tracking_rejects_an_artifact_with_the_wrong_digest(tmp_path):
    (tmp_path / "manifest.json").write_text(
        json.dumps({"artifact_sha256": "0" * 64}), encoding="utf-8"
    )
    (tmp_path / "candidate.joblib").write_bytes(b"unexpected artifact")
    database = tmp_path / "tracking.db"
    with pytest.raises(ValueError, match="SHA-256"):
        track(tmp_path, database)
    assert not database.exists()
