"""
TTS Service: Loads models and performs synthesis using ThreadPoolExecutor.
"""
from concurrent.futures import ThreadPoolExecutor
from transformers import VitsModel, VitsTokenizer
from typing import Dict, Any
import numpy as np
from loguru import logger
from app.config import settings
import threading

class TTSService:
    def __init__(self, max_workers: int = 4) -> None:
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.models: Dict[str, Any] = {}
        self.tokenizers: Dict[str, Any] = {}
        self.lock = threading.Lock()
        self._load_models()

    def _load_models(self) -> None:
        for lang, model_name in settings.MODEL_NAMES.items():
            logger.info(f"Loading TTS model for {lang}: {model_name}")
            model = VitsModel.from_pretrained(model_name, cache_dir=settings.CACHE_DIR)
            tokenizer = VitsTokenizer.from_pretrained(model_name, cache_dir=settings.CACHE_DIR)
            self.models[lang] = model
            self.tokenizers[lang] = tokenizer
        logger.info("All TTS models loaded.")

    def synthesize(self, text: str, language: str) -> np.ndarray:
        with self.lock:
            model = self.models[language]
            tokenizer = self.tokenizers[language]
        input_ids = tokenizer(text, return_tensors="pt").input_ids
        with torch.no_grad():
            output = model(input_ids)
        waveform = output.waveform.squeeze().cpu().numpy().astype(np.float32)
        return waveform

    def synthesize_async(self, text: str, language: str, loop) -> Any:
        return loop.run_in_executor(
            self.executor, self.synthesize, text, language
        )

tts_service = TTSService(max_workers=settings.MAX_WORKERS)
