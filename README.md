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
