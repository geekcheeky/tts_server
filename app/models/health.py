"""
Health check response model.
"""
from pydantic import BaseModel
from typing import List

class HealthResponse(BaseModel):
    status: str
    models_loaded: List[str]
    device: str
    max_workers: int
