FROM python:3.11-slim

# ffmpeg is required by pydub to decode edge-tts MP3 audio.
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

# Pipecat + Twilio Media Streams server.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
