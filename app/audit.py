# app/audit.py
from app.models import SessionLocal, AuditLog
import datetime

def log_event(user, action, file_id=None, result="OK", details=None):
    db = SessionLocal()
    entry = AuditLog(user=user, action=action, file_id=file_id, result=result, details=details)
    db.add(entry)
    db.commit()
    db.close()
