import os
import base64
import json
import time
import re
from groq import Groq
from config import (GROQ_API_KEY_1, GROQ_API_KEY_2, GROQ_API_KEY_3,
                    GROQ_API_KEY_4, GROQ_API_KEY_5, GROQ_API_KEY_6,
                    VISION_MODEL_GROQ)

# ── Clients — order matters: relay starts at index 0 ─────────────────────────
CLIENTS = [
    (Groq(api_key=GROQ_API_KEY_2), "groq2"),   # starts first (groq1 already warmed up by processor)
    (Groq(api_key=GROQ_API_KEY_3), "groq3"),
    (Groq(api_key=GROQ_API_KEY_4), "groq4"),
    (Groq(api_key=GROQ_API_KEY_5), "groq5"),
    (Groq(api_key=GROQ_API_KEY_6), "groq6"),
    (Groq(api_key=GROQ_API_KEY_1), "groq1"),

]
NUM_CLIENTS = len(CLIENTS)

# ── Tuning ────────────────────────────────────────────────────────────────────
MINI_BATCH_SIZE = 3     # frames per key before switching to next
DEFAULT_REST    = 30    # fallback rest (s) if wait time not in error message
COURTESY_REST   = 2     # small rest after clean batch to avoid immediate limit
# ─────────────────────────────────────────────────────────────────────────────

PROMPT = """You are analyzing a frame from an educational/technical video.

Extract ALL of the following if present:

1. CODE: Any code visible on screen (exact as shown)
2. TERMINAL: Any terminal commands or output
3. DIAGRAM: Describe any diagrams, flowcharts, architecture diagrams
4. TEXT: Any important text, headings, bullet points on slides
5. CONCEPT: What concept is being taught in this frame?

Respond in this exact JSON format:
{
    "code": "exact code here or null",
    "terminal": "terminal content here or null",
    "diagram": "diagram description here or null",
    "text": "slide text or null",
    "concept": "what is being taught here",
    "content_type": "code/terminal/diagram/slide/mixed"
}

Only respond with JSON, nothing else."""


# ── Helpers ───────────────────────────────────────────────────────────────────

def encode_image_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def parse_response(raw: str, timestamp: float, frame_path: str) -> dict:
    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        content = json.loads(raw)
        content["timestamp"]  = timestamp
        content["frame_path"] = frame_path
        return content
    except json.JSONDecodeError:
        return {
            "code": None, "terminal": None, "diagram": None,
            "text": raw, "concept": "unknown", "content_type": "unknown",
            "timestamp": timestamp, "frame_path": frame_path
        }


def is_rate_limit(e: Exception) -> tuple[bool, float]:
    """Returns (is_rate_limit, wait_seconds). Handles httpx 429 + Groq SDK errors."""
    s = str(e)
    hit = (
        "429"               in s or
        "rate_limit"        in s.lower() or
        "too many requests" in s.lower() or
        "ratelimit"         in s.lower()
    )
    if not hit:
        return False, 0.0
    match = re.search(r"try again in (\d+\.?\d*)s", s, re.IGNORECASE)
    wait  = float(match.group(1)) + 1.0 if match else DEFAULT_REST
    return True, wait


# ── Core frame call ───────────────────────────────────────────────────────────

def call_groq(client, client_name: str, frame: dict) -> dict:
    """Send one frame to one Groq client. Returns result dict or error dict."""
    frame_path = frame["frame_path"]
    timestamp  = frame["timestamp"]
    try:
        img = encode_image_base64(frame_path)
        response = client.chat.completions.create(
            model=VISION_MODEL_GROQ,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}},
                    {"type": "text",      "text": PROMPT}
                ]
            }],
            max_tokens=1000
        )
        raw    = response.choices[0].message.content.strip()
        result = parse_response(raw, timestamp, frame_path)
        result["api_used"] = client_name
        return result

    except Exception as e:
        limited, wait = is_rate_limit(e)
        print(f"   🔍 RAW ERROR: {str(e)[:200]}")
        return {"error": str(e), "is_limit": limited, "wait": wait,
                "timestamp": timestamp, "frame_path": frame_path}


# ── Mini-batch processor ──────────────────────────────────────────────────────

def run_batch(client, name: str, batch: list, batch_num: int) -> tuple[list, float]:
    """
    Process mini-batch sequentially with one client.
    Returns (results, rest_needed).
    Stops immediately on rate limit — unprocessed frames re-queued by caller.
    """
    results = []

    for i, frame in enumerate(batch):
        print(f"   [{name}] #{batch_num} frame {i+1}/{len(batch)} @ {int(frame['timestamp'])}s ", end="", flush=True)
        result = call_groq(client, name, frame)

        if "error" in result:
            if result["is_limit"]:
                print(f"⚠️  rate limit → rest {result['wait']:.1f}s")
                return results, result["wait"]   # stop batch, signal rest needed
            else:
                print(f"❌ {result['error'][:70]}")   # non-limit error, skip frame
        else:
            found = [k for k in ["code", "terminal", "diagram", "text"] if result.get(k)]
            print(f"✅ {', '.join(found) or 'text only'}")
            results.append(result)

    return results, 0.0   # clean finish


# ── Main orchestrator ─────────────────────────────────────────────────────────

def extract_all_frames(frames: list, video_id: str) -> list:
    """
    3-key relay strategy:
      groq2 → 3 frames → rests
      groq3 → 3 frames → rests  (groq2 recovering)
      groq1 → 3 frames → rests  (groq2/3 recovering)
      groq2 → next 3 frames ... (fully rested by now)

    While one key rests, the next key is working.
    No wasted time, no thundering-herd rate limits.
    """
    total      = len(frames)
    pending    = list(frames)
    results    = []
    rest_until = {name: 0.0 for _, name in CLIENTS}
    batch_num  = 0
    idx        = 0   # starts at 0 → groq2 (see CLIENTS order above)

    print(f"\n👁️  Processing {total} frames | {NUM_CLIENTS} keys | batch size: {MINI_BATCH_SIZE}")
    print(f"   Relay order: {' → '.join(n for _, n in CLIENTS)} → repeat\n")

    while pending:
        client, name = CLIENTS[idx]

        # Wait if this key is still cooling down
        gap = rest_until[name] - time.time()
        if gap > 0:
            print(f"   💤 {name} cooling down {gap:.1f}s...", flush=True)
            time.sleep(gap)

        batch      = pending[:MINI_BATCH_SIZE]
        batch_num += 1
        print(f"\n── {name.upper()} | batch #{batch_num} | {len(batch)} frames ──")

        batch_results, rest_needed = run_batch(client, name, batch, batch_num)
        results.extend(batch_results)

        processed = len(batch_results)

        if rest_needed > 0:
            requeue          = batch[processed:]          # frames not yet done
            pending          = requeue + pending[MINI_BATCH_SIZE:]
            rest_until[name] = time.time() + rest_needed
            print(f"   😴 {name} resting {rest_needed:.1f}s | ↩️  {len(requeue)} re-queued")
        else:
            pending          = pending[MINI_BATCH_SIZE:]
            rest_until[name] = time.time() + COURTESY_REST   # tiny gap to avoid edge-case limits

        print(f"   📊 {len(results)}/{total} done | {len(pending)} remaining")

        idx = (idx + 1) % NUM_CLIENTS   # cycle: 0 → 1 → 2 → 0 → ...

    print(f"\n⚡ Done! ✅ {len(results)}/{total} frames extracted")
    if total > len(results):
        print(f"   ❌ Skipped: {total - len(results)} (non-limit errors)")

    return results


# ── Context builder ───────────────────────────────────────────────────────────

def build_visual_context(vision_results: list) -> str:
    vision_results.sort(key=lambda x: x.get("timestamp", 0))
    parts = []
    for r in vision_results:
        t   = r.get("timestamp", 0)
        ts  = f"{int(t // 60)}:{int(t % 60):02d}"
        out = f"\n[{ts}] {r.get('concept', '')}\n"
        if r.get("code"):     out += f"CODE:\n{r['code']}\n"
        if r.get("terminal"): out += f"TERMINAL:\n{r['terminal']}\n"
        if r.get("diagram"):  out += f"DIAGRAM: {r['diagram']}\n"
        if r.get("text"):     out += f"SLIDE TEXT: {r['text']}\n"
        parts.append(out)
    return "\n".join(parts)
