# api/services/nl2sql_service.py
from Agents.crew import NL2SQLCrew
from fastapi import HTTPException
import diskcache

crew = NL2SQLCrew()

from api.db_service import get_user_by_email, save_query_history

def run_nl2sql_service(db, username: str, session_id: str, question: str):
    """
    Runs the NL2SQL Crew and saves result to DB
    """
    result = crew.run(question=question, session_id=session_id)
    save_query_history(db, username, session_id, question, result)
    return result

def login_service(db, email: str, password: str):
    """
    Auth service: validate credentials and return user info.
    """
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Compare plain text password
    if user.password_hash != password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "username": user.username,
        "role": user.role
    }



def clear_session_cache(session_id: str, directory="agent_cache"):
    """
    Deletes the diskcache entry for a given session.
    Returns True if deleted, False if nothing to delete.
    """
    cache = diskcache.Cache(directory)
    key = f"nl2sql:{session_id}"

    existed = key in cache

    if existed:
        del cache[key]

    cache.close()
    return existed
