# HousePredict MLOps — Agent handover

Status: proposed specification, not an implemented system.

## Mission

Build a public educational house-price estimator and demonstrate a reproducible end-to-end MLOps lifecycle. The professor's example identifies DVC, scikit-learn, MLflow, FastAPI, GitHub, Docker, deployment and Evidently. GitHub Actions, Streamlit, GHCR and VPS/Caddy are proposed implementation choices; AWS ECS is an alternative if mandated.

## Reading order

1.  `AGENTS.md` — implementation instructions and decision gates.
2.  `01-project-specification.md` — scope and functional acceptance criteria.
3.  `02-learning-objectives.md` — educational outcomes.
4.  `03-technical-requirements.md` — architecture, contracts and operational requirements.
5.  `04-implementation-milestones.md` — execution sequence and definition of done.

## Defaults requiring confirmation

- Public educational demo, no user accounts or commercial valuation claims.
- Ames Housing, historical US dollars; exact source version/schema must be verified before coding.
- Python 3.11, CPU training, three required models plus optional fourth.
- VPS deployment with Docker Compose and Caddy; hosting credentials, domain, DVC remote and budget are not supplied. Do not purchase services or publish externally without authorization.
- Four-week indicative schedule; no fixed submission date supplied.

No code, dataset, trained model, hosting account or live service is included in this handover.

## Local coursework setup on Windows

Use Python 3.11 and run the commands from the repository root. Docker is used for the M5 smoke test in GitHub Actions and for deployment. The current dependency snapshot covers the Windows data and test stack.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

For the workspace-local Python 3.11 environment created during bootstrap, the interpreter path is `.\.venv\py311\Scripts\python.exe`. See [dataset provenance and usage terms](docs/dataset-source.md).

## Prepare data and run tests

```powershell
$python = '.\.venv\Scripts\python.exe' # Use .venv\py311\Scripts\python.exe for the bootstrap environment.
& $python -m src.housepredict.data acquire
& $python -m src.housepredict.data prepare
& $python -m pytest -q
```

The acquisition command retrieves the original journal file and checks its SHA-256. The DVC pointer records the same file for local versioning. A clean checkout can retrieve it directly from the journal. A shared DVC remote is pending.

Preparation writes `development.csv`, `test.csv`, and `split.json` under `data/processed`. Open [the EDA notebook](notebooks/01-ames-eda.ipynb) with the Python 3.11 kernel after preparation. Use the development partition for exploration and tuning. Keep the test partition for the final model evaluation.

## Reproduce the development comparison and inspect MLflow

Use an activated Python 3.11 environment so DVC can resolve the same `python` executable for each stage. On Windows, prepending the environment's `Scripts` folder to `PATH` also works.

```powershell
python -m pip install -r requirements-tracking.txt
python -m src.housepredict.data acquire
dvc repro
dvc dag
```

`dvc repro` prepares the pinned source and writes the five-fold development comparison to `artifacts/dvc/development-cv.json`. The held-out evaluation is a separate explicit command documented in the [selection protocol](docs/model-selection.md). See the [recorded M2 results](docs/m2-model-comparison.md).

With the verified local M2 artifact and manifest under `artifacts/m2`, import the completed evaluation and open the loopback tracking UI:

```powershell
python -m src.housepredict.tracking
mlflow server --backend-store-uri sqlite:///artifacts/mlflow.db --host 127.0.0.1 --port 5000
```

Open `http://127.0.0.1:5000` and select **HousePredict**. Compare the runs by CV RMSE. The approved release will need a registry version linked to the verified model digest. The registry is pending approval, and remote dataset access is pending authorized storage and source terms.

## Run the local prediction demo

From the repository root, use the Python 3.11 environment in two terminals. Install the app dependencies once.

```powershell
python -m pip install -r requirements-app.txt
$env:HOUSEPREDICT_MODEL_SHA256 = '3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8'
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

The example digest is from the verified M2 run. The API expects its local candidate and manifest under `artifacts/m2`. Set the paths using the variables in `.env.example` if your authorized artifact is stored elsewhere. Use the digest from the trusted run record.

```powershell
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8080
```

Open `http://127.0.0.1:8080` and submit the form. The project Streamlit config disables usage statistics and uses loopback by default. Choose another port only if 8080 is already in use. The API accepts square feet, uses the fitted preprocessing pipeline, and returns a price in historical USD. The candidate is for local coursework. The approved metrics endpoint returns 503 while the release remains pending.

```powershell
$request = @{
  GrLivArea = 1600; OverallQual = 7; YearBuilt = 2005; BedroomAbvGr = 3
  FullBath = 2; GarageCars = 2; Neighborhood = 'NAmes'; LotArea = 8500; TotalBsmtSF = 900
}
Invoke-RestMethod http://127.0.0.1:8000/ready
Invoke-RestMethod http://127.0.0.1:8000/api/v1/predict -Method Post -ContentType 'application/json' -Body ($request | ConvertTo-Json)
python -m pytest -q
```

See the [delivery and rollback runbook](docs/deployment.md) for the GitHub Actions container check and the authorized VPS release procedure.

## Référence de l’API

Le service FastAPI de `backend/app.py` écoute sur `http://127.0.0.1:8000` dans la démo locale. Il n’a aucune authentification. Dans le déploiement VPS, Caddy renvoie 404 pour `/api`, `/api/*`, `/health`, `/ready`, `/docs`, `/redoc` et `/openapi.json` ; seul le frontend Streamlit est public, et il appelle l’API par le réseau interne.

| Méthode | Chemin | Rôle | Codes de statut |
| --- | --- | --- | --- |
| GET | `/health` | Vérifier que le processus fonctionne | 200 |
| GET | `/ready` | Vérifier qu’un modèle validé est chargé | 200, 503 |
| POST | `/api/v1/predict` | Estimer un prix de vente | 200, 422, 500, 503 |
| GET | `/api/v1/model/info` | Décrire le modèle et ses entrées | 200, 503 |
| GET | `/api/v1/model/metrics` | Renvoyer les métriques d’évaluation du modèle approuvé | 200, 503 |
| GET | `/docs` | Swagger UI (généré par FastAPI) | 200 |
| GET | `/redoc` | ReDoc (généré par FastAPI) | 200 |
| GET | `/openapi.json` | Schéma OpenAPI (généré par FastAPI) | 200 |

Les pages `/docs` et `/redoc` chargent leurs scripts depuis un CDN public : le navigateur a donc besoin d’un accès à Internet.

### GET /health

Renvoie toujours `{"status": "ok"}` tant que le service fonctionne, même si aucun modèle n’est chargé.

### GET /ready

Renvoie `{"status": "ready"}` lorsque le modèle est chargé. Sinon, renvoie 503 avec `{"detail": "Model unavailable"}`.

Le modèle est chargé une seule fois au démarrage. Il reste indisponible si `HOUSEPREDICT_MODEL_SHA256` n’est pas définie, si la vérification des fichiers échoue, ou si `HOUSEPREDICT_REQUIRE_APPROVED=1` et que le modèle n’est pas approuvé. Redémarrez le service après avoir corrigé la configuration.

### POST /api/v1/predict

Envoyez un objet JSON contenant les neuf champs. Les champs supplémentaires sont refusés. Le typage est strict : les nombres envoyés sous forme de chaînes, les booléens, `null`, l’infini et `NaN` sont refusés, et les champs entiers n’acceptent pas les décimaux comme `7.0`.

| Champ | Type | Valeurs acceptées | Description |
| --- | --- | --- | --- |
| `GrLivArea` | nombre | 334 à 5642 | Surface habitable hors sous-sol (pi²) |
| `OverallQual` | entier | 1 à 10 | Qualité générale |
| `YearBuilt` | entier | 1872 à 2010 | Année de construction |
| `BedroomAbvGr` | entier | 0 à 8 | Chambres hors sous-sol |
| `FullBath` | entier | 0 à 4 | Salles de bain complètes |
| `GarageCars` | entier | 0 à 5 | Capacité du garage (voitures) |
| `Neighborhood` | chaîne | Voir la liste ci-dessous | Quartier d’Ames |
| `LotArea` | nombre | 1300 à 215245 | Surface du terrain (pi²) |
| `TotalBsmtSF` | nombre | 0 à 6110 | Surface du sous-sol (pi²) |

Quartiers : `Blmngtn`, `Blueste`, `BrDale`, `BrkSide`, `ClearCr`, `CollgCr`, `Crawfor`, `Edwards`, `Gilbert`, `Greens`, `GrnHill`, `IDOTRR`, `Landmrk`, `MeadowV`, `Mitchel`, `NAmes`, `NPkVill`, `NWAmes`, `NoRidge`, `NridgHt`, `OldTown`, `SWISU`, `Sawyer`, `SawyerW`, `Somerst`, `StoneBr`, `Timber`, `Veenker`.

Requête (syntaxe Bash ; un exemple PowerShell figure plus haut, dans la section « Run the local prediction demo ») :

```bash
curl -X POST http://127.0.0.1:8000/api/v1/predict \
  -H 'Content-Type: application/json' \
  -d '{"GrLivArea":1600,"OverallQual":7,"YearBuilt":2005,"BedroomAbvGr":3,"FullBath":2,"GarageCars":2,"Neighborhood":"NAmes","LotArea":8500,"TotalBsmtSF":900}'
```

Réponse 200 (valeurs fictives) :

```json
{
  "prediction_usd": 200000.0,
  "currency": "USD",
  "model_version": "example-version",
  "request_id": "00000000-0000-0000-0000-000000000000"
}
```

Erreurs :

- 422 : corps invalide. `detail` est une liste d’objets avec `loc`, `msg` et `type` ; les valeurs envoyées ne sont pas renvoyées dans des champs distincts. La validation a lieu avant la vérification du modèle.
- 503 : `{"detail": "Model unavailable"}`.
- 500 : `{"detail": "Prediction failed"}`, par exemple lorsque le modèle produit un prix négatif ou non fini.

### GET /api/v1/model/info

Renvoie les champs suivants :

- `model_version`, `algorithm`, `approval_status` : issus du manifeste du modèle.
- `schema_version` : actuellement `"1"`.
- `scope` : les données couvertes par le modèle (Ames, Iowa, 2006–2010, dollars de l’époque).
- `inputs` : une entrée par champ, avec son titre, son type et ses limites (`enum` pour `Neighborhood`).

Renvoie 503 si aucun modèle n’est chargé.

### GET /api/v1/model/metrics

Renvoie `model_version`, `development_cv` et `held_out_test` depuis le manifeste. Renvoie 503 avec `Model unavailable` si aucun modèle n’est chargé, ou `Approved evaluation metrics unavailable` si `approval_status` ne vaut pas `approved`.
