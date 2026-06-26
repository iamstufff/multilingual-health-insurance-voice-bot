# SecureHealth — Multilingual Health-Insurance Voice Bot

A phone-based voice assistant for a **health-insurance** company. A caller dials a Twilio
number; the bot greets them, **automatically detects their language** (English, Hindi,
Marathi, Tamil, Kannada), collects their details, asks the relevant questions, recommends
the best policy, and **explains why** — all in the caller's own language, switching
automatically if they change language mid-call. Every call is saved as a transcript plus the
final recommendation.

Built with **Pipecat** (voice orchestration) + **Twilio Media Streams** (telephony) +
**local Whisper** (speech-to-text with language auto-detection) + **edge-tts** (text-to-speech)
+ a **Google Gemini** brain (with a deterministic rule-based fallback).

---

## How it maps to the requirements

| Requirement | How it's met |
|---|---|
| 1. Pipecat / LiveKit / direct SDK | **Pipecat** pipeline over Twilio Media Streams (`app/voice/`, `app/main.py`) |
| 2. Twilio incoming-call routing | `POST /voice` returns TwiML `<Connect><Stream>` to the bot's WebSocket |
| 3. Automatic language detection + switching | **Whisper** detects the spoken language from audio every turn; the brain replies and the TTS voice both follow it — the caller never asks to switch |
| 4. Session output (transcript + recommendation) | `sessions/<id>_<ts>.json` + readable `.txt` written at call end (`app/core/session.py`) |
| Health flow (collect → ask → recommend → explain) | `app/core/dialog.py`, `app/core/recommend.py`, `app/core/i18n.py` |
| Containerizable | `Dockerfile`, `docker-compose.yml` |

**Insurance type chosen: Health.** Four policies: Essential Individual, Family Floater,
Comprehensive, Senior Citizen (`app/core/policies.py`).

---

## Architecture

```
Caller ─ Twilio PSTN ─ POST /voice ─► TwiML <Connect><Stream wss://…/ws>
                                         │   (8 kHz μ-law audio over WebSocket)
                                         ▼   Pipecat pipeline (app/voice/pipeline.py)
                                         ├─ TwilioFrameSerializer + Silero VAD
                                         ├─ WhisperSTT      → text + detected language
                                         ├─ DialogProcessor → Gemini brain (rule fallback)
                                         └─ EdgeTTS         → speech in the caller's language
                                         ▼
                              sessions/<id>.json + .txt  (transcript + recommendation)
```

The **brain** (`app/core/`) is transport-agnostic, so the *same* conversation logic powers the
phone pipeline and the offline CLI **simulator**.

### The brain: Gemini, with a rule-based fallback
- **`BRAIN=gemini`** (default): Google Gemini runs the conversation — understands free-form
  answers in any of the 5 languages and replies naturally. Policy figures are **not** left to
  the model: it only picks a plan, and the exact cover/premium come from `policies.py`, so
  recommendations can never be hallucinated.
- **`BRAIN=rule`** (or no Gemini key): a deterministic state machine asks the questions and
  scores the policy. No API key required. Used automatically if the Gemini key/SDK is missing.

---

## Quick start

### 0. Prerequisites
- Python 3.11+
- `ffmpeg` on your PATH (for edge-tts MP3 decoding) — bundled in the Docker image
- A Twilio account + phone number (trial is fine)
- [ngrok](https://ngrok.com/) to expose your local server to Twilio
- (Optional but recommended) a free Google **Gemini** API key from https://aistudio.google.com/
- An NVIDIA GPU is optional; set `WHISPER_DEVICE=cuda` to use it

### 1. Install
```bash
cd health-voice-bot
python -m venv .venv && . .venv/Scripts/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env with your keys
```

### 2. Test the conversation instantly — no phone, no cost
The simulator runs the full brain (language detection, recommendation, transcript) from your
keyboard. Type answers in any of the 5 languages (native script or romanized):
```bash
python simulator.py                 # or: python simulator.py --lang hi
```
A transcript is written to `sessions/`. This works with `BRAIN=rule` (no key) out of the box.

### 3. Run the unit tests
```bash
pytest -q
```

### 4. Take a real phone call (Pipecat + Twilio)
```bash
# Terminal 1 — start the server
uvicorn app.main:app --host 0.0.0.0 --port 8080

# Terminal 2 — expose it
ngrok http 8080
# copy the https URL, e.g. https://abcd-1234.ngrok-free.app
```
- Put that URL in `.env` as `PUBLIC_BASE_URL` and restart the server (it builds the `wss://` URL from it).
- In the **Twilio Console → Phone Numbers → your number → Voice → "A call comes in"**, set:
  **Webhook**, `POST`, `https://<your-ngrok>/voice`.
- **Call +18604671351** and start talking — try switching languages mid-call. The bot follows.
- After the call, find the transcript + recommendation in `sessions/`.

### 5. Docker
```bash
docker compose up --build       # reads .env, exposes :8080, persists ./sessions
# then run ngrok against :8080 and set the Twilio webhook as above
```

---

## Project layout
```
app/
  core/        brain: policies, recommend, dialog, gemini_brain, language, parsing, i18n, session
  voice/       Pipecat: whisper_stt, edge_tts, dialog_processor, pipeline
  main.py      FastAPI: /voice (TwiML <Connect><Stream>) + /ws (Media Streams)
  fallback.py  optional Twilio <Gather>/<Say> webhook reusing the same brain
  config.py    env-driven settings
simulator.py   CLI to exercise the whole brain offline
tests/         pytest: language, recommend, dialog
```

---

## Example transcript output (`sessions/*.txt`)
```
Caller details:
  - name: Ravi
  - age: 35
  - family_size: 4
  - conditions: []
Languages : English, Hindi
Final recommendation:
  Plan : family_floater   Cover: ₹10 Lakh   Premium: ₹1,200/month
  आपकी जानकारी के आधार पर — आप कई परिवार के सदस्यों का बीमा चाहते हैं — मैं आपको हमारी
  फैमिली फ्लोटर योजना की सलाह देती हूँ, जो लगभग ₹1,200/month में ₹10 Lakh का कवर देती है। ...
```

---

## Security
- **The Twilio Auth Token was shared in plaintext during this task — rotate it in the Twilio
  Console after the demo.** Real secrets go only in `.env` (gitignored); `.env.example` holds
  placeholders. Never commit `.env`.

## Known limitations
- The Pipecat voice pipeline targets **pipecat-ai==0.0.53**; other versions may need minor
  import tweaks. The CLI simulator and the brain/tests are the verified, env-independent path.
- Local Whisper accuracy/latency depend on `WHISPER_MODEL` and whether you use a GPU.
- edge-tts requires internet access (it uses Microsoft's public neural voices; no key).
- The flow is a guided health-insurance intake, not open-ended chat.
