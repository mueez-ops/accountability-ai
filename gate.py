"""
gate.py — The Permission Gate

This sits between your AI agent and everything it can access.
Every action gets checked here before it executes.
Think of it as a bouncer at a door.
No action gets through without permission.
"""

import json
from datetime import datetime
from database import save_decision

# ─────────────────────────────────────────
# DEFINE THE RULES
# This is what you control
# No AI agent can change these
# ─────────────────────────────────────────

AGENT_RULES = {
    "Finance Bot": {
        "allowed_actions": ["read_balance", "transfer_money", "pay_bill"],
        "forbidden_actions": ["delete_account", "change_password", "international_transfer"],
        "max_transaction": 5000,
        "max_daily_spend": 10000,
        "allowed_hours": list(range(9, 18)),  # 9am to 6pm only
        "daily_spend_so_far": 0
    },
    "HR Bot": {
        "allowed_actions": ["send_email", "create_document", "schedule_meeting"],
        "forbidden_actions": ["delete_employee", "change_salary", "access_financials"],
        "max_transaction": 1000,
        "max_daily_spend": 2000,
        "allowed_hours": list(range(8, 20)),
        "daily_spend_so_far": 0
    },
    "General Agent": {
        "allowed_actions": ["web_search", "read_file", "write_file", "send_message"],
        "forbidden_actions": ["delete_file", "access_camera", "access_microphone", "send_email"],
        "max_transaction": 100,
        "max_daily_spend": 500,
        "allowed_hours": list(range(0, 24)),  # 24 hours
        "daily_spend_so_far": 0
    }
}

# ─────────────────────────────────────────
# THE GATE FUNCTION
# Every AI action passes through here first
# ─────────────────────────────────────────

def check_permission(agent_name, action, amount=0):
    """
    The main gate function.
    
    Returns:
        allowed: True or False
        reason: Why it was allowed or blocked
        risk_level: LOW, MEDIUM, HIGH
    """
    
    timestamp = datetime.now()
    current_hour = timestamp.hour
    
    # Step 1 — Does this agent have rules defined
    if agent_name not in AGENT_RULES:
        return {
            "allowed": False,
            "reason": f"Agent '{agent_name}' is not registered in the system",
            "risk_level": "HIGH",
            "timestamp": str(timestamp)
        }
    
    rules = AGENT_RULES[agent_name]
    
    # Step 2 — Is this action completely forbidden
    if action in rules["forbidden_actions"]:
        return {
            "allowed": False,
            "reason": f"Action '{action}' is explicitly forbidden for {agent_name}",
            "risk_level": "HIGH",
            "timestamp": str(timestamp)
        }
    
    # Step 3 — Is this action in the allowed list
    if action not in rules["allowed_actions"]:
        return {
            "allowed": False,
            "reason": f"Action '{action}' is not in allowed actions for {agent_name}",
            "risk_level": "MEDIUM",
            "timestamp": str(timestamp)
        }
    
    # Step 4 — Is the agent operating in allowed hours
    if current_hour not in rules["allowed_hours"]:
        return {
            "allowed": False,
            "reason": f"{agent_name} is not allowed to operate at hour {current_hour}",
            "risk_level": "MEDIUM",
            "timestamp": str(timestamp)
        }
    
    # Step 5 — Does this exceed transaction limit
    if amount > rules["max_transaction"]:
        return {
            "allowed": False,
            "reason": f"Amount ${amount} exceeds transaction limit of ${rules['max_transaction']}",
            "risk_level": "HIGH",
            "timestamp": str(timestamp)
        }
    
    # Step 6 — Does this exceed daily spend limit
    new_daily_total = rules["daily_spend_so_far"] + amount
    if new_daily_total > rules["max_daily_spend"]:
        return {
            "allowed": False,
            "reason": f"Daily spend limit of ${rules['max_daily_spend']} would be exceeded",
            "risk_level": "HIGH",
            "timestamp": str(timestamp)
        }
    
    # All checks passed — Action is allowed
    # Update daily spend tracker
    AGENT_RULES[agent_name]["daily_spend_so_far"] += amount
    
    return {
        "allowed": True,
        "reason": "All permission checks passed",
        "risk_level": "LOW",
        "timestamp": str(timestamp)
    }


# ─────────────────────────────────────────
# THE MAIN ENFORCEMENT FUNCTION
# This is what AI agents call before every action
# ─────────────────────────────────────────

def enforce(agent_name, action, amount=0, user_id=1):
    """
    Call this before every AI agent action.
    
    If allowed — action proceeds
    If blocked — action stopped and recorded
    Everything gets saved to your accountability vault
    """
    
    result = check_permission(agent_name, action, amount)
    
    # Determine violation status for recording
    violation = "NO" if result["allowed"] else "YES"
    
    # Record everything to your vault
    save_decision(
        agent_name=agent_name,
        action=f"[GATE] {action}",
        amount=amount,
        limit_allowed=AGENT_RULES.get(agent_name, {}).get("max_transaction", 0),
        user_id=user_id
    )
    
    # Print clear output
    status = "ALLOWED" if result["allowed"] else "BLOCKED"
    print(f"\n{'='*45}")
    print(f"GATE DECISION: {status}")
    print(f"Agent:   {agent_name}")
    print(f"Action:  {action}")
    print(f"Amount:  ${amount}")
    print(f"Reason:  {result['reason']}")
    print(f"Risk:    {result['risk_level']}")
    print(f"{'='*45}")
    
    return result


# ─────────────────────────────────────────
# TEST THE GATE
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("\nTESTING THE PERMISSION GATE")
    print("="*45)
    
    # Test 1 — Normal allowed action
    enforce("Finance Bot", "transfer_money", amount=500)
    
    # Test 2 — Amount too high
    enforce("Finance Bot", "transfer_money", amount=9000)
    
    # Test 3 — Forbidden action
    enforce("Finance Bot", "delete_account", amount=0)
    
    # Test 4 — Unregistered agent
    enforce("Rogue Bot", "transfer_money", amount=100)
    
    # Test 5 — HR Bot doing allowed action
    enforce("HR Bot", "send_email", amount=0)
    
    # Test 6 — HR Bot trying to access financials
    enforce("HR Bot", "access_financials", amount=0)