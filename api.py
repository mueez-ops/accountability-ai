"""
api.py — Main API for Accountability AI

WHAT CHANGED (simple explanation):
BEFORE: One shared password "mykey123" for everyone
AFTER:  Every user has their own unique token
        + Register and Login endpoints added
        + Each user only sees their own decisions

THE 5 DOORS (endpoints):
  POST /register    — Create a new account
  POST /login       — Login and get your token
  POST /record      — Record an AI decision (needs token)
  GET  /decisions   — See your decisions (needs token)
  GET  /stats       — See your stats summary (needs token)
  GET  /            — Health check (no token needed)
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from watcher import record_decision
from database import get_all_decisions, get_stats
from alerts import send_violation_alert
from auth import register_user, login_user, verify_token
from reports import generate_report
import sqlite3
import uvicorn

app = FastAPI(
    title="Accountability AI",
    description="The black box recorder for AI agents",
    version="2.0.0"
)

# Allow dashboard to talk to the API from any browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# DATA SHAPES — what each request must look like
# ─────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class Decision(BaseModel):
    agent_name: str
    action: str
    amount: float
    limit: float


# ─────────────────────────────────────────────
# DOOR 1 — Health Check (no login needed)
# Just confirms your API is alive and running
# ─────────────────────────────────────────────
@app.get("/")
def home():
    return {
        "status": "Accountability AI is running",
        "version": "2.0.0",
        "message": "The black box recorder for AI agents"
    }


# ─────────────────────────────────────────────
# DOOR 2 — Register a new account
# Send: email + password
# Get back: your unique API token
#
# Example:
# POST /register
# { "email": "you@company.com", "password": "yourpassword" }
# ─────────────────────────────────────────────
@app.post("/register")
def register(body: RegisterRequest):
    return register_user(body.email, body.password)


# ─────────────────────────────────────────────
# DOOR 3 — Login to existing account
# Send: email + password
# Get back: your API token (same one, always)
#
# Example:
# POST /login
# { "email": "you@company.com", "password": "yourpassword" }
# ─────────────────────────────────────────────
@app.post("/login")
def login(body: LoginRequest):
    return login_user(body.email, body.password)


# ─────────────────────────────────────────────
# DOOR 4 — Record an AI decision
# Requires your API token in the header
# Records the decision + creates a tamper-proof checksum
#
# Example header: api-token: acct_a3f9b2c1d8e7...
# ─────────────────────────────────────────────
@app.post("/record")
def record(decision: Decision, api_token: str = Header(None)):
    user_id = verify_token(api_token)

    # GATE CHECK FIRST
    # Before recording anything — check if this action is allowed
    from gate import enforce
    gate_result = enforce(
        agent_name=decision.agent_name,
        action=decision.action,
        amount=decision.amount,
        user_id=user_id
    )

    # Record the decision with gate result
    checksum = record_decision(
        decision.agent_name,
        decision.action,
        decision.amount,
        decision.limit,
        user_id=user_id
    )

    is_violation = decision.amount > decision.limit

    if is_violation:
        send_violation_alert(
            decision.agent_name,
            decision.action,
            decision.amount,
            decision.limit
        )

    return {
        "status": "recorded",
        "gate": gate_result["allowed"],
        "gate_reason": gate_result["reason"],
        "risk_level": gate_result["risk_level"],
        "checksum": checksum,
        "violation": is_violation,
        "message": "Decision checked by gate and recorded"
    }


# ─────────────────────────────────────────────
# DOOR 5 — Get all your recorded decisions
# Requires your API token in the header
# Only returns YOUR decisions, not other users'
# ─────────────────────────────────────────────
@app.get("/decisions")
def get_decisions(api_token: str = Header(None)):
    # Step 1: Verify token
    user_id = verify_token(api_token)

    # Step 2: Get only THIS user's decisions
    rows = get_all_decisions(user_id=user_id)

    decisions = []
    for row in rows:
        decisions.append({
            "id": row[0],
            "agent_name": row[1],
            "action": row[2],
            "amount": row[3],
            "limit": row[4],
            "violation": row[5],
            "checksum": row[6],
            "timestamp": row[7]
        })
    return decisions


# ─────────────────────────────────────────────
# DOOR 6 — Get your stats summary
# Returns total decisions + total violations for your account
# ─────────────────────────────────────────────
@app.get("/stats")
def stats(api_token: str = Header(None)):
    user_id = verify_token(api_token)
    return get_stats(user_id)


# ─────────────────────────────────────────────
# DOOR 7 — Download PDF Evidence Report
# Generates a professional PDF of all your recorded decisions
# Perfect for legal teams, auditors, compliance officers
#
# The PDF includes:
#   - Full decision audit trail
#   - SHA256 checksums for every record
#   - Violation summary
#   - Legal footer
# ─────────────────────────────────────────────
@app.get("/report")
def download_report(api_token: str = Header(None)):
    # Step 1: Verify token, get user ID
    user_id = verify_token(api_token)

    # Step 2: Get the user's email for the report header
    conn = sqlite3.connect("vault.db")
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    user_email = user[0] if user else "Unknown"

    # Step 3: Generate the PDF
    pdf_bytes = generate_report(user_id=user_id, user_email=user_email)

    # Step 4: Return it as a downloadable file
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=accountability-ai-report-{user_id}.pdf"
        }
    )

# DOOR — Get payment link
@app.get("/subscribe/{plan}")
def subscribe(plan: str):
    from billing import create_payment_link
    result = create_payment_link(plan, "customer@example.com")
    return result

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)