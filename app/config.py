"""
App configuration and constants.
"""
from typing import List
import os

class Settings:
    MODEL_NAMES = {
        "en": "mistralai/Voxtral-TTS",
        "hi": "mistralai/Voxtral-TTS"
    }
    SUPPORTED_LANGUAGES = [
        {"code": "en", "name": "English"},
        {"code": "hi", "name": "Hindi"}
    ]
    SAMPLE_RATE = 24000
    MAX_TEXT_LENGTH = 500
    MAX_WORKERS = int(os.getenv("TTS_MAX_WORKERS", "4"))
    DEVICE = "cpu"
    CACHE_DIR = os.getenv("HF_HOME", os.path.expanduser("~/.cache/huggingface"))

settings = Settings()
