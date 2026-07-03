from fastapi import APIRouter, Response, Cookie
import uuid
from models import RegisterModel, LoginModel
from database import users_collection, sessions_collection

router = APIRouter()

@router.post("/api/register")
async def register(user: RegisterModel, response: Response):
    # Hackathon Note: Bypass auth logic for demo
    existing_user = await users_collection.find_one({"email": user.email})
    if existing_user:
        user_id = existing_user["_id"]
    else:
        user_dict = user.dict()
        user_dict["password"] = ""
        result = await users_collection.insert_one(user_dict)
        user_id = result.inserted_id
        
    session_id = str(uuid.uuid4())
    await sessions_collection.insert_one({"session_id": session_id, "user_id": user_id})
    response.set_cookie(key="session_id", value=session_id, httponly=False)
    
    return {"user": {"fname": user.fname, "lname": user.lname, "email": user.email}}

@router.post("/api/login")
async def login(user: LoginModel, response: Response):
    db_user = await users_collection.find_one({"email": user.email})
    if not db_user:
        names = user.email.split('@')[0].split('.')
        fname = names[0].capitalize()
        lname = names[1].capitalize() if len(names) > 1 else "User"
        db_user = {"fname": fname, "lname": lname, "email": user.email, "password": ""}
        result = await users_collection.insert_one(db_user)
        db_user["_id"] = result.inserted_id
        
    session_id = str(uuid.uuid4())
    await sessions_collection.insert_one({"session_id": session_id, "user_id": db_user["_id"]})
    response.set_cookie(key="session_id", value=session_id, httponly=True)
    
    return {"user": {
        "fname": db_user.get("fname", ""), 
        "lname": db_user.get("lname", ""), 
        "email": db_user.get("email", "")
    }}

@router.post("/api/logout")
async def logout(response: Response, session_id: str = Cookie(None)):
    if session_id:
        await sessions_collection.delete_one({"session_id": session_id})
    response.delete_cookie("session_id")
    return {"detail": "Logged out"}
