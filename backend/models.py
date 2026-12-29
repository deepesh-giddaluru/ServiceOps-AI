from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Ask(Strict):
    question: str = Field(min_length=6, max_length=1000)

class Plan(Strict):
    request_id: str = Field(min_length=8, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    intent: Literal["VPN_ACCESS", "DEVICE_REMEDIATION", "HARDWARE_REPLACEMENT", "SOFTWARE_ACCESS", "INCIDENT", "FACILITY_MAINTENANCE", "INFRASTRUCTURE_SUPPORT", "EQUIPMENT_REQUEST", "OPERATIONS_INCIDENT"]
    asset_id: str | None = Field(default=None, max_length=30)
    application: str | None = Field(default=None, max_length=80)
    justification: str = Field(min_length=20, max_length=1000)
    priority: Literal["P1","P2","P3"] = "P3"

class Decision(Strict):
    version: str = Field(pattern=r"^[a-f0-9]{64}$")
    decision: Literal["APPROVE","REJECT"]
    reason: str = Field(min_length=10,max_length=500)

class Triage(Strict):
    task: str = Field(min_length=12,max_length=1000)
