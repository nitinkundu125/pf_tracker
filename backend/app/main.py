from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Correctness-first portfolio tracker",
    version="0.1.0"
)

# CORS (Allow all for PWA/Localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# ... (router includes)

app.include_router(api_router, prefix="/api/v1")

# Serve Frontend (Static)
# Use absolute path to be safe
current_dir = os.path.dirname(os.path.abspath(__file__)) # app/app
# We are running from /app, and static is at /app/static
# But main.py is in /app/app/main.py. 
# Depending on where we run, let's look for "static" relative to current working directory (usually /app)
static_dir = os.path.join(os.getcwd(), "static")

if os.path.exists(static_dir):
    app.mount("/assets", StaticFiles(directory=os.path.join(static_dir, "assets")), name="assets")
    
    # Explicit Root Handler
    @app.get("/")
    def serve_root():
        return FileResponse(os.path.join(static_dir, "index.html"))

    # Catch-all for SPA
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path.startswith("api"):
            return {"detail": "Not Found"}
            
        file_path = os.path.join(static_dir, full_path)
        if os.path.exists(file_path):
             return FileResponse(file_path)
             
        # Fallback to index.html for React Router
        return FileResponse(os.path.join(static_dir, "index.html"))
else:
    @app.get("/")
    def read_root():
        return {
            "message": "System is running (Backend Only - Static files not found)",
            "cwd": os.getcwd(),
            "looking_in": static_dir,
            "contents": os.listdir(os.getcwd()) if os.path.exists(os.getcwd()) else "CWD not found"
        }
