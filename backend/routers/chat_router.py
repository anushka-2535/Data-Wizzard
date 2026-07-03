from fastapi import APIRouter, Cookie
from models import ChatModel
from auth_utils import get_current_user
from ai_engine import generate_chat_response

router = APIRouter()

@router.post("/api/chat")
async def chat(data: ChatModel, session_id: str = Cookie(None)):
    """ Securely fetches Generative Chat based on provided payload """
    # Checks cookie authorization implicitly
    user = await get_current_user(session_id)
    
    # Chat with Context Database Injection via Gemini API
    response_text = generate_chat_response(data.prompt, data.context_data, data.api_key)
    
    return {"response": response_text}
