import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from dotenv import load_dotenv

# Import Modular Python files
from routers import auth_router, analysis_router, chat_router

# Initialization
load_dotenv()
app = FastAPI(title="Data Vizzard AI Protocol")

# Include the partitioned systems seamlessly
app.include_router(auth_router.router)
app.include_router(analysis_router.router)
app.include_router(chat_router.router)

@app.get("/")
def serve_index():
    """ Bridges the Backend structural APIs to the graphical User Interface """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_path = os.path.join(base_dir, "..", "frontend", "index.html")
    return FileResponse(frontend_path)
