from transcript import get_transcript
from video_processor import process_video
from vision_extractor import extract_all_frames, build_visual_context

# ── Change this URL to test ───────────────────────────────────────────────────
URL = "https://www.youtube.com/watch?v=3GbrKQ7G2P0"
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("🎓 VidGuru — Vision Extractor Test")
    print("=" * 60)

    # Step 1: Get transcript
    print("\n📝 Step 1: Extracting transcript...")
    transcript = get_transcript(URL)
    if "error" in transcript:
        print(f"❌ Transcript error: {transcript['error']}")
        exit(1)
    print(f"✅ Transcript: {transcript['word_count']} words")

    # Step 2: Process video (scene detection)
    print("\n🎬 Step 2: Detecting scene changes...")
    video_data = process_video(URL, transcript["video_id"])
    if "error" in video_data:
        print(f"❌ Video error: {video_data['error']}")
        exit(1)
    print(f"✅ Video type : {video_data['video_type']}")
    print(f"✅ Threshold  : {video_data['threshold_used']}")
    print(f"✅ Frames found: {video_data['frame_count']}")

    # Step 3: Vision extraction
    print("\n👁️  Step 3: Running vision extraction...")
    vision_results = extract_all_frames(video_data["frames"], transcript["video_id"])

    # Step 4: Build and print visual context
    print("\n📄 Step 4: Visual Context Preview:")
    print("-" * 60)
    context = build_visual_context(vision_results)
    print(context[:3000])  # print first 3000 chars
    if len(context) > 3000:
        print(f"\n... ({len(context) - 3000} more chars)")

    print("\n" + "=" * 60)
    print(f"🏁 Done! {len(vision_results)} frames extracted successfully.")
    print("=" * 60)
