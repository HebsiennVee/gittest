# from fastapi import APIRouter, Form, Depends
# from api.services import run_nl2sql_service
# from sqlalchemy.orm import Session
# from config.db_config import get_db
# router = APIRouter()

# @router.post("/query")
# def nl2sql_query(
#     username: str = Form(...),
#     session_id: str = Form(...),
#     question: str = Form(...),
#     db: Session = Depends(get_db)
# ):
#     try:
#         # ✅ Use the function that also saves to DB
#         data = run_nl2sql_service(db, username, session_id, question)
#         print("[DEBUG] Interpretation agent result:", data)

#         return {
#             "success": True,
#             "data": data,
#             "message": "Query processed successfully"
#         }

#     except Exception as e:
#         return {
#             "success": False,
#             "data": None,
#             "message": str(e)
#         }



from fastapi import APIRouter, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from config.db_config import get_db
from api.services import *
from config.models import Login

router = APIRouter()


@router.post("/query")
def nl2sql_query(
    username: str = Form(...),
    session_id: str = Form(...),
    question: str = Form(...),
    db: Session = Depends(get_db)
):
    try:
        print("🚀 API HIT")
        print("User:", username)
        print("Session:", session_id)
        print("Question:", question)

        # ✅ THIS CALL MUST RETURN crew.run()
        data = run_nl2sql_service(
            db=db,
            username=username,
            session_id=session_id,
            question=question
        )

        print("✅ Crew finished:", data)

        return {
            "success": True,
            "data": data,
            "message": "Query processed successfully"
        }

    except Exception as e:
        print("❌ API ERROR:", str(e))

        return {
            "success": False,
            "data": None,
            "message": str(e)
        }
    

    
@router.post("/login")
def login(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Login API that calls the auth service.
    """
    try:
        result = login_service(db, email=email, password=password)
        
        # Return flattened response
        return {
            "success": True,
            "username": result["username"],
            "role": result["role"],
            "message": "Logged in successfully"
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


    
@router.post("/refresh")
def refresh_memory(
    session_id: str = Form(...),
):
    """
    API to clear/refresh disk cache for a given session_id.
    """
    try:
        cleared = clear_session_cache(session_id)
        return {
            "success": True,
            "data": {"session_id": session_id, "cleared": cleared},
            "message": "Session memory refreshed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))