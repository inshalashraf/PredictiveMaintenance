from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .database import connect, initialize
from .schemas import AssetCreate, MaintenanceCreate, MaintenanceStatusUpdate
from .predictor import predictor


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield


app = FastAPI(
    title="Predictive Maintenance API",
    version="0.2.0",
    lifespan=lifespan,
    description="Equipment monitoring, demo failure-risk scoring, and maintenance workflow API.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def as_dict(row):
    return dict(row) if row else None


def get_asset(asset_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM assets WHERE id=?", (asset_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return as_dict(row)


def risk_for(asset):
    probability = predictor.predict(asset)
    level = "High" if probability >= 0.70 else "Medium" if probability >= 0.40 else "Low"
    action = (
        "Schedule an inspection within 24 hours and review operating conditions."
        if level == "High"
        else "Plan preventive maintenance and inspect telemetry."
        if level == "Medium"
        else "Continue routine monitoring."
    )
    return {
        "asset_id": asset["id"],
        "failure_probability": round(probability, 4),
        "risk_level": level,
        "recommended_action": action,
        "model": "RandomForest demo v2",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "predictive-maintenance-api",
        "model_validation_accuracy": round(predictor.validation_accuracy, 3),
    }


@app.get("/api/assets")
def list_assets():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM assets ORDER BY id").fetchall()
    return [as_dict(row) for row in rows]


@app.post("/api/assets", status_code=201)
def create_asset(payload: AssetCreate):
    data = payload.model_dump()
    status = (
        "Critical" if data["temperature_c"] >= 90 or data["vibration_mm_s"] >= 9
        else "Needs attention" if data["temperature_c"] >= 80 or data["vibration_mm_s"] >= 6
        else "Operational"
    )
    with connect() as conn:
        cursor = conn.execute(
            """INSERT INTO assets
            (name,location,machine_type,temperature_c,vibration_mm_s,operating_hours,last_service_days,status)
            VALUES (?,?,?,?,?,?,?,?)""",
            (
                data["name"], data["location"], data["machine_type"],
                data["temperature_c"], data["vibration_mm_s"], data["operating_hours"],
                data["last_service_days"], status,
            ),
        )
        asset_id = cursor.lastrowid
    return get_asset(asset_id)


@app.get("/api/assets/{asset_id}/prediction")
def predict_asset(asset_id: int):
    return risk_for(get_asset(asset_id))


@app.get("/api/maintenance")
def list_maintenance():
    with connect() as conn:
        rows = conn.execute(
            """SELECT maintenance.*, assets.name AS asset_name
            FROM maintenance JOIN assets ON assets.id = maintenance.asset_id
            ORDER BY due_date, maintenance.id"""
        ).fetchall()
    return [as_dict(row) for row in rows]


@app.post("/api/maintenance", status_code=201)
def create_maintenance(payload: MaintenanceCreate):
    get_asset(payload.asset_id)
    data = payload.model_dump()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO maintenance (asset_id,description,priority,due_date) VALUES (?,?,?,?)",
            (data["asset_id"], data["description"], data["priority"], data["due_date"].isoformat()),
        )
        row = conn.execute(
            "SELECT * FROM maintenance WHERE id=?", (cursor.lastrowid,)
        ).fetchone()
    return as_dict(row)


@app.patch("/api/maintenance/{work_order_id}/status")
def update_maintenance_status(work_order_id: int, payload: MaintenanceStatusUpdate):
    allowed_transitions = {
        "Open": {"In Progress", "Completed"},
        "In Progress": {"Open", "Completed"},
        "Completed": set(),
    }
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM maintenance WHERE id=?", (work_order_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Maintenance work order not found")
        current_status = row["status"]
        if payload.status not in allowed_transitions[current_status]:
            raise HTTPException(
                status_code=409,
                detail=f"Cannot transition work order from {current_status} to {payload.status}",
            )
        conn.execute(
            "UPDATE maintenance SET status=? WHERE id=?",
            (payload.status, work_order_id),
        )
        updated = conn.execute(
            "SELECT * FROM maintenance WHERE id=?", (work_order_id,)
        ).fetchone()
    return as_dict(updated)


@app.get("/api/summary")
def summary():
    with connect() as conn:
        assets = [as_dict(row) for row in conn.execute("SELECT * FROM assets").fetchall()]
        open_count = conn.execute(
            "SELECT COUNT(*) FROM maintenance WHERE status != 'Completed'"
        ).fetchone()[0]
        completed_count = conn.execute(
            "SELECT COUNT(*) FROM maintenance WHERE status = 'Completed'"
        ).fetchone()[0]
    risks = [risk_for(asset)["failure_probability"] for asset in assets]
    return {
        "total_assets": len(assets),
        "operational": sum(asset["status"] == "Operational" for asset in assets),
        "needs_attention": sum(asset["status"] == "Needs attention" for asset in assets),
        "critical": sum(asset["status"] == "Critical" for asset in assets),
        "open_work_orders": open_count,
        "completed_work_orders": completed_count,
        "average_failure_probability": round(sum(risks) / len(risks), 4) if risks else 0.0,
    }


@app.get("/api/model/metrics")
def model_metrics():
    return {
        "model": "RandomForestClassifier",
        "training_data": "synthetic demonstration data",
        **predictor.metrics,
        "warning": (
            "Metrics describe a synthetic hold-out split only. They are not evidence of "
            "real-world performance. Validate on representative labelled plant data."
        ),
    }
