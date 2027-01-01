"""
CareLine Voice AI — Real-Time Twilio TwiML Voice Triage & Intent Router
Team: Itachi_rs (Rhinkar Shah) | Twilio Voice AI Hackathon (Devpost — $30,000)
"""
from __future__ import annotations

import html
import re
import time
import uuid
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="CareLine Voice AI — Twilio Voice Hackathon",
    version="1.0.0",
    description="Real-time Twilio Voice TwiML webhook, barge-in-friendly triage router, and auditable call transcript log.",
)

CALL_LOGS: List[Dict] = []


def classify_utterance(text: str) -> Dict[str, str]:
    t = text.lower()
    if any(k in t for k in ["chest pain", "can't breathe", "emergency", "bleeding", "unconscious", "ambulance", "911", "112"]):
        return {
            "intent": "emergency",
            "priority": "CRITICAL",
            "reply": "This sounds urgent. Please hang up and dial your local emergency number immediately, or stay on the line while I connect you to our emergency nurse desk now.",
            "action": "transfer_emergency",
        }
    if any(k in t for k in ["appointment", "book", "reschedule", "slot", "doctor", "visit"]):
        return {
            "intent": "appointment",
            "priority": "NORMAL",
            "reply": "I can help book or reschedule your appointment. Please say your preferred day and morning or afternoon slot.",
            "action": "gather_slot",
        }
    if any(k in t for k in ["prescription", "refill", "medicine", "pharmacy", "dose"]):
        return {
            "intent": "prescription",
            "priority": "NORMAL",
            "reply": "Got it, I can start a prescription refill request. Please state the medication name and pharmacy location.",
            "action": "gather_medication",
        }
    if any(k in t for k in ["human", "agent", "person", "operator", "representative"]):
        return {
            "intent": "human_handoff",
            "priority": "HIGH",
            "reply": "Connecting you to a live care coordinator right away. One moment please.",
            "action": "transfer_human",
        }
    return {
        "intent": "general_faq",
        "priority": "LOW",
        "reply": "Thanks for calling CareLine Voice AI. You can ask to book an appointment, refill a prescription, speak to a human, or say emergency for urgent triage.",
        "action": "gather_next",
    }


def build_twiml(speech_text: str, gather_next: bool = True) -> str:
    safe = html.escape(speech_text)
    if gather_next:
        return (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            '<Gather input="speech" action="/twilio/voice/turn" method="POST" speechTimeout="auto" bargeIn="true">'
            f'<Say voice="Polly.Aditi-Neural">{safe}</Say>'
            "</Gather>"
            '<Say voice="Polly.Aditi-Neural">I did not hear anything. Goodbye.</Say>'
            "</Response>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f'<Say voice="Polly.Aditi-Neural">{safe}</Say>'
        "<Hangup/>"
        "</Response>"
    )


class SimulateTurn(BaseModel):
    call_sid: str = Field(default_factory=lambda: f"CA{uuid.uuid4().hex[:12]}")
    utterance: str = Field(..., min_length=1, max_length=500)


@app.get("/")
def index():
    idx = STATIC_DIR / "index.html"
    if idx.exists():
        return FileResponse(idx)
    return {"service": "CareLine Voice AI", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok", "calls_logged": len(CALL_LOGS), "twilio_webhook": "/twilio/voice/incoming"}


@app.post("/twilio/voice/incoming")
def twilio_incoming():
    twiml = build_twiml(
        "Hello! You have reached CareLine Voice AI. How can I help you today? You can book an appointment, request a refill, or say emergency for urgent help."
    )
    return Response(content=twiml, media_type="application/xml")


@app.post("/twilio/voice/turn")
def twilio_turn(CallSid: str = Form("CA_DEMO"), SpeechResult: str = Form("")):
    decision = classify_utterance(SpeechResult)
    CALL_LOGS.append({
        "call_sid": CallSid,
        "timestamp": int(time.time()),
        "utterance": SpeechResult,
        **decision,
    })
    twiml = build_twiml(decision["reply"], gather_next=decision["action"] != "transfer_emergency")
    return Response(content=twiml, media_type="application/xml")


@app.post("/api/simulate")
def simulate_turn(req: SimulateTurn):
    decision = classify_utterance(req.utterance)
    entry = {"call_sid": req.call_sid, "timestamp": int(time.time()), "utterance": req.utterance, **decision}
    CALL_LOGS.append(entry)
    return {"entry": entry, "twiml": build_twiml(decision["reply"])}


@app.get("/api/calls")
def list_calls():
    return {"count": len(CALL_LOGS), "calls": CALL_LOGS[-50:]}
