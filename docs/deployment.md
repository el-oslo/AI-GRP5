# Delivery and rollback

M5 uses GitHub Actions for Linux tests, image builds and the Compose smoke test. The runner creates a disposable constant-price fixture and tests API readiness, prediction, validation, the Streamlit form and Caddy's public routing. Docker is required on the runner and deployment host. Windows development continues in the Python environment.

## Before publishing

Confirm the authorized GitHub repository, GHCR package visibility, VPS, domain and budget. Resolve source publication terms and record explicit production model approval. Configure reviewers for the GitHub `registry` and `production` environments. Keep the deployment account and private registry credentials on the host or in the appropriate environment secrets.

1. Confirm CI passed for the intended commit.
2. Run **Delivery → publish** from that commit. The workflow tags the two app images with the commit SHA and reports their registry digests. The images contain serving code and dependencies.
3. Install the checked-in `deploy` files in `~/housepredict/deploy` on the authorized VPS. Provision DNS and inbound TCP ports 80 and 443 for Caddy. The API and Streamlit services use Compose's internal network. The public proxy routes UI traffic and limits request size to 1 MB.

## Stage and deploy an approved release

Place the approved `candidate.joblib` and approved `manifest.json` in a versioned directory readable by container UID 10001. Verify the model file against the trusted SHA-256 from the approval record before staging. Keep the versioned directory and both GHCR digests available for rollback.

Create `~/housepredict/deploy/releases/<release-id>.env` from `deploy/release.env.example`. Use digest references for both images and an absolute `MODEL_DIR`. The backend verifies its configured digest before serving and requires approved metadata.

For GitHub deployment, set production variables `HOUSEPREDICT_SSH_HOST` and `HOUSEPREDICT_SSH_USER` and secrets `HOUSEPREDICT_SSH_KEY` and `HOUSEPREDICT_SSH_KNOWN_HOSTS`. Run **Delivery → deploy** with the staged release ID. An authorized operator can also run the same command directly on the VPS:

```bash
bash ~/housepredict/deploy/release.sh release-id
```

The script waits for container health, checks backend readiness within Compose, and verifies the UI's HTTPS health endpoint. After success, it records the current release ID. On failure it tries the previous staged release and exits with failure so the delivery run surfaces the incident. A first deployment has no previous release to restore.

To roll back manually, rerun the same command with the previous release ID. Verify the HTTPS page from a separate browser, submit a prediction, and compare the displayed model version with the intended release. Record warmed p95 inference latency for 100 valid sequential requests on the chosen host.

The hosted CI run, registry publish, VPS deployment, external verification and real rollback remain pending. The local GitHub CLI reported an invalid authentication token. Public hosting and promotion still require authorization.
