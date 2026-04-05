import pytest
from pydantic import ValidationError
from app.models.cargo import Cargo, Tank, InputPayload


def test_cargo_valid():
    c = Cargo(id="C1", volume=1234)
    assert c.id == "C1"
    assert c.volume == 1234


def test_cargo_volume_must_be_positive():
    with pytest.raises(ValidationError):
        Cargo(id="C1", volume=0)

    with pytest.raises(ValidationError):
        Cargo(id="C1", volume=-100)


def test_tank_valid():
    t = Tank(id="T1", capacity=5000)
    assert t.capacity == 5000


def test_tank_capacity_must_be_positive():
    with pytest.raises(ValidationError):
        Tank(id="T1", capacity=0)


def test_input_payload_duplicate_cargo_ids():
    with pytest.raises(ValidationError):
        InputPayload(
            cargos=[
                {"id": "C1", "volume": 100},
                {"id": "C1", "volume": 200},
            ],
            tanks=[{"id": "T1", "capacity": 500}]
        )


def test_input_payload_duplicate_tank_ids():
    with pytest.raises(ValidationError):
        InputPayload(
            cargos=[{"id": "C1", "volume": 100}],
            tanks=[
                {"id": "T1", "capacity": 500},
                {"id": "T1", "capacity": 300},
            ]
        )


def test_input_payload_valid():
    payload = InputPayload(
        cargos=[{"id": "C1", "volume": 100}],
        tanks=[{"id": "T1", "capacity": 500}]
    )
    assert len(payload.cargos) == 1
    assert len(payload.tanks) == 1