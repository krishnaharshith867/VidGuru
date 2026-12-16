# config.py
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY_1    = os.getenv("GROQ_API_KEY_1")
GROQ_API_KEY_2    = os.getenv("GROQ_API_KEY_2")
GROQ_API_KEY_3    = os.getenv("GROQ_API_KEY_3")
GROQ_API_KEY_4    = os.getenv("GROQ_API_KEY_4")
GROQ_API_KEY_5    = os.getenv("GROQ_API_KEY_5")
GROQ_API_KEY_6    = os.getenv("GROQ_API_KEY_6")
GROQ_MODEL        = "llama-3.3-70b-versatile"
VISION_MODEL_GROQ = "meta-llama/llama-4-scout-17b-16e-instruct"
CHROMA_DB_PATH    = "./chromadb_store"
EMBEDDING_MODEL   = "all-MiniLM-L6-v2"
CHUNK_SIZE        = 1000
CHUNK_OVERLAP     = 200
MAX_CHUNKS_PER_QUERY = 5
