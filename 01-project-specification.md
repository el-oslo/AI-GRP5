# 01 — Formal project specification

## 1. Purpose and stakeholders

HousePredict estimates historical residential sale prices from property characteristics. It is an academic demonstration of supervised regression and MLOps, not a professional valuation product. Stakeholders: student/maintainer, professor/evaluator, public demo visitor and implementation agent.

## 2. Scope

Required: dataset ingestion/versioning, exploratory analysis, preprocessing, three regression models, experiment tracking, model validation and promotion, prediction API, web UI, automated tests, container builds, CI/CD, deployment, monitoring and controlled retraining demonstration.

Out of scope: real-time property feeds, Madagascar-specific valuation, authentication for public prediction, payment, mobile apps, Kubernetes, GPU training, automated unreviewed model promotion and guaranteed accuracy. Optional: Random Forest, advanced explainability, Grafana, managed AWS infrastructure.

## 3. Dataset and inputs

Use Ames Housing (candidate: <https://www.openml.org/d/42165>). Verify actual version, labeled row count and naming; original Ames has 2,930 observations but distributed variants differ. Target `SalePrice` in historical USD. Proposed canonical input fields below; map to verified source names and document any changes.

| Field        | Meaning                  | Type / constraint                         |
|--------------|--------------------------|-------------------------------------------|
| GrLivArea    | Above-ground living area | positive square feet                      |
| OverallQual  | Overall quality          | integer 1–10                              |
| YearBuilt    | Construction year        | integer, within documented dataset bounds |
| BedroomAbvGr | Above-ground bedrooms    | nonnegative integer                       |
| FullBath     | Full bathrooms           | nonnegative integer                       |
| GarageCars   | Garage capacity          | nonnegative integer                       |
| Neighborhood | Neighborhood             | string from published dataset categories  |
| LotArea      | Lot area                 | positive square feet                      |
| TotalBsmtSF  | Basement area            | nonnegative square feet                   |

UI may accept m² and convert using 1 m² = 10.7639104167 ft². No target or post-sale information may be used as input. Publish supported ranges and categories after dataset inspection. Missing values in training data are handled by fitted preprocessing; public required fields must be supplied.

## 4. Functional requirements and acceptance

| ID    | Requirement                 | Acceptance evidence                                                                                     |
|-------|-----------------------------|---------------------------------------------------------------------------------------------------------|
| FR-01 | Acquire and version dataset | DVC-tracked data, source metadata, checksum, reproducible retrieval                                     |
| FR-02 | Explore and validate data   | Notebook with distributions, missingness, target and leakage review; validation script                  |
| FR-03 | Train models                | Linear Regression, Decision Tree Regressor, MLPRegressor; repeatable training command                   |
| FR-04 | Track experiments           | MLflow runs with params, metrics, seed, data/code identifiers and artifacts                             |
| FR-05 | Select and promote model    | Validation comparison, held-out test report, approved version and digest                                |
| FR-06 | Serve predictions           | Valid request returns finite USD estimate and model version; invalid request returns validation error   |
| FR-07 | Public UI                   | Form, units, predict action, result, model info, error handling and educational disclaimer              |
| FR-08 | Monitor                     | Timestamped inference records, drift/data quality report and documented simulated drift scenario        |
| FR-09 | Automate delivery           | CI tests, immutable image build/publish, authorized deployment and smoke test                           |
| FR-10 | Retrain                     | Versioned new data triggers controlled rerun; candidate compared with incumbent; no automatic promotion |
| FR-11 | Document                    | Setup, training, deployment, monitoring, rollback and demo instructions verified locally                |

## 5. User journey

Visitor opens HTTPS URL, reads scope disclaimer, enters supported property characteristics, submits, receives estimated price and model version. Invalid inputs produce actionable messages. Service failure produces a retryable error, not a fabricated estimate. Maintainer can inspect experiments and reports privately, retrain and approve a model release.

## 6. Success criteria

All mandatory requirements have evidence. Public URL works from an external browser after authorized deployment. A clean checkout can retrieve data and reproduce the pipeline with documented prerequisites. Model comparison includes a simple baseline and honest held-out results. Monitoring distinguishes drift from accuracy degradation; actual accuracy requires true sale prices. No arbitrary accuracy target is promised before dataset inspection.
