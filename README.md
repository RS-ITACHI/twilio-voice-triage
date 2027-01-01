# CareLine Voice AI — Real-Time Twilio TwiML Voice Triage

**Team:** Itachi_rs  
**Builder:** Rhinkar Shah (`rhinkar.shah@iitgn.ac.in` · GitHub: `@RS-ITACHI`)  
**Hackathon:** Twilio Voice AI Hackathon (Devpost — \$30,000)

## What It Does
- Exposes production-shaped Twilio Voice webhooks (`/twilio/voice/incoming` and `/twilio/voice/turn`) returning valid `<Response><Gather input="speech" bargeIn="true">...</Gather></Response>` TwiML with `Polly.Aditi-Neural`.
- Routes utterances deterministically across **emergency escalation**, **appointment booking**, **prescription refills**, **human handoff**, and **general FAQ**.
- Logs structured call transcripts (`/api/calls`) and includes a live browser voice-turn simulator (`/`).

## Run Locally
```bash
pip install fastapi uvicorn python-multipart pytest httpx
python -m pytest -q
uvicorn app:app --reload --port 8024
```
