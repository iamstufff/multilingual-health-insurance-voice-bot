# SecureHealth Multilingual Voice Bot

Phone-based health-insurance voice agent built in Python. The bot answers an inbound
Twilio call, detects the caller's language, collects health-insurance details,
recommends a policy, explains the recommendation, and saves the transcript plus final
recommendation.

Supported languages: English, Hindi, Marathi, Tamil, Kannada.

## Requirement Coverage

| Requirement | Implementation |
| --- | --- |
| Voice orchestration | Pipecat pipeline over Twilio Media Streams |
| Incoming call routing | `POST /voice` returns TwiML with `<Connect><Stream>` |
| Language detection and switching | Whisper auto-detects spoken language per utterance; fallback text detector is used by simulator and fallback paths |
| Complete health flow | Name, age, family size, conditions, budget, recommendation, explanation |
| Session output | JSON and text transcripts in `sessions/` |
| Containerizable | `Dockerfile` and `docker-compose.yml` |

## Architecture

```text
Caller -> Twilio Voice -> /voice -> wss://<public-host>/ws
                                 -> Pipecat transport
                                 -> Whisper STT
                                 -> Gemini or rule-based dialog engine
                                 -> edge-tts
                                 -> Twilio audio stream
```

The dialog logic in `app/core/` is transport-independent. It is reused by the
phone pipeline and the offline simulator.

Gemini is optional. When `GEMINI_API_KEY` is set and `BRAIN=gemini`, Gemini handles
natural-language understanding. Policy coverage and premium values still come from
`app/core/policies.py`. If Gemini is unavailable, the bot falls back to the
deterministic rule engine.

## Policies

The selected insurance type is health insurance. The policy catalog contains:

- Essential Individual
- Family Floater
- Comprehensive Health
- Senior Citizen Health

Recommendation priority:

1. Age 60 or above -> Senior Citizen
2. Pre-existing condition -> Comprehensive Health
3. More than one covered member -> Family Floater
4. High budget -> Comprehensive Health
5. Otherwise -> Essential Individual

## Setup

Prerequisites:

- Python 3.11+
- A Twilio account and voice-capable phone number
- A public HTTPS tunnel such as ngrok or Cloudflare Tunnel
- Optional: Google Gemini API key

Install:

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your Twilio credentials, Twilio number, Gemini key if used, and
public tunnel URL.

## Local Tests

```bash
python -m pytest -q
```

Run the offline simulator:

```bash
python simulator.py
python simulator.py --lang hi
```

The simulator writes a transcript to `sessions/`.

## Phone Demo

Start the server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Expose it:

```bash
ngrok http 8080
```

Set `PUBLIC_BASE_URL` in `.env` to the HTTPS tunnel URL and restart the server.

In Twilio Console, set the phone number Voice webhook:

```text
Webhook: POST https://<public-host>/voice
```

For Twilio trial accounts, the caller's phone number must be verified in Twilio
before inbound test calls are accepted.

## Docker

```bash
docker compose up --build
```

The container exposes port `8080` and persists `sessions/` on the host.

## Project Layout

```text
app/main.py                  FastAPI /voice and /ws endpoints
app/config.py                Environment-driven settings
app/core/policies.py         Static health policy catalog
app/core/recommend.py        Deterministic recommendation rules
app/core/dialog.py           Rule-based dialog engine and brain selector
app/core/gemini_brain.py     Optional Gemini dialog engine
app/core/language.py         Text language detection fallback
app/core/parsing.py          Rule-engine answer parsing
app/core/session.py          Transcript and recommendation persistence
app/voice/pipeline.py        Pipecat pipeline assembly
app/voice/whisper_stt.py     Whisper STT with language detection
app/voice/edge_tts.py        edge-tts output for Twilio audio
app/voice/dialog_processor.py Pipecat dialog frame processor
simulator.py                 Offline conversation simulator
tests/                       Unit and integration-style tests
```

## Security Notes

- Do not commit `.env`.
- `.env.example` contains placeholders only.
- Rotate demo credentials after submission if they were shared outside the repo.
- Session transcripts are ignored by git except for `sessions/.gitkeep`.

## Limitations

- The primary phone path targets `pipecat-ai==0.0.53`.
- edge-tts requires internet access.
- Whisper accuracy and latency depend on model size and CPU/GPU settings.
- This is a guided health-insurance intake, not a general chatbot.
