# 04 — Implementation milestones

Indicative four-week plan; milestones are dependency gates, not guaranteed dates. Agent may work faster but must not skip evidence or approval gates.

| Milestone        | Timing | Work and exit criteria                                                                                                                                                                |
|------------------|--------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| M0 — Bootstrap   | Week 1 | Inspect repo, verify dataset/version/license/schema, confirm assumptions, create environment and decision log. Exit: source manifest and runnable setup.                              |
| M1 — Data        | Week 1 | Ingest, validate, EDA, split, preprocessing. Exit: versioned dataset, notebook, split manifest and leakage tests.                                                                     |
| M2 — Models      | Week 1 | Baseline, linear, tree, MLP; CV comparison and selected model test evaluation. Exit: actual metrics, plots, trusted pipeline and manifest; promotion decision recorded.               |
| M3 — MLOps       | Week 2 | DVC pipeline and remote configuration, MLflow tracking/registry. Exit: clean reproduction, traceable runs, approved version or explicit approval blocker.                             |
| M4 — Application | Week 3 | FastAPI, Streamlit, shared schema, prediction and error handling. Exit: local end-to-end demo and API tests.                                                                          |
| M5 — Delivery    | Week 3 | Docker, Compose, CI/CD, GHCR and Caddy. Exit: green CI, local container smoke test, approved public deployment and rollback verification or documented external blocker.              |
| M6 — Monitoring  | Week 4 | Inference logging, Evidently reports, simulated shift, controlled retraining. Exit: baseline and shifted reports, insufficient-data behavior, candidate comparison and approval gate. |
| M7 — Handover    | Week 4 | Complete docs, student exercises, model card, demo and traceability. Exit: all mandatory requirements verified or explicitly blocked.                                                 |

## Milestone verification commands

Implement and document exact equivalents of these proposed commands; adapt to actual package layout.

``` bash
python -m venv .venv
pip install -r requirements.txt
dvc pull
dvc repro
pytest -q
docker compose -f deploy/compose.yaml up --build -d
curl -f http://localhost:8000/ready
python monitoring/generate_report.py --help
```

Local API port may be exposed through a development-only override; production must keep internal services private. Document platform-specific activation and setup. No command above has been executed against an implementation yet.

## Final acceptance checklist

- [ ] Dataset provenance, terms, schema and version recorded (FR-01).
- [ ] EDA and validation, leakage-safe split and preprocessing (FR-02).
- [ ] Baseline and three required trained candidates (FR-03).
- [ ] MLflow runs, actual metrics and artifacts (FR-04).
- [ ] Approved model, manifest and held-out evaluation (FR-05).
- [ ] API and UI tested end to end (FR-06, FR-07).
- [ ] Monitoring reports, real/synthetic separation and limitations (FR-08).
- [ ] CI, immutable images, deployment smoke test and rollback (FR-09).
- [ ] Controlled retraining demonstration (FR-10).
- [ ] Documentation and educational exercises (FR-11).
- [ ] Public HTTPS URL externally verified, or explicitly marked blocked pending authorization/infrastructure.

## Demo script

Show dataset version and DVC graph; compare MLflow runs and explain model selection; open public UI and submit a valid prediction; show invalid request behavior; inspect CI and deployed image/model version; generate a labeled simulated drift report; explain retraining approval and rollback. Use actual outputs, not fabricated screenshots or metrics.

## Handover report

Provide repository URL, release commit, model version/digest, public URL if deployed, test results, reproducibility instructions, monitoring report paths, known limitations, unresolved blockers and requirement-to-evidence mapping. Do not mark blocked items as passed. Include a short student-facing explanation of each major component.
