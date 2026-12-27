# Render deployment

The production web service is configured in Render with the following repository settings:

- Repository: `gs176814-sudo/-central-de-inteligencias`
- Branch: `main`
- Runtime: Docker
- Dockerfile: `./Dockerfile.central`
- Docker context: repository root (`.`)
- Health check: `/health`
- Auto deploy: enabled on commits

## Release verification

After a commit reaches `main`, verify that Render creates a deploy for that exact commit. A release is considered complete only when the deploy status is `live` and the public `/health` endpoint returns HTTP 200. A successful GitHub Actions run alone does not prove that the Render release completed.

## Troubleshooting

If the Render deploy does not follow a commit on `main`, inspect the service's connected repository, branch, auto-deploy trigger, Git provider authorization, and deploy events. Do not overwrite production environment variables or database contents as a workaround.
