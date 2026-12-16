---
name: deployment
description: Use when setting up CI/CD pipelines, Docker configurations, Nginx, VPS deployments, Cloudflare, environment management, Kubernetes manifests, or any infrastructure and DevOps task.
---

# Deployment

Use for CI/CD, containers, runtime config, and production operations. Load `architecture` when adding a new deployable service.

## Stack Defaults

- Docker + Docker Compose
- Nginx reverse proxy
- GitHub Actions CI/CD
- Cloudflare DNS/CDN when applicable
- Ubuntu VPS until scale needs managed PaaS/K8s
- Avoid Kubernetes until >5 engineers or >10 services

## Docker

- Multi-stage: builder + minimal runtime
- Non-root user in production images
- Pin base image digests/tags—no `:latest` in prod
- `.dockerignore`: `node_modules`, `.env`, `.git`
- No secrets in Dockerfile layers

## Environments

- Commit `.env.example` only
- Secrets via env vars or secret manager
- Isolated dev / staging / prod data stores

## CI/CD Pipeline (required stages)

```
lint + typecheck → test → build → (push image on main) → deploy → health check
```

- Rollback documented or automated
- **Do not mark deploy done** without post-deploy health check passing

## Progressive Delivery

- Prefer rolling or blue/green with health gate
- Feature flags for risky app changes—not for infra secrets

## Nginx

- TLS termination at proxy
- Rate limiting on public routes
- gzip; security headers (HSTS, X-Frame-Options, CSP)
- Upstream health checks

## Supply Chain

- Pin CI action versions
- Scan images when pipeline supports it
- Document SBOM export if compliance requires it

## Observability

- Structured JSON logs to stdout
- Uptime checks on public endpoints
- Alert on error rate SLO breach
- Deployment markers in monitoring

## Agent Rules

- Never deploy without verification commands recorded
- Never commit production secrets
- Read existing workflow files before inventing new pipeline shape

## Verification Loop

```bash
docker build -t app:test .
docker compose config    # validate compose
# CI: act or push to branch and confirm workflow green
curl -f https://<host>/health  # post-deploy
```

## Stop / Re-spec

- Production DB migration without backup/rollback
- Shared credentials across environments
