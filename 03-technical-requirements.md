# 03 — Technical requirements

## 1. Architecture and stack

Python 3.11; pandas, NumPy, scikit-learn, Jupyter, Matplotlib; DVC; MLflow; FastAPI/Pydantic; Streamlit; pytest; GitHub Actions; Docker/Compose; GHCR; Caddy; Evidently. Use MLPRegressor to avoid a second deep-learning runtime. PostgreSQL is optional; SQLite with persistent volumes is acceptable for a single-instance educational deployment. Pin compatible versions after testing, not speculative version numbers.

``` mermaid
flowchart TD
  D[Dataset / DVC remote] --> P[Validate and split]
  P --> T[Train and cross-validate]
  T --> M[MLflow tracking and registry]
  M --> G[Evaluation and approval gate]
  G --> A[Trusted versioned model artifact]
  A --> B[GitHub Actions tests and image build]
  B --> R[GHCR]
  R --> V[VPS Docker Compose]
  U[Public user] --> C[Caddy HTTPS]
  C --> S[Streamlit]
  S --> F[FastAPI inference]
  V -. deploys .-> S
  V -. deploys .-> F
  F --> L[Inference logs]
  L --> E[Evidently reports]
  P --> E
  E -. reviewed feedback .-> T
```

## 2. Repository layout

    .github/workflows/{ci,cd}.yml
    AGENTS.md
    README.md
    requirements.in
    requirements.txt
    params.yaml
    dvc.yaml
    dvc.lock
    data/{raw,processed,reference}/
    notebooks/
    src/housepredict/{data,training,inference}/
    backend/{app,tests,Dockerfile}/
    frontend/{app.py,Dockerfile}/
    monitoring/{generate_report.py,reports}/
    deploy/{compose.yaml,Caddyfile}/
    tests/
    docs/

Use a single shared feature schema and prediction implementation. Adjust paths if necessary and document them. Do not commit large artifacts or private logs; commit DVC metadata and lockfiles.

## 3. Data and training

- Validate schema, target positivity, missingness, duplicate policy, category types and units. Exclude IDs and leakage features. Record exclusions. If repeated properties exist, group splits by property identifier before dropping it.
- Default split: 80% development, 20% untouched test, seed 42. Use five-fold cross-validation on development data (group-aware if necessary). If temporal evaluation is chosen, document the reason and use chronological splits consistently. Never tune on test results.
- Baseline: DummyRegressor(strategy='median'). Required candidates: LinearRegression, DecisionTreeRegressor, MLPRegressor; optional RandomForestRegressor. Use modest predefined search grids, CPU-only. For MLP consider target scaling via TransformedTargetRegressor and inverse-transform predictions to USD. Record convergence warnings.
- Numeric median imputation, categorical most-frequent imputation and OneHotEncoder(handle_unknown='ignore'); scale numeric features for linear/MLP; tree scaling unnecessary. Fit all transforms inside each training fold. Handle missing categories explicitly and test inference parity.
- Primary selection metric: mean CV RMSE in USD; report MAE, R², fold variability and training time. Select lowest CV RMSE among valid candidates; ties favor simpler model. Refit on development set and evaluate once on untouched test set. Proposed promotion gate: beats median baseline on CV RMSE and held-out RMSE, finite outputs, passing tests and explicit approval. If not met, report failure and review; do not repeatedly tune against test set.
- Persist complete fitted pipeline as trusted joblib artifact, plus JSON manifest (model version, algorithm, dataset checksum/version, Git commit, schema version, dependency versions, metrics, artifact SHA-256). No separate independently fitted inference preprocessing.

## 4. DVC and MLflow

DVC stages: ingest (or retrieve), validate, split, train, evaluate. Declare dependencies, parameters and outputs; commit dvc.lock. Use `dvc repro` and `dvc pull` with configured remote. Keep remote credentials outside repository. MLflow records every candidate run, CV metrics, parameters, plots, code/data identifiers and model artifacts. Use persistent local tracking initially; registry backed by supported database. Register approved candidate and record immutable version in release manifest. DVC owns dataset/pipeline artifacts; MLflow owns experiment metadata and registered model lineage. Ensure deployed artifact digest matches approved version; never fetch mutable latest at startup.

## 5. API contract

`POST /api/v1/predict` accepts JSON with nine canonical fields from specification. Example (illustrative; verify neighborhood and ranges):

``` json
{"GrLivArea":1600,"OverallQual":7,"YearBuilt":2005,"BedroomAbvGr":3,"FullBath":2,"GarageCars":2,"Neighborhood":"NAmes","LotArea":8500,"TotalBsmtSF":900}
```

Response example (fictional value):

``` json
{"prediction_usd":245800.0,"currency":"USD","model_version":"1.0.0","request_id":"example-id"}
```

`GET /health` returns liveness; `GET /ready` returns 200 only when validated artifact is loaded, otherwise 503. `GET /api/v1/model/info` returns model/schema version, algorithm, supported inputs and historical scope. `GET /api/v1/model/metrics` returns approved evaluation metrics with split labels. Invalid/missing/extra fields: 422. Unavailable model: 503. Unexpected errors: generic 500 without stack trace. No public training or monitoring endpoint. Validate finite numeric values and bounds; reject unknown public neighborhood values. Do not silently clamp invalid predictions; treat negative/nonfinite output as failure and log it.

## 6. UI and operations

Streamlit calls FastAPI over internal Compose network with timeout and clear errors. Public form uses schema metadata, explicit units and historical USD disclaimer. Disable repeat submissions while pending where practical. Do not require account or collect personal identifiers. Caddy exposes only UI over HTTPS by default; API documentation and monitoring remain private unless explicitly authorized. Use health checks, non-root containers where practical, pinned base images, persistent volumes, log rotation and environment-based configuration. Target CPU-only small VPS; initial planning assumption 2 vCPU/4 GB RAM, verify actual resource usage. No uptime SLA. Apply request size/rate controls at an appropriate proxy or app layer. Keep secrets out of images and logs.

## 7. Monitoring

Log UTC timestamp, request ID, schema/model version, validated features, prediction, latency and status; no IP or personal identifiers in ML records. Keep real and synthetic records separate. Proposed retention 30 days, configurable; document purge. Use held-out development/reference features as fixed reference and recent production batch as current data. Generate Evidently data quality, input drift and prediction drift reports daily or manually; use minimum batch of 100 as a proposed educational threshold, configurable and not a statistical guarantee. Record tests/thresholds and sample counts. If insufficient data, report insufficient evidence. Use a seeded synthetic shift in living area or quality for demonstration, with valid ranges. Do not claim accuracy monitoring without matched true sale prices. If labels later exist, compute MAE/RMSE by model version. Drift prompts review, not automatic retraining or promotion.

## 8. CI/CD and tests

PR/push CI: lint, unit tests, schema and preprocessing tests, API integration tests with trusted fixture, deterministic training smoke test, UI smoke test where practical. Test missing/invalid inputs, unknown categories, serialization parity, readiness, model manifest/digest and monitoring empty/small/shifted batches. Keep full training a separate manual or data-change workflow. CD on approved release: retrieve exact approved artifact, verify digest, build immutable image tagged by commit/release, publish GHCR, deploy via authorized SSH or equivalent, smoke test HTTPS and readiness, rollback on failure to previous image/model pair. Do not expose deployment secrets to untrusted PRs. Record exact commands and results. Target p95 API inference latency below 1 second for 100 sequential valid requests on chosen host after warmup; report measured hardware and failures rather than claiming an SLA.

## 9. Configuration and documentation

Provide `.env.example`, dependency lock, data/model manifests, model card, architecture diagram, API examples, local setup and deployment/rollback runbook. External prerequisites: GitHub repository, DVC remote, registry access, hosting account, DNS/domain and authorized credentials. If absent, deliver local Compose and deployment workflow with explicit blocked status. Documentation references: <https://dvc.org/doc> ; <https://mlflow.org/docs/latest/> ; <https://scikit-learn.org/stable/> ; <https://fastapi.tiangolo.com/> ; <https://docs.streamlit.io/> ; <https://docs.evidentlyai.com/> . Verify installed-version APIs during implementation.
