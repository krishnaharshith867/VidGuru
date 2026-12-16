import cv2
import os
import yt_dlp
import numpy as np
import json
from datetime import datetime

FRAMES_DIR = "./frames"
DATA_DIR = "./training_data"

os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def get_stream_url(url: str) -> dict:
    """Get direct stream URL without downloading"""
    ydl_opts = {
        "format": "best[height<=480]",
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "stream_url": info["url"],
            "title": info.get("title", ""),
            "duration": info.get("duration", 0),
            "channel": info.get("channel", ""),
            "tags": info.get("tags", []),
        }


def analyze_video_scores(stream_url: str, sample_size: int = 150) -> dict:
    """
    Sample frames and analyze score distribution
    Used to pick best threshold per video
    """
    cap = cv2.VideoCapture(stream_url)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    scores = []
    prev_frame = None
    frame_count = 0

    while len(scores) < sample_size:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if frame_count % 30 != 0:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray_small = cv2.resize(gray, (320, 240))

        if prev_frame is not None:
            diff = cv2.absdiff(gray_small, prev_frame)
            score = np.mean(diff) / 255.0
            scores.append(score)

        prev_frame = gray_small

    cap.release()

    if not scores:
        return {"threshold": 0.008, "video_type": "unknown"}

    mean = np.mean(scores)
    std = np.std(scores)
    max_score = np.max(scores)

    # Phase 1: Rule based threshold selection
    # Phase 2: Replace this with ML model
    if max_score < 0.05:
        # Screen recording / coding tutorial
        threshold = max(0.005, mean * 3)
        video_type = "screen_recording"
    elif max_score < 0.15:
        # Slide based lecture
        threshold = max(0.015, mean * 4)
        video_type = "lecture_slides"
    elif max_score < 0.3:
        # Mixed content / whiteboard
        threshold = max(0.03, mean * 5)
        video_type = "mixed_content"
    else:
        # Real world / lab / robot demo
        threshold = max(0.08, mean * 6)
        video_type = "real_world"

    return {
        "threshold": round(threshold, 4),
        "video_type": video_type,
        "scores_mean": round(mean, 4),
        "scores_std": round(std, 4),
        "scores_max": round(max_score, 4),
        "sample_size": len(scores)
    }


def detect_scene_changes(stream_url: str, video_id: str, threshold: float) -> list:
    """Stream video and detect scene changes"""
    print(f"🎬 Streaming | Threshold: {threshold}")

    cap = cv2.VideoCapture(stream_url)
    if not cap.isOpened():
        return []

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0

    print(f"📹 Duration: {duration:.1f}s | FPS: {fps:.1f}")

    video_frames_dir = f"{FRAMES_DIR}/{video_id}"
    os.makedirs(video_frames_dir, exist_ok=True)

    saved_frames = []
    prev_frame = None
    frame_count = 0
    scene_count = 0
    last_saved_frame = -30  # Minimum gap between scenes

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if frame_count % 30 != 0:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray_small = cv2.resize(gray, (320, 240))

        if prev_frame is not None:
            diff = cv2.absdiff(gray_small, prev_frame)
            score = np.mean(diff) / 255.0

            # Scene change + minimum gap between saves
            gap = frame_count - last_saved_frame
            if score > threshold and gap > 30:
                timestamp = frame_count / fps
                frame_path = f"{video_frames_dir}/scene_{scene_count:04d}_{int(timestamp)}s.jpg"

                cv2.imwrite(frame_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])

                saved_frames.append({
                    "frame_path": frame_path,
                    "timestamp": timestamp,
                    "scene_index": scene_count,
                    "diff_score": round(score, 4)
                })

                last_saved_frame = frame_count
                scene_count += 1
                print(f"✅ Scene {scene_count} at {timestamp:.1f}s")

        prev_frame = gray_small

    cap.release()
    print(f"\n✅ Done! {scene_count} scenes captured")
    return saved_frames


def save_training_data(video_id: str, video_info: dict, analysis: dict, frame_count: int):
    """
    Save data for future ML model training
    After 100 videos we train threshold predictor
    """
    training_record = {
        "video_id": video_id,
        "timestamp": datetime.now().isoformat(),
        "title": video_info.get("title", ""),
        "channel": video_info.get("channel", ""),
        "duration": video_info.get("duration", 0),
        "tags": video_info.get("tags", []),
        "video_type": analysis.get("video_type", "unknown"),
        "threshold_used": analysis.get("threshold", 0),
        "scores_mean": analysis.get("scores_mean", 0),
        "scores_std": analysis.get("scores_std", 0),
        "scores_max": analysis.get("scores_max", 0),
        "frames_captured": frame_count,
        # User feedback added later
        "user_feedback": None
    }

    filepath = f"{DATA_DIR}/{video_id}_training.json"
    with open(filepath, "w") as f:
        json.dump(training_record, f, indent=2)

    print(f"💾 Training data saved: {filepath}")


def cleanup_frames(video_id: str):
    """Delete frames after vision extraction"""
    import shutil
    video_frames_dir = f"{FRAMES_DIR}/{video_id}"
    if os.path.exists(video_frames_dir):
        shutil.rmtree(video_frames_dir)
        print(f"🗑️ Cleaned up frames for {video_id}")


def process_video(url: str, video_id: str) -> dict:
    """Full pipeline — stream only, auto threshold, saves training data"""
    try:
        # Step 1: Get stream info
        print("🔗 Getting stream URL...")
        info = get_stream_url(url)
        print(f"✅ Title: {info['title']}")
        print(f"✅ Duration: {info['duration']}s")
        print(f"✅ Type detection: analyzing frames...")

        # Step 2: Analyze scores → auto pick threshold
        analysis = analyze_video_scores(info["stream_url"])
        print(f"✅ Video type: {analysis['video_type']}")
        print(f"✅ Auto threshold: {analysis['threshold']}")

        # Step 3: Scene detection with auto threshold
        frames = detect_scene_changes(
            info["stream_url"],
            video_id,
            analysis["threshold"]
        )

        # Step 4: Save training data for future ML model
        save_training_data(video_id, info, analysis, len(frames))

        return {
            "video_id": video_id,
            "title": info["title"],
            "duration": info["duration"],
            "video_type": analysis["video_type"],
            "threshold_used": analysis["threshold"],
            "frames": frames,
            "frame_count": len(frames)
        }

    except Exception as e:
        return {"error": str(e)}


# Test
if __name__ == "__main__":
    url = "https://www.youtube.com/watch?v=3GbrKQ7G2P0"
    video_id = "3GbrKQ7G2P0"

    result = process_video(url, video_id)

    if "error" not in result:
        print(f"\n🎉 Success!")
        print(f"✅ Video type: {result['video_type']}")
        print(f"✅ Threshold used: {result['threshold_used']}")
        print(f"✅ Scenes detected: {result['frame_count']}")
    else:
        print(f"❌ Error: {result['error']}")
