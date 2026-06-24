# api/services/db_service.py
from sqlalchemy.orm import Session
from config.models import QueryHistory, Login
import json

def save_query_history(db: Session, username: str, session_id: str, question: str, interpretation: dict):
    """
    Save one agent query result into DB
    """
    record = QueryHistory(
        username=username,
        session_id=session_id,
        question=question,
        interpretation=json.dumps(interpretation)
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    print("[DEBUG] Saved query to DB:", record.id)
    return record


def get_user_by_email(db: Session, email: str):
    """
    Fetch user by email.
    """
    return db.query(Login).filter(Login.email == email).first()

