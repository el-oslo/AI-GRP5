# Share the app with your professor on Vercel

One Docker container serves the page and the prediction API from the same Vercel address. Vercel blocks everyone who doesn't have access or your private link. The Streamlit and Compose setup still works for local use.

**Nothing has been published.** These steps follow Vercel's documentation as of 29 December 2026 and haven't been tried on a real account. [Container support](https://vercel.com/docs/functions/container-images) is in beta.

## Conditions

- **Model approval:** done. The approved model was signed off on 29 December 2026, and `artifacts/m2/manifest.json` records it. A changed model needs a new approval, because the build and the API refuse any other status.
- **Known limit:** some unusual combinations get odd prices, or a message that the model couldn't give a sensible price.
- **Dataset terms:** the working basis is teaching use for a short graded demo. Keep the site, the data, the model file and the code repository private. Share the link only with your professor, and take the site down after grading. The page credits the source and asks search engines not to index it.

## Try it locally

Run this from the repository root with the Python 3.11 environment active, then open `http://127.0.0.1:8000`.

```powershell
$digest = '3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8'
python deploy/build_release.py --digest $digest
$env:HOUSEPREDICT_MODEL_SHA256 = $digest
$env:HOUSEPREDICT_PAGE_DIR = 'dist/vercel-api/page'
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

## Publish

1. Create an empty project on Vercel's free Hobby plan.
2. **Before deploying,** open the project's **Settings > Deployment Protection**. Turn on **Vercel Authentication** and choose **All Deployments**. The standard option leaves the main address public.
3. Add two production environment variables: `HOUSEPREDICT_MODEL_SHA256` with `3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8`, and `PORT` with `8000`.
4. Build the release folder:

   ```powershell
   python deploy/build_release.py --digest 3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8
   ```

5. From inside `dist/vercel-api`, run `npx vercel@latest deploy --prod` and link it to that project.
6. Open the site in a private browser window. **It should ask you to sign in.** If the page appears instead, go back to step 2.
7. In Vercel, open the deployment, select **Share**, then **Anyone with the link**. The free plan allows [one such link per account](https://vercel.com/docs/deployment-protection/methods-to-bypass-deployment-protection/sharable-links).
8. Open that link in a new private window, request an estimate and try an invalid value. Then send the link to your professor. Anyone they forward it to can also open the site.

If you deploy again, check the link still opens the new version before relying on it.

## Take it down after grading

Set the link back to **Only people with access**, then delete the Vercel project. This removes both the page and the API.

## With the page on Hugging Face

This is the setup in use since 29 December 2026. The page and the API are both public, so share the link only with your professor and delete both the Space and the Vercel project after grading.

- The Space is public and uses the Static SDK.
- In Vercel, **Deployment Protection** is set to **Standard Protection**, and `HOUSEPREDICT_ALLOWED_ORIGINS` is the page's address, such as `https://<user>-<space>.static.hf.space`, with no trailing slash. Deploy again after changing it.
- To update the page, run `python deploy/build_release.py --page-only --api-url https://ai-grp5.vercel.app`, then upload the contents of `dist/huggingface-space` to the Space.
- To update the API, deploy `dist/vercel-api` as in step 5. The approved model isn't in Git.

## Not covered yet

- The specification asks for prediction logs and drift reports. The API doesn't log inputs, and a Vercel container has no lasting disk.
- Start-up time and usage on Vercel haven't been measured.
