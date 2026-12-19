from typing import Literal
from pydantic import BaseModel, Field


class AssetCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=120)
    machine_type: str = Field(min_length=2, max_length=80)
    temperature_c: float = Field(ge=-20, le=250)
    vibration_mm_s: float = Field(ge=0, le=100)
    operating_hours: float = Field(ge=0)
    last_service_days: int = Field(ge=0, le=5000)


class MaintenanceCreate(BaseModel):
    asset_id: int = Field(gt=0)
    description: str = Field(min_length=3, max_length=500)
    priority: Literal["Low", "Medium", "High"]
    due_date: str = Field(pattern=r"^\\d{4}-\\d{2}-\\d{2}$")


class MaintenanceStatusUpdate(BaseModel):
    status: Literal["Open", "In Progress", "Completed"]
