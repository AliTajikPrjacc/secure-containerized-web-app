# Secure Containerized Web App

[![CI](https://github.com/AliTajikPrjacc/secure-containerized-web-app/actions/workflows/ci.yml/badge.svg)](https://github.com/AliTajikPrjacc/secure-containerized-web-app/actions/workflows/ci.yml)

A hardened three-service Docker Compose stack: **NGINX** reverse proxy → **Flask** app served by **Gunicorn** → authenticated **Redis** with persistence. Built and run on a VM as a DevSecOps exercise in container hardening, secrets management, network segmentation and image vulnerability scanning.

## Tech stack
Docker Compose · NGINX · Flask · Gunicorn · Redis · Docker Scout

## Architecture

```text
Browser ──► NGINX :8080 (frontend network)
              │  reverse proxy, security headers, server_tokens off
              ▼
            Flask/Gunicorn :5000 (frontend + backend networks)
              │  visit counter + /health endpoint
              ▼
            Redis :6379 (backend network only, internal: true)
                 password auth, append-only persistence
```

- Only NGINX publishes a host port. Flask and Redis are unreachable from outside the Compose networks.
- Redis sits on an `internal: true` backend network with no route to the internet; NGINX never joins the backend network.

## Run it

Requires Docker with Compose v2.

1. Create the two secret files (never commit them — `secrets/` is git-ignored):

   ```bash
   mkdir -p secrets
   openssl rand -hex 32 > secrets/app_secret.txt
   openssl rand -hex 32 > secrets/redis_password.txt
   chmod 600 secrets/*.txt
   ```

2. Build and start:

   ```bash
   docker compose up --build -d
   docker compose ps        # all three services should report (healthy)
   ```

3. Open <http://localhost:8080> — the page shows a Redis-backed visit counter. Health check: `curl http://localhost:8080/health`.

4. Stop with `docker compose down` (add `-v` to also delete the Redis data volume).

The app **fails closed**: with `REQUIRE_APP_SECRET=true` (set in Compose) it refuses to start if the application secret is unavailable, instead of silently generating one.

## Security measures

| Area | Measure |
| --- | --- |
| Secrets | Docker secrets mounted at `/run/secrets/` for both the Flask secret key and the Redis password — no secrets in environment variables, images or Git |
| Network segmentation | Frontend/backend networks; backend is `internal: true`; only NGINX is exposed, Redis is backend-only |
| Least privilege | Non-root app user; `cap_drop: [ALL]` on every service (NGINX re-adds only the four capabilities it needs); `no-new-privileges:true` everywhere |
| Immutable filesystems | `read_only: true` root filesystems for web and Redis, with `tmpfs` only where writes are required |
| Resource limits | Memory, CPU and PID limits on all three services |
| Healthchecks | All three services health-checked; web waits for a healthy Redis before starting |
| Redis | Password authentication (`requirepass` from the Docker secret), append-only persistence, explicit non-root user |
| NGINX | `server_tokens off`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Content-Security-Policy` headers, forwarded-header handling |
| App server | Gunicorn (2 workers) instead of the Flask development server; pinned dependencies (Flask 3.1.2, redis-py 6.4.0) |
| Build hygiene | `.dockerignore` excludes venvs, caches and `secrets/` from the build context; slim base image |

## Image vulnerability scans

All three images were scanned with Docker Scout; full reports are in [`docs/`](docs/README.md) with a summary and remediation notes. Headline counts at scan time: app image 0 critical / 1 high, Redis 0 / 3, NGINX 13 / 48 (mostly upstream Alpine package CVEs in components such as curl that the proxy path does not exercise). Remediation is tracked in `docs/README.md`: pull rebuilt upstream images, rescan, and keep the network isolation above as defence in depth in the meantime.

## Project layout

```text
.
├── Dockerfile            # Flask/Gunicorn image (non-root)
├── compose.yaml          # 3 services, networks, limits, secrets, healthchecks
├── app/
│   ├── app.py            # Flask app: visit counter + /health
│   ├── requirements.txt  # pinned dependencies
│   └── templates/
├── nginx/nginx.conf      # reverse proxy + security headers
├── secrets/              # local secret files (git-ignored, create your own)
└── docs/                 # Docker Scout scan reports + remediation summary
```

---

**Author:** Ali Usman Tajik — software engineer (full-stack, AI/ML, DevSecOps), Mardan, Pakistan.  
**Contact:** aliktajik@gmail.com · [LinkedIn](https://www.linkedin.com/in/ali-tajik-b6a3ba3aa) · [GitHub](https://github.com/AliTajikPrjacc)
