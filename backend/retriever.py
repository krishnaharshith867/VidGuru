# retriever.py
from sentence_transformers import SentenceTransformer
import chromadb
from config import CHROMA_DB_PATH, EMBEDDING_MODEL, MAX_CHUNKS_PER_QUERY

model         = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)


def get_collection(user_id: str):
    """Get user's ChromaDB collection. Returns None if doesn't exist."""
    try:
        return chroma_client.get_collection(name=f"user_{user_id}")
    except Exception:
        return None


def retrieve(user_id: str, query: str, video_id: str = None, n_results: int = MAX_CHUNKS_PER_QUERY) -> list[dict]:
    """
    Search user's collection for chunks relevant to query.
    If video_id given → search only that video.
    If no video_id   → search across ALL user's videos.
    Returns list of {text, source, video_id, timestamp, score}
    """
    collection = get_collection(user_id)
    if not collection:
        return []

    query_embedding = model.encode(query).tolist()

    where = {"video_id": video_id} if video_id else None

    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"]
        )
    except Exception as e:
        print(f"❌ Retrieval error: {e}")
        return []

    chunks = []
    docs       = results["documents"][0]
    metadatas  = results["metadatas"][0]
    distances  = results["distances"][0]

    for doc, meta, dist in zip(docs, metadatas, distances):
        score = round(1 - dist, 4)   # cosine distance → similarity score
        if score < 0.3:              # skip low relevance chunks
            continue
        chunks.append({
            "text":         doc,
            "source":       meta.get("source"),        # "transcript" or "vision"
            "video_id":     meta.get("video_id"),
            "timestamp":    meta.get("timestamp"),     # only for vision chunks
            "content_type": meta.get("content_type"), # only for vision chunks
            "score":        score,
        })

    # Sort by score descending
    chunks.sort(key=lambda x: x["score"], reverse=True)
    return chunks


def retrieve_by_timestamp(user_id: str, video_id: str, timestamp: float, window: float = 30.0) -> list[dict]:
    """
    Get all vision chunks near a specific timestamp (±window seconds).
    Useful for 'what was shown at 2:30 in this video?'
    """
    collection = get_collection(user_id)
    if not collection:
        return []

    results = collection.get(
        where={
            "$and": [
                {"video_id":  {"$eq": video_id}},
                {"source":    {"$eq": "vision"}},
                {"timestamp": {"$gte": timestamp - window}},
                {"timestamp": {"$lte": timestamp + window}},
            ]
        },
        include=["documents", "metadatas"]
    )

    chunks = []
    for doc, meta in zip(results["documents"], results["metadatas"]):
        chunks.append({
            "text":         doc,
            "source":       "vision",
            "video_id":     meta.get("video_id"),
            "timestamp":    meta.get("timestamp"),
            "content_type": meta.get("content_type"),
            "score":        1.0,   # exact match by timestamp
        })

    chunks.sort(key=lambda x: x["timestamp"])
    return chunks


def build_context_for_llm(chunks: list[dict]) -> str:
    """
    Format retrieved chunks into a clean context string for the LLM prompt.
    Groups transcript and vision chunks separately for clarity.
    """
    transcript_chunks = [c for c in chunks if c["source"] == "transcript"]
    vision_chunks     = [c for c in chunks if c["source"] == "vision"]

    parts = []

    if transcript_chunks:
        parts.append("── TRANSCRIPT CONTEXT ──")
        for c in transcript_chunks:
            parts.append(f"[relevance: {c['score']}]\n{c['text']}")

    if vision_chunks:
        parts.append("\n── VISUAL CONTEXT ──")
        for c in vision_chunks:
            ts  = c.get("timestamp", 0)
            ts_str = f"{int(ts // 60)}:{int(ts % 60):02d}"
            parts.append(f"[{ts_str} | relevance: {c['score']}]\n{c['text']}")

    return "\n\n".join(parts)
