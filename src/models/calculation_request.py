from typing import Any
import math

from pydantic import BaseModel, Field, field_validator

class CalculationRequest(BaseModel):
    """
    DTO for the incoming calculation request.
    """
    number1: float
    number2: float
    operation: str 

    @field_validator('operation')
    def operation_must_be_lowercase(cls, v: str) -> str:
        return v.lower()

    @field_validator('number1', 'number2', mode='before')
    def ensure_number(cls, v: Any) -> float:
        """Ensure `number1` and `number2` are numbers or numeric strings"""
        try:
            if isinstance(v, (int, float)):
                val = float(v)
            elif isinstance(v, str):
                val = float(v.strip())
            else:
                raise TypeError()
        except Exception:
            raise ValueError('must be a number')
        if not math.isfinite(val):
            raise ValueError('must be a finite number')
        return val