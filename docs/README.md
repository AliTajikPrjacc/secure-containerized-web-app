# Docker Scout image scan reports

Vulnerability scans of the three images in this stack, run with Docker Scout.
These are point-in-time snapshots kept as evidence of the scanning step in the
build process — counts change as upstream images are rebuilt.

| Image | Critical | High | Medium | Low | Report |
| --- | ---: | ---: | ---: | ---: | --- |
| `secure-docker-app:2.0` (Flask app) | 0 | 1 | 11 | 29 | [flask-image-scan.md](flask-image-scan.md) |
| `redis:7-alpine` | 0 | 3 | 4 | 3 | [redis-image-scan.md](redis-image-scan.md) |
| `nginx:1.29-alpine` | 13 | 48 | 32 | 13 (+18 unspecified) | [nginx-image-scan.md](nginx-image-scan.md) |

## Reading the results

- The app image's single high finding is in the base image's `zlib` package,
  marked "Not Fixed" upstream at scan time; the fix is a rebuilt base image,
  not an application change.
- The NGINX count is dominated by upstream Alpine packages bundled in the
  image (for example `curl` and the optional NGINX modules) rather than the
  reverse-proxy code path this project uses. That lowers practical exposure
  but does not remove the need to update.
- Redis highs are in `openssl` with a fixed version available upstream
  (`3.3.7-r2`), so a fresh pull of `redis:7-alpine` should clear them.

## Remediation plan

1. Pull rebuilt upstream images (`nginx:1.29-alpine`, `redis:7-alpine`,
   `python:3.12-slim`) and rebuild the app image.
2. Re-run Docker Scout on all three images and replace these reports.
3. Consider digest-pinning images once on clean builds, so updates are
   deliberate and reviewable.
4. Until counts are clean, the stack's other controls limit blast radius:
   only NGINX is network-exposed, Redis is on an internal-only network with
   password auth, all services run with dropped capabilities,
   `no-new-privileges`, read-only filesystems (web/Redis) and resource
   limits.
