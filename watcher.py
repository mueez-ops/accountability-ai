import hashlib
import json
from database import save_decision, get_all_decisions

def create_checksum(data):
    data_string = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_string.encode()).hexdigest()

def record_decision(agent_name, action, amount, limit):
    save_decision(agent_name, action, amount, limit)
    
    data = {
        "agent": agent_name,
        "action": action,
        "amount": amount,
        "limit": limit
    }
    
    checksum = create_checksum(data)
    print(f"Tamper proof record created: {checksum[:20]}...")
    return checksum

# Test it
record_decision("Finance Bot", "Wire Transfer", 9000, 5000)
record_decision("HR Bot", "Send Offer Letter", 1, 1)