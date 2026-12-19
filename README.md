# Predictive Maintenance & Analytics Platform

An industrial equipment monitoring and predictive-maintenance system combining a C#/.NET desktop client, Python analytics API, SQLite persistence and JavaScript operations dashboard.

## Dashboard Preview

### Operations Overview

Monitor equipment health, risk probability, asset status and maintenance workload from the operations dashboard.

![Predictive Maintenance dashboard overview](screenshots/dashboard-overview.webp)

### Maintenance Work Orders

Track equipment maintenance priorities, due dates and work-order status transitions.

![Maintenance work orders](screenshots/maintenance-work-orders.webp)

### Risk Distribution

Review the distribution of equipment across predicted risk categories.

![Equipment risk distribution](screenshots/risk-distribution.webp)

## Components
- `desktop/` — C# Windows Forms equipment console.
- `backend/` — FastAPI service, SQLite data layer, scikit-learn risk model and automated tests.
- `dashboard/` — responsive operations dashboard with equipment risk and maintenance work-order status management.
- `docs/` — architecture, API and model evaluation notes.

## Features
- Equipment registration and telemetry-based demo risk scoring.
- Maintenance work-order creation and status transitions (Open → In Progress → Completed).
- Dashboard KPIs, risk distribution and work-order tracking.
- Hold-out model evaluation: accuracy, precision, recall, F1 score and confusion matrix.
- Automated Python API tests and Windows .NET build workflow.
- Prevents submitting unchanged work-order statuses from the dashboard.

## Quick start

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `dashboard/index.html` in a browser. The API defaults to `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

## Windows desktop client

Open `desktop/PredictiveMaintenance.sln` in Visual Studio 2022+ with the .NET 8 SDK. The client connects to the API at `http://127.0.0.1:8000` by default; set `PM_API_BASE_URL` to override it.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
```

## Model limitations

The bundled telemetry and labels are synthetic and demonstrate the ML workflow only. The reported metrics are from a synthetic hold-out split, not real plant outcomes. Before deployment, train and evaluate on representative, correctly labelled industrial data, use time-aware validation, assess calibration and false-negative costs, and monitor drift. Never use demo predictions as the sole basis for safety-critical maintenance decisions.

## License

MIT — see [LICENSE](LICENSE).
