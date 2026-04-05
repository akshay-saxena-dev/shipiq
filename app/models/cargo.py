from pydantic import BaseModel, Field, model_validator


class Cargo(BaseModel):
    id: str = Field(..., examples=["C1"])
    volume: float = Field(..., gt=0, examples=[1234])


class Tank(BaseModel):
    id: str = Field(..., examples=["T1"])
    capacity: float = Field(..., gt=0, examples=[1234])


class InputPayload(BaseModel):
    cargos: list[Cargo] = Field(..., min_length=1)
    tanks: list[Tank] = Field(..., min_length=1)

    @model_validator(mode="after")
    def check_unique_ids(self):
        cargo_ids = [c.id for c in self.cargos]
        tank_ids = [t.id for t in self.tanks]
        if len(cargo_ids) != len(set(cargo_ids)):
            raise ValueError("Cargo IDs must be unique")
        if len(tank_ids) != len(set(tank_ids)):
            raise ValueError("Tank IDs must be unique")
        return self