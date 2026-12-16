# auth.py
import uuid
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
import psycopg2
import os

# -- Config -------------------------------------------------------------------
SECRET_KEY  = os.getenv("SECRET_KEY", "change-this-in-production")
ALGORITHM   = "HS256"
TOKEN_EXPIRE_HOURS = 24 * 7

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:vidguru123@127.0.0.1:5432/vidguru")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# -- DB Connection -------------------------------------------------------------

def get_conn():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id    TEXT PRIMARY KEY,
            username   TEXT UNIQUE NOT NULL,
            password   TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS videos (
            video_id   TEXT PRIMARY KEY,
            user_id    TEXT NOT NULL REFERENCES users(user_id),
            url        TEXT NOT NULL,
            title      TEXT,
            added_at   TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id         SERIAL PRIMARY KEY,
            user_id    TEXT NOT NULL REFERENCES users(user_id),
            video_id   TEXT,
            role       TEXT NOT NULL,
            content    TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("? DB initialised")


# -- Password Utils ------------------------------------------------------------

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# -- JWT Utils -----------------------------------------------------------------

def create_token(user_id: str, username: str) -> str:
    payload = {
        "user_id":  user_id,
        "username": username,
        "exp":      datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# -- Auth Functions ------------------------------------------------------------

def create_user(username: str, password: str) -> dict:
    if len(username) < 3:
        return {"error": "Username must be at least 3 characters"}
    if len(password) < 6:
        return {"error": "Password must be at least 6 characters"}
    conn = get_conn()
    cur  = conn.cursor()
    try:
        user_id = str(uuid.uuid4())
        cur.execute(
            "INSERT INTO users (user_id, username, password) VALUES (%s, %s, %s)",
            (user_id, username.lower().strip(), hash_password(password))
        )
        conn.commit()
        return {"user_id": user_id, "username": username, "access_token": create_token(user_id, username.lower().strip()), "token_type": "bearer", "user_id": user_id, "username": username}
    except psycopg2.errors.UniqueViolation:
        return {"error": "Username already taken"}
    finally:
        cur.close()
        conn.close()


def login_user(username: str, password: str) -> dict:
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            "SELECT user_id, username, password FROM users WHERE username = %s",
            (username.lower().strip(),)
        )
        row = cur.fetchone()
        if not row:
            return {"error": "Invalid username or password"}
        user_id, uname, hashed = row
        if not verify_password(password, hashed):
            return {"error": "Invalid username or password"}
        token = create_token(user_id, uname)
        return {"access_token": token, "token_type": "bearer", "user_id": user_id, "username": uname}
    finally:
        cur.close()
        conn.close()


# -- Video History -------------------------------------------------------------

def save_video_to_db(user_id: str, url: str, title: str) -> dict:
    conn = get_conn()
    cur  = conn.cursor()
    try:
        # Check if already saved for this user
        cur.execute(
            "SELECT video_id FROM videos WHERE user_id = %s AND url = %s",
            (user_id, url)
        )
        existing = cur.fetchone()
        if existing:
            return {"video_id": existing[0], "already_exists": True}
        video_id = str(uuid.uuid4())
        cur.execute(
            "INSERT INTO videos (video_id, user_id, url, title) VALUES (%s, %s, %s, %s)",
            (video_id, user_id, url, title)
        )
        conn.commit()
        return {"video_id": video_id, "already_exists": False}
    finally:
        cur.close()
        conn.close()


def get_user_videos(user_id: str) -> list:
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            "SELECT video_id, url, title, added_at FROM videos WHERE user_id = %s ORDER BY added_at DESC",
            (user_id,)
        )
        rows = cur.fetchall()
        return [
            {"video_id": r[0], "url": r[1], "title": r[2], "added_at": str(r[3])}
            for r in rows
        ]
    finally:
        cur.close()
        conn.close()


# -- Chat History --------------------------------------------------------------

def save_chat_message(user_id: str, video_id: str, role: str, content: str):
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO chat_history (user_id, video_id, role, content) VALUES (%s, %s, %s, %s)",
            (user_id, video_id, role, content)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


def get_chat_history(user_id: str, video_id: str) -> list:
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            """SELECT role, content, created_at FROM chat_history
               WHERE user_id = %s AND video_id = %s
               ORDER BY created_at ASC""",
            (user_id, video_id)
        )
        rows = cur.fetchall()
        return [{"role": r[0], "content": r[1], "created_at": str(r[2])} for r in rows]
    finally:
        cur.close()
        conn.close()


# -- FastAPI Dependency --------------------------------------------------------

def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    return decode_token(token)


def delete_user_video(user_id: str, video_id: str):
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM videos WHERE user_id = %s AND video_id = %s",
            (user_id, video_id)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


def clear_chat_history(user_id: str, video_id: str):
    conn = get_conn()
    cur  = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM chat_history WHERE user_id = %s AND video_id = %s",
            (user_id, video_id)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


# -- Aliases for pipeline.py compatibility ------------------------------------
save_video       = save_video_to_db
save_message     = save_chat_message
load_chat_history = get_chat_history
