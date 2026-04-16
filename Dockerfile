# TTS Server Dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    HF_HOME=/models/huggingface

RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY app ./app
COPY demo ./demo

# Pre-cache models
RUN python -c "from transformers import VitsModel, VitsTokenizer; [VitsModel.from_pretrained('mistralai/Voxtral-TTS'), VitsTokenizer.from_pretrained('mistralai/Voxtral-TTS')]"

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
