# Job Market Analytics

Repository scaffold for the Job Market Analytics monorepo.

Top-level folders created:

- frontend/angular, frontend/static
- backend/api, backend/lib
- data/pipeline/raw, data/pipeline/processed, data/notebooks
- db/migrations, db/scripts
- docs/architecture, docs/runbooks
- infra/ci-cd, infra/k8s
- scripts/dev, scripts/ops
- configs, shared, models, tools, tests
- .github

Notes
- Frontend will host an Angular app.
- Backend will host a Python API (e.g., FastAPI).
- Data pipeline contains ETL/cleaning and notebooks.
- DB contains SQL Server migration and seed scripts.
- Infra holds CI/CD, k8s manifests, and deployment code.

This initial scaffold intentionally contains only high-level folders.
