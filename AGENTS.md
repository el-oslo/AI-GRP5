# Implementation agent instructions

## Working agreement

Read all specifications before editing. Inspect existing repository and environment; preserve existing work. Implement milestones in order, in small reviewable changes. Maintain `docs/implementation-log.md` with decisions, commands, results, deviations and unresolved blockers. Do not claim tests, deployment or model metrics that were not actually observed.

## Mandatory gates

- M0: verify dataset availability, license/terms, schema, runtime compatibility and deployment constraints. Record exact dataset identifier, version, checksum, source URL and feature mapping. Ask only for unresolved decisions that materially block work.
- Before training: freeze split policy, metric and model-selection rules; fit transformations only on training folds.
- Before promotion: compare candidates on validation data, evaluate selected candidate once on untouched test data, record results and obtain approval for production promotion.
- Before deployment: confirm hosting target, authorized credentials, domain and cost constraints. Never create paid resources or expose private services without approval.

## Implementation rules

Use simple, typed, modular Python. Prefer scikit-learn Pipeline and ColumnTransformer; avoid unnecessary abstractions. Keep training separate from inference. Never train on API startup or on public requests. Use deterministic seeds where supported and pin tested dependencies. No secrets, raw production logs or credentials in Git. Only deserialize trusted model artifacts; verify artifact digest before packaging/loading. Do not silently substitute synthetic training data if acquisition fails.

Build a working vertical slice before optional features. Use local services and documented fixtures when external credentials are unavailable. Mark external deployment as blocked rather than complete. Simulated monitoring traffic must be labeled and kept separate from real traffic.

## Reporting at each milestone

Report completed requirements, changed files, exact verification commands, actual outcomes, remaining risks and next steps. Explain ML decisions in plain language for a beginner. Provide runnable examples and keep notebooks educational, but make scripts the canonical reproducible implementation.

## Priority

Mandatory requirements in the specifications override optional enhancements. If documents conflict, record the conflict and request clarification rather than silently changing scope.
