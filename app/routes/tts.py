"""
TTS API routes: /synthesize, /health, /languages
"""
from fastapi import APIRouter, Request, Response, status
from fastapi.responses import StreamingResponse
from fastapi.responses import PlainTextResponse
from fastapi import HTTPException
from app.models.tts_request import SynthesizeRequest
from app.models.health import HealthResponse
from app.services.tts_service import tts_service
from app.services.audio_service import audio_service
from app.config import settings
import time
import asyncio
from loguru import logger

router = APIRouter()

@router.post("/synthesize")
async def synthesize(request: Request, body: SynthesizeRequest):
    start = time.perf_counter()
    text = body.text.strip()
    if not text or len(text) > settings.MAX_TEXT_LENGTH:
        raise HTTPException(status_code=400, detail="Invalid text length.")
    if body.language not in settings.MODEL_NAMES:
        raise HTTPException(status_code=400, detail="Unsupported language.")
    if body.format not in ("wav", "pcm", "opus"):
        raise HTTPException(status_code=400, detail="Unsupported format.")
    loop = asyncio.get_event_loop()
    try:
        waveform = await tts_service.synthesize_async(text, body.language, loop)
    except Exception as e:
        logger.error(f"TTS synthesis failed: {e}")
        raise HTTPException(status_code=500, detail="Synthesis failed.")
    pcm_bytes = audio_service.float32_to_pcm16(waveform)
    sample_rate = settings.SAMPLE_RATE
    if body.format == "wav":
        audio_bytes = audio_service.to_wav_bytes(pcm_bytes, sample_rate)
        mime = "audio/wav"
    elif body.format == "pcm":
        audio_bytes = pcm_bytes
        mime = "audio/pcm"
    elif body.format == "opus":
        wav_bytes = audio_service.to_wav_bytes(pcm_bytes, sample_rate)
        audio_bytes, ok = audio_service.to_opus_bytes(wav_bytes)
        mime = "audio/ogg; codecs=opus" if ok else "audio/wav"
    else:
        raise HTTPException(status_code=400, detail="Invalid format.")
    elapsed = int((time.perf_counter() - start) * 1000)
    headers = {
        "X-Synthesis-Time-Ms": str(elapsed),
        "X-Sample-Rate": str(sample_rate),
        "X-Language": body.language
    }
    return Response(content=audio_bytes, media_type=mime, headers=headers)

@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        models_loaded=list(settings.MODEL_NAMES.keys()),
        device=settings.DEVICE,
        max_workers=settings.MAX_WORKERS
    )

@router.get("/languages")
async def languages():
    return {"languages": settings.SUPPORTED_LANGUAGES}
