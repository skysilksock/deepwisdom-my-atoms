import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import init_db, config
from routers import users, conversations, messages, projects
from services.skill_service import list_skills

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Atoms API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(users.router)
app.include_router(conversations.router)
app.include_router(messages.router)
app.include_router(projects.router)

# Static file serving for projects
projects_path = os.path.join(os.path.dirname(__file__), "..", config["projects"]["storage_path"])
os.makedirs(os.path.abspath(projects_path), exist_ok=True)
app.mount("/preview", StaticFiles(directory=os.path.abspath(projects_path)), name="preview")

@app.get("/api/skills")
def get_skills():
    return {"skills": list_skills()}

@app.get("/api/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    server_config = config["server"]
    uvicorn.run(
        "main:app",
        host=server_config["host"],
        port=server_config["port"],
        reload=True
    )
