from pydantic import BaseModel, Field


class TankAllocation(BaseModel):
    tank_id: str
    cargo_id: str
    allocated_volume: float = Field(..., ge=0)


class AllocationResult(BaseModel):
    allocations: list[TankAllocation]
    total_loaded: float
    total_cargo_volume: float
    total_tank_capacity: float
    utilization_percent: float


class OptimizeResponse(BaseModel):
    status: str
    result: AllocationResult