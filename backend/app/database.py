import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("PM_DATABASE_PATH", Path(__file__).resolve().parent.parent / "predictive_maintenance.db"))

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, location TEXT NOT NULL,
            machine_type TEXT NOT NULL, temperature_c REAL NOT NULL, vibration_mm_s REAL NOT NULL,
            operating_hours REAL NOT NULL, last_service_days INTEGER NOT NULL, status TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT, asset_id INTEGER NOT NULL REFERENCES assets(id),
            description TEXT NOT NULL, priority TEXT NOT NULL, due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        if conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0] == 0:
            seed = [
                ("Hydraulic Press 01","Plant A","Hydraulic press",78.0,7.2,8200,190,"Needs attention"),
                ("Conveyor Motor 02","Plant A","Electric motor",61.0,2.1,4200,45,"Operational"),
                ("CNC Machine 03","Plant B","CNC machine",92.0,9.4,11200,280,"Critical"),
                ("Air Compressor 04","Plant B","Compressor",70.0,4.0,6700,100,"Operational"),
                ("Cooling Pump 05","Plant C","Pump",83.0,6.8,9100,210,"Needs attention"),
                ("Packaging Line 06","Plant C","Packaging line",55.0,1.5,2300,25,"Operational"),
            ]
            conn.executemany("""INSERT INTO assets
                (name,location,machine_type,temperature_c,vibration_mm_s,operating_hours,last_service_days,status)
                VALUES (?,?,?,?,?,?,?,?)""", seed)
