"""Load a locally trusted fitted pipeline and validate prediction outputs."""

import hashlib
import io
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import joblib
import pandas as pd

from .schema import PredictionInput, SCHEMA_VERSION


class Predictor(Protocol):
    def predict(self, data: pd.DataFrame): ...


@dataclass(frozen=True)
class LoadedModel:
    pipeline: Predictor
    manifest: dict

    def predict(self, inputs: PredictionInput) -> float:
        output = self.pipeline.predict(pd.DataFrame([inputs.model_dump()]))
        value = float(output[0])
        if not math.isfinite(value) or value < 0:
            raise ValueError("Model produced an invalid price")
        return value


def load_model(manifest_path: Path, artifact_path: Path, trusted_digest: str) -> LoadedModel:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["schema_version"] != SCHEMA_VERSION:
        raise ValueError("Incompatible prediction schema")
    if any(not isinstance(manifest[key], str) or not manifest[key] for key in (
        "model_version", "algorithm", "approval_status",
    )):
        raise ValueError("Invalid model metadata")
    payload = artifact_path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != trusted_digest or manifest["artifact_sha256"] != trusted_digest:
        raise ValueError("Model artifact SHA-256 does not match the configured digest")
    pipeline = joblib.load(io.BytesIO(payload))
    if not callable(getattr(pipeline, "predict", None)):
        raise ValueError("Artifact has no prediction method")
    return LoadedModel(pipeline, manifest)
