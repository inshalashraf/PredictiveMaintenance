# API reference

Base URL: http://127.0.0.1:8000. Interactive OpenAPI docs: /docs.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service health |
| GET | /api/assets | List equipment |
| POST | /api/assets | Register equipment |
| GET | /api/assets/{id}/prediction | Estimate failure risk |
| GET | /api/maintenance | List work orders, including equipment name |
| POST | /api/maintenance | Create a work order |
| PATCH | /api/maintenance/{id}/status | Advance or reopen a work order |
| GET | /api/summary | Dashboard KPI summary |
| GET | /api/model/metrics | Accuracy, precision, recall, F1 and confusion matrix |

## Work-order lifecycle

Allowed transitions:
- Open → In Progress
- Open → Completed
- In Progress → Open
- In Progress → Completed
- Completed is terminal.

Invalid transitions return HTTP 409; an unknown work-order ID returns HTTP 404.

Example request:

    PATCH /api/maintenance/12/status
    Content-Type: application/json

    {"status": "In Progress"}

## Example asset request

    {
      "name": "Cooling Pump 07",
      "location": "Plant A",
      "machine_type": "Pump",
      "temperature_c": 72.5,
      "vibration_mm_s": 3.1,
      "operating_hours": 5200,
      "last_service_days": 60
    }

Prediction responses contain failure_probability (0-1), risk_level, recommended_action, and model identifier. Scores are not calibrated probabilities for real equipment.
