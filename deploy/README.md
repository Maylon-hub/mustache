# MustaCHE on Docker

This branch uses CPython 3.11 and the qualified CORE-SG 0.4.5 wheel for Linux x86-64. The build verifies the wheel's SHA-256. It installs the MustaCHE source from this branch and resolves the remaining dependencies from PyPI.

## Hosted Iris preview

Build and run:

```powershell
docker build --platform linux/amd64 -f Dockerfile.vercel -t mustache-vercel-preview .
docker run --rm -p 127.0.0.1:8080:8080 mustache-vercel-preview
```

Visit http://127.0.0.1:8080 and click **Run Iris example**. The dashboard displays the Meta-Hierarchy Dendrogram, HAI matrix, Reachability Plots, Individual Hierarchy Dendrogram, Condensed Cluster Tree, and point trajectories. The Iris run uses CORE-SG with Euclidean distance and mpts 2, 4, 6, 8, and 10. Select branches manually or by threshold and export cluster labels as CSV. The endpoint `/healthz` checks the Python version and imports both native CORE-SG extensions.

On Vercel, use the Container preset and `Dockerfile.vercel`, set the Preview environment variable `PORT=8080`, and enable Deployment Protection. Keep the container mode set to `preview`. Each instance can compute the same Iris batch on demand and cache its results. Branch selection stays in the browser and travels with cut and CSV export requests. A new instance can serve point and cluster inspection immediately after computing the same sample. Reloading the dashboard starts a new view.

## Full local application

Use a named volume to preserve saved projects when the local container is replaced:

```powershell
docker run --rm -p 127.0.0.1:8080:8080 --env MUSTACHE_CONTAINER_MODE=local --mount type=volume,source=mustache-projects,target=/data mustache-vercel-preview
```

This mode runs the existing single-process application and is intended for one user on localhost. For a hosted version with custom dataset uploads and project management, the application needs analysis state isolated per session and durable project storage across instances. Vercel container memory and its writable filesystem may disappear when an instance stops. See the [Vercel Container documentation](https://vercel.com/docs/functions/runtimes/container).
