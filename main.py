from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from watcher import record_decision
from database import get_all_decisions
from alerts import send_violation_alert
import uvicorn

app = FastAPI()

# This is your secret key
# Later each customer gets their own unique key
API_KEY = "mykey123"

# This defines what a decision looks like
# Every request must include these fields
class Decision(BaseModel):
    agent_name: str
    action: str
    amount: float
    limit: float

# Security check function
def check_key(api_key: str):
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

# DOOR 1 — Receive and record a decision
@app.post("/record")
def record(decision: Decision, api_key: str = Header(None)):
    check_key(api_key)
    checksum = record_decision(
        decision.agent_name,
        decision.action,
        decision.amount,
        decision.limit
    )

    # Send alert if violation detected
    if decision.amount > decision.limit:
        send_violation_alert(
            decision.agent_name,
            decision.action,
            decision.amount,
            decision.limit
        )

    return {
        "status": "recorded",
        "checksum": checksum,
        "violation": decision.amount > decision.limit
    }

# DOOR 2 — Get all recorded decisions
@app.get("/decisions")
def get_decisions(api_key: str = Header(None)):
    check_key(api_key)
    rows = get_all_decisions()
    decisions = []
    for row in rows:
        decisions.append({
            "id": row[0],
            "agent_name": row[1],
            "action": row[2],
            "amount": row[3],
            "limit": row[4],
            "violation": row[5],
            "timestamp": row[6]
        })
    return decisions

# DOOR 3 — Health check
# Just confirms your system is running
@app.get("/")
def home():
    return {"status": "Accountability AI is running"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
