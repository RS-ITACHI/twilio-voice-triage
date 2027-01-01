from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_twilio_incoming_and_triage_routing():
    inc = client.post("/twilio/voice/incoming")
    assert inc.status_code == 200
    assert "<Gather" in inc.text and "bargeIn=\"true\"" in inc.text

    em = client.post("/api/simulate", json={"utterance": "Help I have severe chest pain"})
    assert em.status_code == 200
    assert em.json()["entry"]["intent"] == "emergency"
    assert em.json()["entry"]["priority"] == "CRITICAL"

    appt = client.post("/api/simulate", json={"utterance": "Please book an appointment with Dr. Rao"})
    assert appt.status_code == 200
    assert appt.json()["entry"]["intent"] == "appointment"

    turn = client.post("/twilio/voice/turn", data={"CallSid": "CA123", "SpeechResult": "I need a prescription refill"})
    assert turn.status_code == 200
    assert "prescription refill" in turn.text.lower()
