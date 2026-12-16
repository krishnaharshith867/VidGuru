# embedder.py
import chromadb
from sentence_transformers import SentenceTransformer
from config import CHROMA_DB_PATH, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP

model = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)


def chunk_text(text: str) -> list[str]:
    """Split text into overlapping chunks without cutting mid-sentence."""
    sentences = text.replace("\n", " ").split(". ")
    chunks, current, current_len = [], [], 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        words = len(sentence.split())

        if current_len + words > CHUNK_SIZE and current:
            chunks.append(". ".join(current) + ".")
            # keep last few sentences as overlap
            overlap, overlap_len = [], 0
            for s in reversed(current):
                overlap_len += len(s.split())
                overlap.insert(0, s)
                if overlap_len >= CHUNK_OVERLAP:
                    break
            current, current_len = overlap, overlap_len

        current.append(sentence)
        current_len += words

    if current:
        chunks.append(". ".join(current) + ".")

    return chunks


def embed_video(user_id: str, video_id: str, transcript: dict, vision_results: list) -> dict:
    """
    Chunk transcript + vision context → embed → store in ChromaDB.
    Collection name: user_{user_id}  (one collection per user, metadata filters by video)
    """
    collection = chroma_client.get_or_create_collection(
        name=f"user_{user_id}",
        metadata={"hnsw:space": "cosine"}
    )

    documents, embeddings, metadatas, ids = [], [], [], []

    # ── 1. Transcript chunks ──────────────────────────────────────────────────
    chunks = chunk_text(transcript["full_text"])
    for i, chunk in enumerate(chunks):
        doc_id = f"{video_id}_transcript_{i}"
        documents.append(chunk)
        embeddings.append(model.encode(chunk).tolist())
        metadatas.append({
            "video_id":    video_id,
            "source":      "transcript",
            "chunk_index": i,
        })
        ids.append(doc_id)

    # ── 2. Vision chunks (one doc per frame) ─────────────────────────────────
    for result in vision_results:
        ts        = result.get("timestamp", 0)
        minutes   = int(ts // 60)
        seconds   = int(ts % 60)
        time_str  = f"{minutes}:{seconds:02d}"

        # Build a rich text blob from the frame so it's searchable
        parts = [f"[{time_str}] {result.get('concept', '')}"]
        if result.get("code"):     parts.append(f"CODE: {result['code']}")
        if result.get("terminal"): parts.append(f"TERMINAL: {result['terminal']}")
        if result.get("diagram"):  parts.append(f"DIAGRAM: {result['diagram']}")
        if result.get("text"):     parts.append(f"SLIDE: {result['text']}")

        doc       = "\n".join(parts)
        doc_id    = f"{video_id}_vision_{int(ts)}"

        documents.append(doc)
        embeddings.append(model.encode(doc).tolist())
        metadatas.append({
            "video_id":     video_id,
            "source":       "vision",
            "timestamp":    ts,
            "content_type": result.get("content_type", "unknown"),
        })
        ids.append(doc_id)

    # ── 3. Upsert into ChromaDB ───────────────────────────────────────────────
    collection.upsert(
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )

    print(f"✅ Embedded {len(chunks)} transcript chunks + {len(vision_results)} vision frames")
    print(f"   Collection: user_{user_id} | Video: {video_id}")

    return {
        "user_id":         user_id,
        "video_id":        video_id,
        "transcript_chunks": len(chunks),
        "vision_chunks":   len(vision_results),
        "total_stored":    len(documents)
    }


def delete_video_embeddings(user_id: str, video_id: str):
    """Remove all chunks for a specific video from a user's collection."""
    collection = chroma_client.get_or_create_collection(name=f"user_{user_id}")
    results    = collection.get(where={"video_id": video_id})
    if results["ids"]:
        collection.delete(ids=results["ids"])
        print(f"🗑️  Deleted {len(results['ids'])} chunks for video {video_id}")
