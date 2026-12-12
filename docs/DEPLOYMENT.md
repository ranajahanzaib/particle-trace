# Cloudflare Workers Deployment

Particle Trace deploys as one Cloudflare Worker with static assets. The Vite build is uploaded from `apps/web/dist`; the Worker handles `/api/*` and serves the bundled demo event files through the `ASSETS` binding. This demo configuration needs no R2 bucket, D1 database, secrets, or paid Cloudflare product.

## Connect the repository

1. Push this repository to GitHub and open **Workers & Pages** in the Cloudflare dashboard.
2. Choose **Create application** → **Worker** → **Connect to Git** and select this repository.
3. Set the production branch (usually `main`) and the following build settings:

   | Setting | Value |
   | --- | --- |
   | Root directory | `/` |
   | Build command | `pnpm build` |
   | Deploy command | `pnpm run deploy` |

4. Confirm the Worker name is `particle-trace`, matching `name` in `wrangler.jsonc`. Workers Builds requires the dashboard Worker name and Wrangler `name` to match.
5. Save and deploy. Later pushes to the configured branch build and deploy automatically.

The build command type-checks and builds the frontend and Worker entry point. The deploy command runs Wrangler, which reads the checked-in `wrangler.jsonc` for the Worker entry point, static assets directory, and routing rules. Do not set an output directory in the dashboard; this is a Worker deployment, not a Pages project.

## Local preview

```bash
pnpm install --frozen-lockfile
pnpm build
pnpm run preview
```

Wrangler serves the Worker locally at `http://localhost:8787`. To deploy from a local machine instead of Git integration, run `pnpm run deploy` after `pnpm build` and authenticate with `pnpm exec wrangler login`.

## Demo data and larger datasets

The repo contains three demo events in `apps/web/public/data/`. They are copied into `apps/web/dist/data/` by Vite and shipped as Worker static assets, so the public demo works without provisioning storage.

For larger processed datasets, the API handlers still support an R2 binding named `R2_BUCKET`. That is an optional extension: create and bind a bucket in `wrangler.jsonc`, upload files under `colliderml-release-1/`, then redeploy. R2 is not part of the default free-tier demo setup.

## Check the deployment

After the first deployment, open the `workers.dev` URL and check:

```text
/api/health
/api/manifest
/api/configs
/api/configs/ttbar_pu0/events?limit=10
/api/configs/ttbar_pu0/events/0
/data/ttbar_pu0/events/0.json
```

The Worker name is configured in `wrangler.jsonc`; use the URL shown in the Cloudflare dashboard rather than assuming a particular account subdomain.

## Free-tier scope

This setup uses static Worker assets plus small API responses. Cloudflare currently lists static asset requests as free and unlimited. The Free plan currently allows 100,000 Worker requests per day, 10 ms CPU per invocation, and 3,000 Workers Builds minutes per month. API calls count as Worker requests, so unusually high traffic or frequent builds can exceed those limits. Avoid adding paid bindings or external services if the project must remain on the free tier. Check current [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) and [Workers Builds limits](https://developers.cloudflare.com/workers/ci-cd/builds/limits-and-pricing/) before increasing traffic or dataset size.

## Dataset attribution

The included sample data is attributed to the **CERN ColliderML Release 1** dataset:

- [Dataset](https://huggingface.co/datasets/CERN/ColliderML-Release-1)
- [Documentation](https://opendatadetector.github.io/ColliderML/)
- License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/)
