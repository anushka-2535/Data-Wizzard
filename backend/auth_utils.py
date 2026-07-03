from fastapi import HTTPException, Cookie
from passlib.context import CryptContext
from database import sessions_collection, users_collection

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def get_current_user(session_id: str = Cookie(None)):
    """
    Validates cookies to authenticate session.
    """
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
        
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
        
    user = await users_collection.find_one({"_id": session["user_id"]})
    if not user:
        raise HTTPException(status_code=401, detail="User profile not found")
        
    return user
