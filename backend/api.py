# api.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from auth import (
    get_current_user, create_user, login_user, init_db,
    get_user_videos, delete_user_video, clear_chat_history
)
from pipeline import process_new_video, get_or_create_session, end_session, generate_exercises

app = FastAPI(title="VidGuru API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Startup ────────────────────────────────────────────────────────────────────

@app.on_event("startup")
def startup():
    init_db()


# ── Models ─────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class ProcessVideoRequest(BaseModel):
    url: str

class ChatRequest(BaseModel):
    video_id:    str
    question:    str
    video_title: str = ""


# ── Auth ───────────────────────────────────────────────────────────────────────

@app.post("/auth/register")
def register(req: RegisterRequest):
    result = create_user(req.username, req.password)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result   # includes access_token so user is logged in immediately

@app.post("/auth/login")
def login(req: LoginRequest):
    result = login_user(req.username, req.password)
    if "error" in result:
        raise HTTPException(status_code=401, detail=result["error"])
    return result   # {access_token, token_type, user_id, username}

@app.get("/auth/me")
def me(user=Depends(get_current_user)):
    return user


# ── Video Library ──────────────────────────────────────────────────────────────

@app.get("/videos")
def list_videos(user=Depends(get_current_user)):
    """Return all videos the user has processed."""
    videos = get_user_videos(user["user_id"])
    # Convert datetime to string for JSON
    for v in videos:
        if v.get("processed_at"):
            v["processed_at"] = str(v["processed_at"])
    return {"videos": videos}

@app.post("/video/process")
def process_video(req: ProcessVideoRequest, user=Depends(get_current_user)):
    result = process_new_video(req.url, user["user_id"])
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    return result

@app.delete("/video/{video_id}")
def delete_video(video_id: str, user=Depends(get_current_user)):
    delete_user_video(user["user_id"], video_id)
    end_session(user["user_id"], video_id)
    return {"message": "Video deleted"}

@app.get("/video/{video_id}/exercises")
def get_exercises(video_id: str, difficulty: str = "medium", user=Depends(get_current_user)):
    result = generate_exercises(user["user_id"], video_id, difficulty)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


# ── Chat ───────────────────────────────────────────────────────────────────────

@app.post("/chat")
def chat(req: ChatRequest, user=Depends(get_current_user)):
    session = get_or_create_session(
        user_id=user["user_id"],
        video_id=req.video_id,
        video_title=req.video_title
    )
    return session.chat(req.question)

@app.get("/chat/{video_id}/history")
def get_history(video_id: str, user=Depends(get_current_user)):
    session = get_or_create_session(user["user_id"], video_id)
    return {"history": session.get_history()}

@app.delete("/chat/{video_id}/session")
def clear_session(video_id: str, user=Depends(get_current_user)):
    end_session(user["user_id"], video_id)
    clear_chat_history(user["user_id"], video_id)
    return {"message": "Session cleared"}


# ── Health ─────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "VidGuru API", "version": "2.0.0"}