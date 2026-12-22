# adviSU API

FastAPI application. Setup, commands and checks: [`../DEVELOPERS.md`](../DEVELOPERS.md).
Architecture and rules: [`../CLAUDE.md`](../CLAUDE.md).

| Path | Content |
|---|---|
| `main.py` | Most routes and the request orchestration |
| `routes/` | Newer routers and shared auth checks |
| `modules/` | Academic engines, retrieval, providers, safety, persistence |
| `retrieval_lab/` | The retrieval pipeline shared by production and benchmarks |
| `evaluation/`, `scripts/`, `tests/` | Benchmarks, data and maintenance scripts, pytest suite |
| `requirements.txt`, `requirements-dev.txt` | Pinned runtime packages; the same plus test tools |

## Image

Build from the **repository root**, because the image bundles the application and `data/`:

```bash
docker build -f server/Dockerfile -t advisu-backend .
```

The default stage is the production image; `--target dev` adds Git and the test tools. The container
listens on `0.0.0.0:${PORT:-8000}`. On Render use Dockerfile Path `server/Dockerfile`, Docker Build
Context Directory `.` and Health Check Path `/test`; see
[`../docs/deployment-render.md`](../docs/deployment-render.md).

`AUTO_BUILD_VECTOR_INDEX` is off in a raw container because startup embedding can exceed a 512 MB
instance; `make up` turns it on and keeps the result in a volume.
