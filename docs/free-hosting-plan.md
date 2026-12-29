# Free hosting plan for HousePredict

## Goal

Serve the public static user interface from a Hugging Face Static Space and run Python inference as Vercel Functions on the Hobby plan. Keep the intended recurring hosting cost at $0. Vercel’s monthly usage caps still apply. Hobby functions may stop serving until the allowance resets when a cap is reached. Confirm current plan terms, eligibility and usage before deployment.

Hugging Face serves static files without a compute runtime. Vercel’s Python runtime supports ASGI applications, including the project’s FastAPI app. The browser will send feature inputs to the Vercel API, so predictions use the current Python model pipeline and feature processing.

## Proposed request path

```text
Visitor browser
  ├── GET static page and assets from Hugging Face Static Space
  └── POST nine validated features to Vercel Function
          ├── verify bundled model manifest and SHA-256 at startup
          ├── run the existing scikit-learn pipeline
          └── return price, currency, model version and request ID
```

The Vercel project must allow only the final Space origin through CORS. The Space origin and Vercel API URL are public configuration values, not secrets. Do not place Hub or Vercel tokens in frontend assets. Do not log submitted property inputs.

## Work by stage

### A. Confirm free-plan and publication constraints

1. Confirm the Vercel project is eligible for Hobby use, including its personal and noncommercial terms.
2. Confirm that both providers’ current free-plan limits and sleep/availability behavior meet the course demo needs.
3. Confirm author/source terms permit publishing the application code and the derived trained model. Public Spaces expose source and model assets. Keep the trained artifact private until terms and promotion are cleared.
4. Confirm whether a default `hf.space` origin and a Vercel `vercel.app` domain are acceptable. A custom domain is not required for the initial path.
5. Do not add paid plans, paid storage, custom domains, or usage extensions.

### B. Create a small Vercel API adapter

1. Add a Vercel Python entry point that exposes the existing FastAPI app as an ASGI function.
2. Add a serving-only dependency file. Pin FastAPI, Pydantic, scikit-learn, NumPy, SciPy, pandas, and joblib to versions tested on Linux Python 3.11. Exclude MLflow, DVC, Matplotlib, Jupyter and Streamlit from the function bundle.
3. Add an exact-origin CORS allowlist. Reject browser origins that are not the configured Hugging Face Space origin. Do not use wildcard origins with credentialed requests.
4. Preserve the current prediction and schema endpoints. Do not expose training, registry administration, health details or raw errors. Keep startup free of training or data acquisition.
5. Bundle one immutable, explicitly approved model artifact and manifest with the API release. Verify SHA-256 before deserialization. Reject pending model metadata in the production environment.
6. Check the complete function bundle against current Vercel size limits. Record cold-start and warm inference timings. If the artifact plus dependencies exceeds Hobby limits, stop and revise the package before deployment.

### C. Build the Hugging Face static frontend

1. Add a Space-specific static directory with HTML, CSS and JavaScript and Space metadata using `sdk: static`.
2. Keep the nine fields, units, categories, bounds, historical USD scope and educational notice consistent with the shared Python schema.
3. Configure the Vercel API base URL as a public build-time setting. The browser submits only validated form data and displays the returned model version and price.
4. Add accessible pending, validation, network failure and server error states. Explain when a free-tier function is unavailable so visitors do not mistake that for a model estimate.
5. Retain the existing Streamlit interface for local coursework and container deployment.

### D. Test locally and in CI

1. Unit test CORS preflight, allowed and disallowed origins, all request validation cases, missing model, digest mismatch, finite and nonnegative output checks, and generic server errors.
2. Test the static page with a local HTTP server and a stub API. Verify form validation, request shape, loading state, returned prediction, model version, timeout, and unavailable API feedback.
3. Run an integration test against the Python API with the trusted fixture artifact.
4. Add a Linux Python 3.11 CI job that installs only serving dependencies, runs API and frontend tests, checks bundle size, and runs Vercel build validation.
5. Test a single approved artifact digest across build, API manifest and release record. Never use a mutable model alias.
6. Validate the Space metadata and perform a local static build or preview. Verify the configured browser origin matches the CORS allowlist exactly.

### E. Stage and publish manually

1. Wait for passing CI and explicit production model approval.
2. Deploy the API to a Vercel Hobby project from the approved commit. Confirm no paid product, plan or add-on is selected. Check deployment output and function logs for secrets or submitted inputs.
3. Create or update the Hugging Face Static Space from the approved frontend commit. Confirm it is public only after the source and derived model publication review.
4. Test the public UI from a separate browser. Verify a valid prediction, invalid values, API cold start, an unavailable API, and the model version/digest.
5. Check usage dashboards after the demo. Record observed limits and whether the Space slept or the API was paused.
6. Document rollback by restoring the previous Vercel deployment and previous Space commit. Test rollback before calling delivery complete.

## Acceptance criteria

- Both services run on their free plans without paid add-ons, domains, storage or hardware.
- The Vercel API function stays within Hobby bundle, duration, memory and monthly usage limits for the observed demo.
- A prediction from the browser matches the existing Python API behavior and returns the same model version.
- CORS accepts the exact Space origin and rejects other browser origins.
- Digest and approval checks run before predictions can be served.
- CI passes and public HTTPS smoke checks confirm valid and invalid request behavior.
- Usage-limit, sleep, cold-start and release-rollback behavior are documented with observed evidence.

## Open status

- Architecture plan only. No Vercel project, Hugging Face Space, token, secret, deployment, paid resource or public model release has been created.
- Vercel Hobby project eligibility, both providers’ current quotas, source publication terms, explicit model approval, and artifact deployment permission remain to be confirmed before publishing.
- Hosted CI and public rollback remain unverified until the accounts and approved release are available.

## Provider references

- [Vercel Python Functions](https://vercel.com/docs/functions/runtimes/python)
- [Vercel Hobby plan](https://vercel.com/docs/plans/hobby)
- [Vercel Function limits](https://vercel.com/docs/functions/limitations)
- [Hugging Face Static Spaces](https://huggingface.co/docs/hub/spaces-sdks-static)
- [Hugging Face Spaces overview](https://huggingface.co/docs/hub/spaces-overview)
