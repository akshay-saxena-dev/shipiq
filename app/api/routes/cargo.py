from fastapi import APIRouter, HTTPException
from app.models.cargo import InputPayload
from app.models.allocation import OptimizeResponse, AllocationResult
from app.services import allocate, store

router = APIRouter(prefix="/api/v1", tags=["Cargo Optimization"])


@router.post("/input", summary="Submit cargo and tank data")
def submit_input(payload: InputPayload):
    store.set_input(payload.cargos, payload.tanks)
    return {
        "status": "ok",
        "message": "Input accepted",
        "cargo_count": len(payload.cargos),
        "tank_count": len(payload.tanks),
    }


@router.post("/optimize", response_model=OptimizeResponse, summary="Run allocation optimization")
def optimize():
    data = store.get_input()
    if data is None:
        raise HTTPException(
            status_code=400,
            detail="No input found. Please POST to /api/v1/input first."
        )

    cargos, tanks = data
    result = allocate(cargos, tanks)
    store.set_result(result)

    return OptimizeResponse(status="ok", result=result)


@router.get("/results", response_model=OptimizeResponse, summary="Get last allocation result")
def get_results():
    result = store.get_result()
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No results yet. Please POST to /api/v1/optimize first."
        )

    return OptimizeResponse(status="ok", result=result)


@router.delete("/reset", summary="Clear all input and results")
def reset():
    store.clear()
    return {"status": "ok", "message": "Store cleared"}