"""
billing.py — Stripe Billing System

WHAT THIS DOES:
Creates a payment link for your customer.
When they pay — they get an API token automatically.
When they stop paying — access is removed.

THREE PLANS:
Starter:    $29/month  — 1 agent, basic features
Business:   $99/month  — 5 agents, full features  
Enterprise: $299/month — unlimited agents, priority support
"""

import stripe
import sqlite3
from datetime import datetime

# Your Stripe secret key
STRIPE_SECRET = "sk_test_51TbzHADiA3CndEafLmCzrxsdbjNveSp0YckuDDQ6Yln3KRe29yeO6LEHCynUTUPshEq5u0qNEjkOvx92cRBY8ebb00CAWBoVpe"

stripe.api_key = STRIPE_SECRET

# ─────────────────────────────────────────
# YOUR PRICING PLANS
# ─────────────────────────────────────────

PLANS = {
    "starter": {
        "name": "Starter",
        "price": 2900,      # $29.00 in cents
        "currency": "usd",
        "interval": "month",
        "description": "1 AI agent monitored. Basic violation alerts."
    },
    "business": {
        "name": "Business", 
        "price": 9900,      # $99.00 in cents
        "currency": "usd",
        "interval": "month",
        "description": "5 AI agents. Full reports. Priority alerts."
    },
    "enterprise": {
        "name": "Enterprise",
        "price": 29900,     # $299.00 in cents
        "currency": "usd",
        "interval": "month",
        "description": "Unlimited agents. Dedicated support. SLA."
    }
}

# ─────────────────────────────────────────
# CREATE A PAYMENT LINK
# Send this link to a customer
# They click it, pay, done
# ─────────────────────────────────────────

def create_payment_link(plan_name, customer_email):
    """
    Creates a Stripe payment link for a customer.
    Returns a URL they click to pay.
    """
    
    if plan_name not in PLANS:
        return {"error": f"Plan '{plan_name}' does not exist"}
    
    plan = PLANS[plan_name]
    
    try:
        # Create the product in Stripe
        product = stripe.Product.create(
            name=f"Accountability AI — {plan['name']}",
            description=plan["description"]
        )
        
        # Create the price
        price = stripe.Price.create(
            product=product.id,
            unit_amount=plan["price"],
            currency=plan["currency"],
            recurring={"interval": plan["interval"]}
        )
        
        # Create payment link
        payment_link = stripe.PaymentLink.create(
            line_items=[{"price": price.id, "quantity": 1}],
            metadata={
                "customer_email": customer_email,
                "plan": plan_name
            }
        )
        
        print(f"\nPayment link created for {customer_email}")
        print(f"Plan: {plan['name']} — ${plan['price']/100}/month")
        print(f"Link: {payment_link.url}")
        
        return {
            "payment_link": payment_link.url,
            "plan": plan_name,
            "price": f"${plan['price']/100}/month"
        }
        
    except Exception as e:
        return {"error": str(e)}


# ─────────────────────────────────────────
# CHECK IF CUSTOMER HAS ACTIVE SUBSCRIPTION
# ─────────────────────────────────────────

def check_subscription(customer_email):
    """
    Checks if a customer has an active paid subscription.
    Returns True if paying. False if not.
    """
    
    try:
        # Search for customer in Stripe
        customers = stripe.Customer.list(email=customer_email)
        
        if not customers.data:
            return {"active": False, "reason": "No customer found"}
        
        customer = customers.data[0]
        
        # Check their subscriptions
        subscriptions = stripe.Subscription.list(
            customer=customer.id,
            status="active"
        )
        
        if subscriptions.data:
            sub = subscriptions.data[0]
            return {
                "active": True,
                "plan": sub.metadata.get("plan", "unknown"),
                "next_payment": datetime.fromtimestamp(
                    sub.current_period_end
                ).strftime("%Y-%m-%d")
            }
        
        return {"active": False, "reason": "No active subscription"}
        
    except Exception as e:
        return {"active": False, "reason": str(e)}


# ─────────────────────────────────────────
# TEST IT
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("\nTESTING STRIPE BILLING")
    print("="*45)
    
    # Create a test payment link
    result = create_payment_link("starter", "testcustomer@test.com")
    print("\nResult:", result)