"""
AudioService: Handles audio format conversion and header creation.
"""
import numpy as np
import io
import subprocess
from scipy.io import wavfile
from typing import Tuple, Optional
from loguru import logger
from app.config import settings

class AudioService:
    @staticmethod
    def float32_to_pcm16(waveform: np.ndarray) -> bytes:
        pcm = np.clip(waveform, -1, 1)
        pcm = (pcm * 32767).astype(np.int16)
        return pcm.tobytes()

    @staticmethod
    def to_wav_bytes(pcm_bytes: bytes, sample_rate: int) -> bytes:
        buf = io.BytesIO()
        wavfile.write(buf, sample_rate, np.frombuffer(pcm_bytes, dtype=np.int16))
        return buf.getvalue()

    @staticmethod
    def to_opus_bytes(wav_bytes: bytes) -> Tuple[Optional[bytes], bool]:
        try:
            proc = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error",
                    "-f", "wav", "-i", "-",
                    "-c:a", "libopus", "-b:a", "32k", "-f", "opus", "-"
                ],
                input=wav_bytes,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            return proc.stdout, True
        except Exception as e:
            logger.warning(f"ffmpeg failed for opus: {e}")
            return wav_bytes, False

audio_service = AudioService()
