from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .database import connect, initialize
from .schemas import AssetCreate, MaintenanceCreate
from .predictor import predictor

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="Predictive Maintenance API", version="0.1.0", lifespan=lifespan,
              description="Equipment monitoring, demo failure-risk scoring, and maintenance workflow API.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def as_dict(row):
    return dict(row) if row else None

def get_asset(asset_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM assets WHERE id=?", (asset_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return as_dict(row)

def risk_for(asset):
    p = predictor.predict(asset)
    level = "High" if p >= 0.70 else "Medium" if p >= 0.40 else "Low"
    action = ("Schedule an inspection within 24 hours and review operating conditions." if level == "High"
              else "Plan preventive maintenance and inspect telemetry." if level == "Medium"
              else "Continue routine monitoring.")
    return {"asset_id": asset["id"], "failure_probability": round(p, 4), "risk_level": level,
            "recommended_action": action, "model": "RandomForest demo v1"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "predictive-maintenance-api",
            "model_validation_accuracy": round(predictor.validation_accuracy, 3)}

@app.get("/api/assets")
def list_assets():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM assets ORDER BY id").fetchall()
    return [as_dict(r) for r in rows]

@app.post("/api/assets", status_code=201)
def create_asset(payload: AssetCreate):
    d = payload.model_dump()
    status = "Critical" if d["temperature_c"] >= 90 or d["vibration_mm_s"] >= 9 else "Needs attention" if d["temperature_c"] >= 80 or d["vibration_mm_s"] >= 6 else "Operational"
    with connect() as conn:
        cur = conn.execute("""INSERT INTO assets
            (name,location,machine_type,temperature_c,vibration_mm_s,operating_hours,last_service_days,status)
            VALUES (?,?,?,?,?,?,?,?)""",
            (d["name"],d["location"],d["machine_type"],d["temperature_c"],d["vibration_mm_s"],d["operating_hours"],d["last_service_days"],status))
        asset_id = cur.lastrowid
    return get_asset(asset_id)

@app.get("/api/assets/{asset_id}/prediction")
def predict_asset(asset_id: int):
    return risk_for(get_asset(asset_id))

@app.get("/api/maintenance")
def list_maintenance():
    with connect() as conn:
        return [as_dict(r) for r in conn.execute("SELECT * FROM maintenance ORDER BY due_date,id").fetchall()]

@app.post("/api/maintenance", status_code=201)
def create_maintenance(payload: MaintenanceCreate):
    get_asset(payload.asset_id)
    d = payload.model_dump()
    with connect() as conn:
        cur = conn.execute("INSERT INTO maintenance (asset_id,description,priority,due_date) VALUES (?,?,?,?)",
                           (d["asset_id"],d["description"],d["priority"],d["due_date"]))
        row = conn.execute("SELECT * FROM maintenance WHERE id=?", (cur.lastrowid,)).fetchone()
    return as_dict(row)

@app.get("/api/summary")
def summary():
    with connect() as conn:
        assets = [as_dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()]
        open_count = conn.execute("SELECT COUNT(*) FROM maintenance WHERE status != 'Completed'").fetchone()[0]
    risks = [risk_for(a)["failure_probability"] for a in assets]
    return {"total_assets":len(assets), "operational":sum(a["status"]=="Operational" for a in assets),
            "needs_attention":sum(a["status"]=="Needs attention" for a in assets),
            "critical":sum(a["status"]=="Critical" for a in assets), "open_work_orders":open_count,
            "average_failure_probability":round(sum(risks)/len(risks),4) if risks else 0.0}

@app.get("/api/model/metrics")
def model_metrics():
    return {"model":"RandomForestClassifier", "training_data":"synthetic demonstration data",
            "validation_accuracy":round(predictor.validation_accuracy,4),
            "warning":"Not evidence of real-world performance. Validate on representative labelled plant data."}
