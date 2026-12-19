# Predictive Maintenance & Analytics Platform

An industrial equipment monitoring and predictive-maintenance system combining a Windows desktop client (C#/.NET), a Python analytics API, SQLite/PostgreSQL-ready persistence, and a JavaScript dashboard.

> Status: initial implementation in progress. Predictions are decision-support estimates, not guarantees; validate models against real operational data before production use.

## Components

- `desktop/` — C# Windows Forms client for asset and maintenance operations.
- `backend/` — FastAPI service, data model, risk scoring, maintenance recommendations, and tests.
- `dashboard/` — responsive JavaScript dashboard with equipment health and risk visualizations.
- `docs/` — architecture, API, data, and validation notes.

## Quick start (API + dashboard)

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `dashboard/index.html` in a browser. The API defaults to `http://127.0.0.1:8000`.

## Windows desktop client

Open `desktop/PredictiveMaintenance.sln` in Visual Studio 2022+ with the .NET 8 SDK, restore, and run the `PredictiveMaintenance.Desktop` project. The client connects to the API at `http://127.0.0.1:8000` by default; set `PM_API_BASE_URL` to override it.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

## Data and model caveats

The bundled demo dataset is synthetic and exists only to demonstrate the workflow. The baseline risk model is intentionally transparent and should be treated as a prototype. Before deployment, train and evaluate on representative, correctly labelled plant data; report precision, recall, calibration, false-negative cost, and drift. Do not use demo predictions as the sole basis for safety-critical maintenance decisions.

## License

MIT — see [LICENSE](LICENSE).
