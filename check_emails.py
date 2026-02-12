from app.core.database import SessionLocal
from app.models import EmailLog

db = SessionLocal()
logs = db.query(EmailLog).order_by(EmailLog.created_at.desc()).limit(20).all()

print("=== RECENT EMAIL LOGS ===\n")

sent_count = 0
failed_count = 0

for i, log in enumerate(logs, 1):
    print(f"{i}. To: {log.recipient_email}")
    print(f"   Subject: {log.subject}")
    print(f"   Status: {log.status}")

    if log.status == "sent":
        sent_count += 1
        print(f"   Provider ID: {log.provider_message_id}")
        print(f"   Sent at: {log.sent_at}")
    else:
        failed_count += 1
        print(f"   Error: {log.error_message}")
    print()

print("\n=== SUMMARY ===")
print(f"Total emails: {len(logs)}")
print(f"Successfully sent: {sent_count}")
print(f"Failed: {failed_count}")

db.close()
