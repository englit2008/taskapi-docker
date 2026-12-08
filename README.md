# TaskAPI — Dockerized FastAPI + PostgreSQL + Nginx

A small REST API fully containerized with Docker and orchestrated with Docker Compose.
The whole stack starts with a single command.

## Architecture

```mermaid
flowchart LR
    U[Client] -->|:80| N[Nginx<br/>reverse proxy]
    N -->|:8000| A[TaskAPI<br/>FastAPI]
    A -->|:5432| D[(PostgreSQL 16)]
    D --- V[(Volume<br/>db_data)]
```

Only Nginx is exposed to the host. The API and the database are reachable
only inside the internal Docker network.

## Tech stack

| Component | Technology |
|---|---|
| Application | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL 16 |
| Reverse proxy | Nginx 1.27 (Alpine) |
| Containerization | Docker, Docker Compose |

## Quick start

```bash
git clone git@github.com:englit2008/taskapi-docker.git
cd taskapi-docker
cp .env.example .env        # then set your own password in .env
docker compose up --build
```

Check that it works:

```bash
curl localhost/health   # {"status":"ok"}
curl localhost/tasks    # []
```

Stop the stack:

```bash
docker compose down        # keeps database data
docker compose down -v     # also deletes the database volume
```

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tasks` | List all tasks from the database |

## Project structure

```
.
├── app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── .gitignore
```

## Design decisions

- **Non-root container** — the API runs as `appuser`, not root, to limit damage if the app is compromised.
- **Layer caching** — `requirements.txt` is copied and installed before the source code, so code changes don't trigger a full dependency reinstall.
- **Slim base image** — `python:3.12-slim` instead of the full image (~1 GB → ~265 MB).
- **Database healthcheck** — the API starts only after PostgreSQL reports healthy (`depends_on: condition: service_healthy`).
- **Persistent storage** — database data lives in a named volume and survives container restarts.
- **Secrets out of Git** — credentials live in `.env` (git-ignored); `.env.example` documents the required variables.
- **Single entry point** — only Nginx publishes a port; the API is not directly reachable from outside.

### Multi-stage build: tested and rejected

I tested a multi-stage build (builder stage with a virtualenv → slim runtime stage) and measured the result:

| Build | Image size |
|---|---|
| Single-stage | 265 MB |
| Multi-stage | 269 MB |

All dependencies ship as pre-built wheels, so there were no build tools to leave behind,
and the virtualenv added its own copy of pip. Multi-stage brought no benefit here,
so I kept the simpler single-stage Dockerfile. It would pay off if the app needed
compilers (e.g. `gcc`) at build time.

## Known limitations / next steps

- The API has no healthcheck yet, so Nginx may return `502` for a few seconds right after startup.
- Next: CI/CD pipeline with GitHub Actions → see `taskapi-cicd`.
