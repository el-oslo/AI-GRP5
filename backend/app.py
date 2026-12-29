"""HousePredict inference API."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.housepredict.inference import LoadedModel, load_model
from src.housepredict.schema import PredictionInput, SCHEMA_VERSION, input_metadata

logger = logging.getLogger(__name__)


def parse_origins(value: str) -> list[str]:
    """Read a comma-separated list of exact browser origins. Wildcards are refused."""
    origins = [item.strip() for item in value.split(",") if item.strip()]
    for origin in origins:
        parts = urlsplit(origin)
        if "*" in origin or parts.scheme not in ("http", "https") or origin != f"{parts.scheme}://{parts.netloc}":
            raise ValueError(f"Not an exact origin: {origin}")
    return origins


# Set only where browsers call the API directly. Compose keeps the API private behind Streamlit.
ALLOWED_ORIGINS = parse_origins(os.environ.get("HOUSEPREDICT_ALLOWED_ORIGINS", ""))
PUBLIC_API = os.environ.get("HOUSEPREDICT_PUBLIC_API") == "1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = None
    digest = os.environ.get("HOUSEPREDICT_MODEL_SHA256")
    if digest:
        try:
            model = load_model(
                Path(os.environ.get("HOUSEPREDICT_MANIFEST", "artifacts/m2/manifest.json")),
                Path(os.environ.get("HOUSEPREDICT_MODEL", "artifacts/m2/candidate.joblib")),
                digest,
            )
            if (
                os.getenv("HOUSEPREDICT_REQUIRE_APPROVED") == "1"
                and model.manifest["approval_status"] != "approved"
            ):
                raise ValueError("This environment requires an approved model")
            app.state.model = model
        except Exception:
            logger.exception("HousePredict model failed startup verification")
    yield


app = FastAPI(
    title="HousePredict",
    lifespan=lifespan,
    openapi_url=None if PUBLIC_API else "/openapi.json",
)
if ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
    detail = [
        {"loc": item["loc"], "msg": item["msg"], "type": item["type"]}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


class PredictionResponse(BaseModel):
    prediction_usd: float
    currency: str = "USD"
    model_version: str
    request_id: str


def require_model(request: Request) -> LoadedModel:
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Model unavailable")
    return model


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def readiness(request: Request) -> dict[str, str]:
    require_model(request)
    return {"status": "ready"}


@app.post("/api/v1/predict", response_model=PredictionResponse)
def predict(inputs: PredictionInput, request: Request) -> PredictionResponse:
    model = require_model(request)
    request_id = str(uuid4())
    try:
        value = model.predict(inputs)
    except Exception:
        logger.exception("Prediction failed for request %s", request_id)
        raise HTTPException(status_code=500, detail="Prediction failed") from None
    return PredictionResponse(
        prediction_usd=value, model_version=model.manifest["model_version"], request_id=request_id
    )


@app.get("/api/v1/model/info")
def info(request: Request) -> dict:
    manifest = require_model(request).manifest
    return {
        "model_version": manifest["model_version"],
        "algorithm": manifest["algorithm"],
        "approval_status": manifest["approval_status"],
        "schema_version": SCHEMA_VERSION,
        "scope": "Residential sales in Ames, Iowa, 2006–2010. Prices are historical USD.",
        "inputs": input_metadata(),
    }


@app.get("/api/v1/model/metrics")
def metrics(request: Request) -> dict:
    manifest = require_model(request).manifest
    if manifest["approval_status"] != "approved":
        raise HTTPException(status_code=503, detail="Approved evaluation metrics unavailable")
    return {
        "model_version": manifest["model_version"],
        "development_cv": manifest["development_cv"],
        "held_out_test": manifest["held_out_test"],
    }


# Last, so the routes above take precedence. Unset for Compose, where Streamlit is the interface.
if PAGE_DIR := os.environ.get("HOUSEPREDICT_PAGE_DIR"):
    app.mount("/", StaticFiles(directory=PAGE_DIR, html=True), name="page")
