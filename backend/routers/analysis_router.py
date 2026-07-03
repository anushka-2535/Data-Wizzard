from fastapi import APIRouter, Cookie
import uuid
import datetime
from models import AnalyzeModel
from database import history_collection, sessions_collection
from auth_utils import get_current_user
from ml_engine import run_ml_analysis
from ai_engine import generate_dashboard_summary

router = APIRouter()

@router.get("/api/status")
async def status():
    return {"status": "connected"}

@router.post("/api/analyze")
async def analyze(data: AnalyzeModel, session_id: str = Cookie(None)):
    user = await get_current_user(session_id)
    
    # 1. Run Machine Learning Models locally
    ml_results = run_ml_analysis(data.data, data.target)
    
    # 2. Extract Generative AI Summary passing in the ML findings
    ai_summary = generate_dashboard_summary(
        ml_results["record_count"], 
        data.target, 
        ml_results["trend"], 
        ml_results["anomalies"],
        data.api_key,
        ml_results["predictions"]
    )
    
    report_id = "REP-" + str(uuid.uuid4())[:8].upper()
    
    # 3. Store analysis inside MongoDB
    await history_collection.insert_one({
        "user_id": user["_id"],
        "id": report_id,
        "source": "AI + ML Analytics",
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "status": "Verified"
    })
    
    return {
        "trend_flow": ml_results["trend"],
        "anomalies_detected": ml_results["anomalies"],
        "future_predictions": ml_results["predictions"],
        "report_id": report_id,
        "executive_summary": ai_summary,
        "model_used": ml_results.get("model_used", "Linear"),
        "accuracy_score": ml_results.get("accuracy_score", 0.0)
    }

@router.get("/api/history")
async def get_history(session_id: str = Cookie(None)):
    if not session_id:
        return {"history": []}
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        return {"history": []}
    
    cursor = history_collection.find({"user_id": session["user_id"]}).sort("timestamp", -1).limit(10)
    history = await cursor.to_list(length=10)
    
    return {
        "history": [
            {
                "id": h["id"], 
                "source": h["source"], 
                "timestamp": h["timestamp"], 
                "status": h["status"]
            } 
            for h in history
        ]
    }
