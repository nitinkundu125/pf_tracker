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
# Check if "static" directory exists (Docker will copy it here)
if os.path.exists("static"):
    app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")
    
    # Catch-all for SPA (return index.html)
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        # Allow API calls to pass through
        if full_path.startswith("api"):
            return {"detail": "Not Found"} # Let FastAPI handle 404 for API
            
        # Check if file exists in static (e.g. favicon.ico)
        if os.path.exists(f"static/{full_path}"):
             return FileResponse(f"static/{full_path}")
             
        return FileResponse("static/index.html")
else:
    @app.get("/")
    def read_root():
        return {"message": "System is running (Backend Only - Static files not found)"}
