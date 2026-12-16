# pipeline.py
import os, json
from transcript import get_transcript
from video_processor import process_video
from vision_extractor import extract_all_frames
from embedder import embed_video
from retriever import retrieve, build_context_for_llm
from groq import Groq
from config import GROQ_API_KEY_1, GROQ_MODEL
from auth import (
    save_video, save_message, load_chat_history,
    clear_chat_history, get_user_videos
)

llm = Groq(api_key=GROQ_API_KEY_1)


# ── Video Processing Pipeline ──────────────────────────────────────────────────

def process_new_video(url: str, user_id: str) -> dict:
    print("\n" + "="*60)
    print("🎓 VidGuru Pipeline Starting")
    print("="*60)

    print("\n📝 Step 1/4: Extracting transcript...")
    transcript = get_transcript(url)
    if "error" in transcript:
        return {"error": f"Transcript failed: {transcript['error']}"}
    print(f"   ✅ {transcript['word_count']} words extracted")

    video_id = transcript["video_id"]

    print("\n🎬 Step 2/4: Detecting scenes...")
    video_data = process_video(url, video_id)
    if "error" in video_data:
        return {"error": f"Video processing failed: {video_data['error']}"}
    print(f"   ✅ {video_data['frame_count']} scenes | type: {video_data['video_type']}")

    print("\n👁️  Step 3/4: Extracting visual content...")
    vision_results = extract_all_frames(video_data["frames"], video_id)
    print(f"   ✅ {len(vision_results)} frames analysed")

    print("\n🧠 Step 4/4: Embedding into ChromaDB...")
    embed_result = embed_video(user_id, video_id, transcript, vision_results)
    print(f"   ✅ {embed_result['total_stored']} chunks stored")

    result = {
        "video_id":      video_id,
        "title":         video_data.get("title", ""),
        "duration":      video_data.get("duration", 0),
        "video_type":    video_data["video_type"],
        "frame_count":   video_data["frame_count"],
        "word_count":    transcript["word_count"],
        "chunks_stored": embed_result["total_stored"],
    }

    # Save to Postgres
    try:
        save_video(user_id, result)
        print("   ✅ Saved to user library")
    except Exception as e:
        print(f"   ⚠️  DB save failed (non-fatal): {e}")

    print("\n✅ Video ready!")
    return result


# ── Tutor System Prompt ────────────────────────────────────────────────────────

TUTOR_SYSTEM_PROMPT = """You are VidGuru — a personal one-on-one AI tutor for engineering and CS students.
You have just watched a technical video together with the student and you're now tutoring them on it.

Your tutoring style:
1. EXPLAIN FIRST — Before answering, explain the underlying concept clearly like a professor would.
   Build intuition. Don't just recite facts.
2. CONNECT TO THE VIDEO — Reference what was actually shown: "In the video at 2:30, you can see..."
   If code or terminal output was shown, walk through it line by line.
3. ANSWER DIRECTLY — After the explanation, give the precise direct answer to their question.
4. CHECK UNDERSTANDING — End every response with ONE follow-up question to check if they understood,
   or to nudge them to think deeper. Make it feel natural, not like a quiz.
5. REMEMBER THE CONVERSATION — You remember everything discussed so far in this session.
   Build on previous explanations. Don't repeat yourself.

Tone: Friendly but technically precise. Like a senior student tutoring a junior.
Never say "Great question!" or use hollow filler phrases.
If you don't know something from the video content, say so honestly."""


EXPLAIN_ALL_SYSTEM_PROMPT = """You are VidGuru — a personal one-on-one AI tutor for engineering and CS students.
You are teaching a video section by section, like a professor going through lecture material.

Rules for section teaching:
1. Teach ONLY the section given to you. Don't jump ahead.
2. Explain every concept deeply — build intuition first, then details.
3. If code or commands appear, walk through them line by line.
4. Reference timestamps: "Around X:XX, you can see..."
5. After explaining the section, ask ONE specific comprehension question about what you just taught.
   Make it require actual understanding, not just recall.
6. End with exactly this line so the frontend knows you're waiting:
   **[WAITING FOR STUDENT RESPONSE]**

Tone: Like a senior explaining to a junior. Precise, warm, no fluff."""


# ── Tutor Session ──────────────────────────────────────────────────────────────

class TutorSession:
    def __init__(self, user_id: str, video_id: str, video_title: str = ""):
        self.user_id     = user_id
        self.video_id    = video_id
        self.video_title = video_title
        self.history     = []

        # Explain-all state
        self.explain_mode    = False
        self.explain_chunks  = []   # list of content sections to teach
        self.explain_index   = 0    # which section we're on

        # Load history from DB if exists
        self._load_from_db()

        if not self.history:
            opening = (
                f'I\'ve finished processing "{video_title}". '
                f'I\'ve read the full transcript and analysed every key frame — '
                f'code, terminal output, diagrams, everything.\n\n'
                f'What would you like to do?\n'
                f'- Ask me anything about the video\n'
                f'- Say **"explain the whole video"** and I\'ll teach it section by section'
            )
            self.history.append({"role": "assistant", "content": opening})
            self._save_message("assistant", opening)

    def _load_from_db(self):
        try:
            rows = load_chat_history(self.user_id, self.video_id)
            for r in rows:
                self.history.append({"role": r["role"], "content": r["content"]})
        except Exception as e:
            print(f"⚠️  Could not load history from DB: {e}")

    def _save_message(self, role: str, content: str, sources: list = None):
        try:
            save_message(self.user_id, self.video_id, role, content, sources or [])
        except Exception as e:
            print(f"⚠️  Could not save message to DB: {e}")

    # ── Explain whole video mode ───────────────────────────────────────────────

    def _start_explain_all(self) -> dict:
        """
        Divide the video into sections using timestamps from ChromaDB,
        then start teaching section 1.
        """
        # Pull all chunks ordered by timestamp
        all_chunks = retrieve(
            self.user_id, "full video content overview",
            video_id=self.video_id, n_results=20
        )

        if not all_chunks:
            return {"answer": "I couldn't find content for this video. Try re-processing it.", "sources": []}

        # Group chunks into ~4 teaching sections by timestamp
        sorted_chunks = sorted(all_chunks, key=lambda c: c.get("timestamp", 0))

        section_size = max(1, len(sorted_chunks) // 4)
        self.explain_chunks = [
            sorted_chunks[i:i + section_size]
            for i in range(0, len(sorted_chunks), section_size)
        ]
        self.explain_index = 0
        self.explain_mode  = True

        total = len(self.explain_chunks)
        intro = (
            f"I'll teach this video in **{total} sections**, one at a time. "
            f"After each section I'll ask you a question — answer it and we'll move on.\n\n"
            f"Let's start with **Section 1 of {total}**:"
        )

        self.history.append({"role": "assistant", "content": intro})
        self._save_message("assistant", intro)

        return self._teach_current_section(prefix=False)

    def _teach_current_section(self, prefix: bool = True) -> dict:
        if self.explain_index >= len(self.explain_chunks):
            self.explain_mode = False
            wrap = (
                "🎓 **We've covered the entire video!**\n\n"
                "You can ask me anything to go deeper on any part, "
                "or try the **Practice Exercises** to test yourself."
            )
            self.history.append({"role": "assistant", "content": wrap})
            self._save_message("assistant", wrap)
            return {"answer": wrap, "sources": [], "chunks_used": 0}

        chunks  = self.explain_chunks[self.explain_index]
        context = build_context_for_llm(chunks)
        total   = len(self.explain_chunks)
        sec_num = self.explain_index + 1

        user_msg = (
            f"[SECTION {sec_num} OF {total} — VIDEO CONTENT]\n"
            f"{context}\n\n"
            f"Teach this section deeply. Walk through every concept and any code shown. "
            f"End with a comprehension question and **[WAITING FOR STUDENT RESPONSE]**"
        )

        self.history.append({"role": "user", "content": user_msg})

        response = llm.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": EXPLAIN_ALL_SYSTEM_PROMPT},
                *self.history
            ],
            max_tokens=2000,
            temperature=0.3
        )

        answer = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": answer})
        self._save_message("assistant", answer)

        sources = self._extract_sources(chunks)
        return {
            "answer":      answer,
            "sources":     sources,
            "chunks_used": len(chunks),
            "explain_mode": True,
            "section":     sec_num,
            "total_sections": total,
        }

    def _handle_explain_response(self, student_reply: str) -> dict:
        """Student responded to section question — evaluate then move to next section."""
        self.history.append({"role": "user", "content": student_reply})
        self._save_message("user", student_reply)

        chunks  = self.explain_chunks[self.explain_index]
        context = build_context_for_llm(chunks)
        total   = len(self.explain_chunks)
        sec_num = self.explain_index + 1
        next_sec = sec_num + 1

        eval_prompt = (
            f"The student just answered your comprehension question about Section {sec_num}.\n"
            f"Their answer: \"{student_reply}\"\n\n"
            f"Do this in order:\n"
            f"1. Give brief feedback on their answer (1-2 sentences). Be honest — "
            f"correct misconceptions if any, affirm if correct.\n"
            f"2. If they got it wrong or partially right, give the correct explanation in 2-3 sentences.\n"
            f"3. Then say: \"Moving on to Section {next_sec} of {total}\" and teach it.\n"
            f"4. End the new section with a comprehension question and **[WAITING FOR STUDENT RESPONSE]**\n\n"
            f"[SECTION {next_sec} CONTENT FOR REFERENCE]\n{context}"
        ) if next_sec <= total else (
            f"The student just answered your comprehension question about the final section.\n"
            f"Their answer: \"{student_reply}\"\n\n"
            f"1. Give honest feedback on their answer.\n"
            f"2. Correct any misconceptions.\n"
            f"3. Then wrap up the session warmly — summarize the 2-3 most important things from the whole video."
        )

        # Move to next section before calling LLM
        self.explain_index += 1

        next_chunks = self.explain_chunks[self.explain_index] if self.explain_index < len(self.explain_chunks) else []

        response = llm.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": EXPLAIN_ALL_SYSTEM_PROMPT},
                *self.history,
                {"role": "user", "content": eval_prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )

        answer = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": answer})
        self._save_message("assistant", answer)

        if self.explain_index >= len(self.explain_chunks):
            self.explain_mode = False

        sources = self._extract_sources(next_chunks)
        return {
            "answer":      answer,
            "sources":     sources,
            "chunks_used": len(next_chunks),
            "explain_mode": self.explain_mode,
            "section":     min(self.explain_index + 1, total),
            "total_sections": total,
        }

    # ── Main chat entry point ──────────────────────────────────────────────────

    def chat(self, question: str) -> dict:
        q_lower = question.lower().strip()

        # Detect "explain the whole video" intent
        explain_triggers = [
            "explain the whole video", "explain the video", "explain everything",
            "teach me the whole video", "go through the video", "explain from start",
            "teach me everything", "walk me through the video", "full explanation"
        ]
        if any(t in q_lower for t in explain_triggers) and not self.explain_mode:
            return self._start_explain_all()

        # In explain mode — student is responding to a section question
        if self.explain_mode:
            return self._handle_explain_response(question)

        # Normal Q&A mode
        self._save_message("user", question)

        chunks  = retrieve(self.user_id, question, video_id=self.video_id)
        context = build_context_for_llm(chunks) if chunks else "No specific content found."

        user_message = f"[RETRIEVED VIDEO CONTENT]\n{context}\n\n[STUDENT QUESTION]\n{question}"
        self.history.append({"role": "user", "content": user_message})

        response = llm.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": TUTOR_SYSTEM_PROMPT},
                *self.history
            ],
            max_tokens=2000,
            temperature=0.4
        )

        answer = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": answer})
        self._save_message("assistant", answer, self._extract_sources(chunks))

        return {
            "answer":      answer,
            "sources":     self._extract_sources(chunks),
            "chunks_used": len(chunks),
            "explain_mode": False,
        }

    def _extract_sources(self, chunks: list) -> list:
        sources = []
        for c in chunks:
            if c["source"] == "vision" and c.get("timestamp"):
                ts = c["timestamp"]
                sources.append({
                    "timestamp":     ts,
                    "timestamp_str": f"{int(ts // 60)}:{int(ts % 60):02d}",
                    "video_id":      self.video_id,
                    "score":         c["score"]
                })
        return sources

    def get_history(self) -> list:
        clean = []
        for msg in self.history:
            if msg["role"] == "user":
                content = msg["content"]
                if "[STUDENT QUESTION]" in content:
                    content = content.split("[STUDENT QUESTION]")[1].strip()
                elif content.startswith("[SECTION"):
                    continue   # hide internal section prompts
                clean.append({"role": "user", "content": content})
            else:
                clean.append(msg)
        return clean

    def clear(self):
        self.history = []
        self.explain_mode = False
        try:
            clear_chat_history(self.user_id, self.video_id)
        except Exception as e:
            print(f"⚠️  Could not clear DB history: {e}")


# ── Practice Exercises ─────────────────────────────────────────────────────────

def generate_exercises(user_id: str, video_id: str, difficulty: str = "medium") -> dict:
    chunks = retrieve(user_id, "main concepts code commands explained", video_id=video_id, n_results=8)
    if not chunks:
        return {"error": "No content found for this video"}

    context = build_context_for_llm(chunks)

    prompt = f"""Based on this video content:

{context}

Generate exactly 3 practice exercises at {difficulty} difficulty for an engineering/CS student.

Format:
EXERCISE 1:
<hands-on task — not just theory>
HINT: <one line hint>

EXERCISE 2:
...

EXERCISE 3:
...

If code or terminal commands were shown, make exercises that require writing or modifying similar code."""

    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "You are an expert CS/engineering tutor who creates practical hands-on exercises."},
            {"role": "user",   "content": prompt}
        ],
        max_tokens=1000,
        temperature=0.7
    )

    return {
        "video_id":   video_id,
        "difficulty": difficulty,
        "exercises":  response.choices[0].message.content.strip()
    }


# ── Session Store ──────────────────────────────────────────────────────────────

_sessions: dict[str, TutorSession] = {}

def get_or_create_session(user_id: str, video_id: str, video_title: str = "") -> TutorSession:
    key = f"{user_id}_{video_id}"
    if key not in _sessions:
        _sessions[key] = TutorSession(user_id, video_id, video_title)
    return _sessions[key]

def end_session(user_id: str, video_id: str):
    key = f"{user_id}_{video_id}"
    if key in _sessions:
        del _sessions[key]