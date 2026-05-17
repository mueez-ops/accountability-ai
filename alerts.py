import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Your Gmail details
GMAIL = "your@gmail.com"
APP_PASSWORD = "your16charpassword"
ALERT_EMAIL = "your@gmail.com"

def send_violation_alert(agent_name, action, amount, limit):
    try:
        msg = MIMEMultipart()
        msg["From"] = GMAIL
        msg["To"] = ALERT_EMAIL
        msg["Subject"] = f"VIOLATION DETECTED — {agent_name}"

        body = f"""
ACCOUNTABILITY AI — VIOLATION ALERT

Agent:      {agent_name}
Action:     {action}
Amount:     ${amount}
Limit:      ${limit}
Exceeded:   ${amount - limit} over limit

This decision has been recorded and fingerprinted.
Log into your dashboard to view full details.
        """

        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(GMAIL, APP_PASSWORD)
        server.send_message(msg)
        server.quit()

        print(f"Alert sent for {agent_name} violation")
        return True

    except Exception as e:
        print(f"Alert failed: {str(e)}")
        return False