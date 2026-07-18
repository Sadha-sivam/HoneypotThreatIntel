"""
login_alert.py
Watches cowrie.json in real time and sends a Gmail email alert
whenever a login attempt (success or failure) occurs.
"""

import json
import time
import smtplib
from email.mime.text import MIMEText

# ---- CONFIG: fill these in ----
GMAIL_ADDRESS = "youraddress@gmail.com"
GMAIL_APP_PASSWORD = "your16charapppassword"
ALERT_TO = "youraddress@gmail.com"  # can be same or different address
LOG_PATH = "var/log/cowrie/cowrie.json"
# --------------------------------

def send_email(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = ALERT_TO

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_ADDRESS, ALERT_TO, msg.as_string())

def follow(filepath):
    """Generator that yields new lines appended to a file, like `tail -f`."""
    with open(filepath, "r") as f:
        f.seek(0, 2)  # go to end of file
        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue
            yield line

def main():
    print(f"[*] Watching {LOG_PATH} for login events...")
    for line in follow(LOG_PATH):
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue

        eventid = entry.get("eventid")

        if eventid in ("cowrie.login.success", "cowrie.login.failed"):
            src_ip = entry.get("src_ip")
            username = entry.get("username")
            password = entry.get("password")
            status = "SUCCESS" if eventid == "cowrie.login.success" else "FAILED"
            timestamp = entry.get("timestamp")

            subject = f"[Honeypot Alert] Login {status} from {src_ip}"
            body = (
                f"Login attempt detected on honeypot.\n\n"
                f"Status: {status}\n"
                f"Source IP: {src_ip}\n"
                f"Username: {username}\n"
                f"Password: {password}\n"
                f"Timestamp: {timestamp}\n"
            )

            try:
                send_email(subject, body)
                print(f"[+] Alert sent for {src_ip} ({status})")
            except Exception as e:
                print(f"[!] Failed to send email: {e}")

if __name__ == "__main__":
    main()
