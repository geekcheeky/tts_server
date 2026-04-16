# TTS Server

Production-ready Text-to-Speech (TTS) system with concurrency, FastAPI backend, and a no-dependency HTML frontend demo.

---

## Features

- **FastAPI** backend with strict input validation
- **Concurrency**: asyncio + ThreadPoolExecutor (no event loop blocking)
- **TTS Models**: mistralai/Voxtral-TTS (English & Hindi, MIT license)
- **Audio Formats**: WAV (RIFF), PCM (16-bit LE), Opus (via ffmpeg)
- **Frontend**: Single HTML file, 6+ concurrent synthesis cards, Gantt timeline, stats bar
- **CORS** enabled, request logging, error handling
- **Docker**: Python slim, ffmpeg, model cache

---

## Setup

1. **Clone & Install**

```bash
pip install -r requirements.txt
```

2. **Run Server**

```bash
uvicorn app.main:app --reload
```

3. **Open Demo**

Open `demo/index.html` in your browser.

---

## API

### POST `/synthesize`

Request:
```json
{
  "text": "string (max 500 chars)",
  "language": "en | hi",
  "format": "wav | pcm | opus"
}
```

Response: Raw audio bytes, correct MIME type, headers:
- `X-Synthesis-Time-Ms`
- `X-Sample-Rate`
- `X-Language`

### GET `/health`

```json
{
  "status": "ok",
  "models_loaded": ["en", "hi"],
  "device": "cpu",
  "max_workers": 4
}
```

### GET `/languages`

Returns supported languages and metadata.

---

## Model Justification

- **mistralai/Voxtral-TTS**: MIT license, supports English & Hindi, high quality, open weights.

---

## Architecture

- **app/main.py**: FastAPI app, CORS, logging, error handling
- **app/routes/tts.py**: API endpoints
- **app/services/tts_service.py**: Model loading, inference, concurrency
- **app/services/audio_service.py**: Audio conversion, ffmpeg
- **app/models/**: Pydantic models
- **app/utils/**: Logging
- **demo/index.html**: Frontend demo

---

## Concurrency Explanation

- Uses `asyncio` event loop
- Inference runs in `ThreadPoolExecutor` (no event loop blocking)
- Pattern: `loop.run_in_executor(executor, inference_function, args)`
- All requests handled in parallel (single process, no uvicorn workers)

---

## Docker

- Python 3.11 slim
- Installs ffmpeg
- Caches HuggingFace models
- Single command start

```bash
docker build -t tts-server .
docker run -p 8000:8000 tts-server
```

---

## Bonus

- PCM playback: browser adds WAV header
- Gantt timeline & speedup stats
- (Extendable: streaming, Prometheus, GPU fallback, voice selection)

---

## License

MIT
