from pydantic import BaseModel

class CalculationResponse(BaseModel):
    """
    DTO for a successful calculation response.
    """
    status: bool
    request_id: str
    result: float
    error_message: str | None = None

