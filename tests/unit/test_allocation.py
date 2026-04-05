import pytest
from app.models.cargo import Cargo, Tank
from app.services.allocation_service import allocate, _pick_best_cargo


# ── Helpers ────────────────────────────────────────────────────────────────

def make_cargos(data: dict) -> list[Cargo]:
    return [Cargo(id=k, volume=v) for k, v in data.items()]

def make_tanks(data: dict) -> list[Tank]:
    return [Tank(id=k, capacity=v) for k, v in data.items()]


# ── _pick_best_cargo ────────────────────────────────────────────────────────

def test_pick_best_cargo_returns_largest():
    remaining = {"C1": 100, "C2": 500, "C3": 250}
    assert _pick_best_cargo(remaining) == "C2"

def test_pick_best_cargo_skips_zero():
    remaining = {"C1": 0, "C2": 0, "C3": 300}
    assert _pick_best_cargo(remaining) == "C3"

def test_pick_best_cargo_all_zero_returns_none():
    remaining = {"C1": 0, "C2": 0}
    assert _pick_best_cargo(remaining) is None

def test_pick_best_cargo_empty_returns_none():
    assert _pick_best_cargo({}) is None


# ── Basic allocation ────────────────────────────────────────────────────────

def test_exact_fit():
    """Cargo fits exactly into tank — no waste, no splitting."""
    cargos = make_cargos({"C1": 1000})
    tanks = make_tanks({"T1": 1000})
    result = allocate(cargos, tanks)

    assert len(result.allocations) == 1
    assert result.allocations[0].cargo_id == "C1"
    assert result.allocations[0].tank_id == "T1"
    assert result.allocations[0].allocated_volume == 1000
    assert result.total_loaded == 1000
    assert result.utilization_percent == 100.0


def test_cargo_split_across_tanks():
    """One large cargo should split across multiple smaller tanks."""
    cargos = make_cargos({"C1": 3000})
    tanks = make_tanks({"T1": 2000, "T2": 1000})
    result = allocate(cargos, tanks)

    assert len(result.allocations) == 2
    assert all(a.cargo_id == "C1" for a in result.allocations)
    assert result.total_loaded == 3000
    assert result.utilization_percent == 100.0


def test_tank_larger_than_cargo():
    """Tank has more capacity than cargo — only cargo volume is loaded."""
    cargos = make_cargos({"C1": 500})
    tanks = make_tanks({"T1": 1000})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 500
    assert result.utilization_percent == 50.0


def test_multiple_cargos_multiple_tanks():
    """Each tank gets the best available cargo greedily."""
    cargos = make_cargos({"C1": 1000, "C2": 2000})
    tanks = make_tanks({"T1": 2000, "T2": 1000})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 3000
    assert result.utilization_percent == 100.0


def test_more_cargo_than_tank_capacity():
    """Total cargo exceeds total tank capacity — tanks should be fully utilized."""
    cargos = make_cargos({"C1": 9999})
    tanks = make_tanks({"T1": 1000, "T2": 1000})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 2000
    assert result.utilization_percent == 100.0


def test_more_tanks_than_cargo():
    """More tank capacity than cargo — some tanks stay empty."""
    cargos = make_cargos({"C1": 500})
    tanks = make_tanks({"T1": 1000, "T2": 1000, "T3": 1000})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 500
    assert len(result.allocations) == 1


# ── Edge cases ──────────────────────────────────────────────────────────────

def test_empty_cargos():
    cargos = []
    tanks = make_tanks({"T1": 1000})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 0
    assert result.allocations == []
    assert result.utilization_percent == 0.0


def test_empty_tanks():
    cargos = make_cargos({"C1": 1000})
    tanks = []
    result = allocate(cargos, tanks)

    assert result.total_loaded == 0
    assert result.allocations == []


def test_single_cargo_single_tank():
    cargos = make_cargos({"C1": 500})
    tanks = make_tanks({"T1": 500})
    result = allocate(cargos, tanks)

    assert result.total_loaded == 500


def test_assignment_sample_data():
    """Full test using the exact data from the assignment."""
    cargos = make_cargos({
        "C1": 1234, "C2": 4352, "C3": 3321,
        "C4": 2456, "C5": 5123, "C6": 1879,
        "C7": 4987, "C8": 2050, "C9": 3678, "C10": 5432
    })
    tanks = make_tanks({
        "T1": 1234, "T2": 4352, "T3": 3321,
        "T4": 2456, "T5": 5123, "T6": 1879,
        "T7": 4987, "T8": 2050, "T9": 3678, "T10": 5432
    })
    result = allocate(cargos, tanks)

    # Total cargo == total tank capacity in sample data
    assert result.total_loaded == result.total_tank_capacity
    assert result.utilization_percent == 100.0