from app.models.cargo import Cargo, Tank
from app.models.allocation import TankAllocation, AllocationResult


def allocate(cargos: list[Cargo], tanks: list[Tank]) -> AllocationResult:
    """
    Greedy cargo allocation algorithm.

    Rules:
    - A cargo can be split across multiple tanks
    - Each tank holds cargo from only one cargo ID
    - Objective: maximize total loaded volume

    Strategy:
    - Sort tanks by capacity descending (fill biggest tanks first)
    - Sort cargos by volume descending (try to place largest cargos first)
    - For each tank, find the largest remaining cargo and fill the tank
    """

    # Work with mutable remaining volumes
    remaining: dict[str, float] = {c.id: c.volume for c in cargos}

    # Sort tanks largest first to maximize utilization
    sorted_tanks = sorted(tanks, key=lambda t: t.capacity, reverse=True)

    allocations: list[TankAllocation] = []

    for tank in sorted_tanks:
        available_space = tank.capacity

        # Pick cargo with most remaining volume (greedy choice)
        best_cargo_id = _pick_best_cargo(remaining)

        if best_cargo_id is None:
            # No cargo left to allocate
            break

        cargo_available = remaining[best_cargo_id]
        allocated = min(available_space, cargo_available)

        if allocated > 0:
            allocations.append(TankAllocation(
                tank_id=tank.id,
                cargo_id=best_cargo_id,
                allocated_volume=round(allocated, 4),
            ))
            remaining[best_cargo_id] = round(cargo_available - allocated, 4)

    total_cargo_volume = sum(c.volume for c in cargos)
    total_tank_capacity = sum(t.capacity for t in tanks)
    total_loaded = sum(a.allocated_volume for a in allocations)
    utilization = (total_loaded / total_tank_capacity * 100) if total_tank_capacity > 0 else 0

    return AllocationResult(
        allocations=allocations,
        total_loaded=round(total_loaded, 4),
        total_cargo_volume=round(total_cargo_volume, 4),
        total_tank_capacity=round(total_tank_capacity, 4),
        utilization_percent=round(utilization, 2),
    )


def _pick_best_cargo(remaining: dict[str, float]) -> str | None:
    """Pick cargo ID with the highest remaining volume."""
    candidates = {k: v for k, v in remaining.items() if v > 0}
    if not candidates:
        return None
    return max(candidates, key=lambda k: candidates[k])