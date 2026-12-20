# Security Policy

This repository is a hardened container stack (NGINX + Flask/Gunicorn +
authenticated Redis) built to demonstrate DevSecOps practice: Docker secrets
with fail-closed startup, network segmentation, `cap_drop`, resource limits,
healthchecks on every service, and Docker Scout image scans (reports in
`docs/`).

## Reporting a vulnerability

If you find a security issue in this stack — for example a way to reach the
backend or Redis from outside the internal network, a secret leaking into an
image layer or log, or a missing security header — please report it privately
instead of opening a public issue:

- Email: aliktajik@gmail.com
- Include: what you found, the steps to reproduce it, and the commit you tested.

This is a personal portfolio project, so there is no formal SLA, but reports
are read and acted on. Please do not test against any live deployment you do
not own; run the stack locally with `docker compose up` instead.

## Scope

In scope: the Dockerfiles, `compose.yaml`, NGINX configuration, the Flask
app in `app/`, and secret handling.

Out of scope: vulnerabilities in upstream images (NGINX, Redis, Python) —
report those to their respective projects; dependency updates here follow
their releases.
