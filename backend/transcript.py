from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

def extract_video_id(url: str) -> str:
    """Extract video ID from any YouTube URL format"""
    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]
    parsed = urlparse(url)
    return parse_qs(parsed.query).get("v", [None])[0]

def get_transcript(url: str) -> dict:
    """Get full transcript from YouTube video"""
    try:
        video_id = extract_video_id(url)
        if not video_id:
            return {"error": "Invalid YouTube URL"}

        # New API method
        ytt = YouTubeTranscriptApi()
        fetched = ytt.fetch(video_id)

        full_text = ""
        timestamped = []

        for entry in fetched:
            full_text += entry.text + " "
            timestamped.append({
                "time": int(entry.start),
                "text": entry.text
            })

        return {
            "video_id": video_id,
            "full_text": full_text.strip(),
            "timestamped": timestamped,
            "word_count": len(full_text.split())
        }

    except Exception as e:
        return {"error": str(e)}


# Test it
if __name__ == "__main__":
    url = "https://www.youtube.com/watch?v=H-V1Jn6tycI"
    result = get_transcript(url)
    if "error" not in result:
        print(f"✅ Video ID: {result['video_id']}")
        print(f"✅ Word count: {result['word_count']}")
        print(f"✅ First 200 chars: {result['full_text'][:200]}")
    else:
        print(f"❌ Error: {result['error']}")
