"""
TTS Synthesis request/response models.
"""
from pydantic import BaseModel, Field
from typing import Literal

class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    language: Literal["en", "hi"]
    format: Literal["wav", "pcm", "opus"]
