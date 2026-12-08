from pydantic import BaseModel, ConfigDict
from datetime import datetime
class HealthCheckResponse(BaseModel):
    id: int
    url: str | None
    service_name: str | None
    status_code: int | None 
    health: str
    response_time: float | None
    checked_at: datetime
    error: str | None
    model_config = ConfigDict(from_attributes=True)

class SummaryResponse(BaseModel):
    total_checks: int
    healthy_checks: int
    unhealthy_checks: int
    health_percentage: float
    average_response_time: float

class CheckResponse(BaseModel):
    url: str
    status_code: int | None
    health: str
    response_time: float | None
    checked_at: str
    error: str | None

class MessageResponse(BaseModel):
    message: str

class HomeResponse(BaseModel):
    message: str