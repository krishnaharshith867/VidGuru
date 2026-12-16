from groq import Groq
from config import GROQ_API_KEY
import base64
import os

client = Groq(api_key=GROQ_API_KEY)

def check_single_frame_tokens(frame_path: str):
    with open(frame_path, "rb") as f:
        base64_image = base64.b64encode(f.read()).decode("utf-8")
    
    # Check file size
    size_kb = os.path.getsize(frame_path) / 1024
    print(f"📁 Image size: {size_kb:.1f} KB")

    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": "What is shown in this image? One sentence only."
                    }
                ]
            }
        ],
        max_tokens=100
    )

    usage = response.usage
    print(f"📊 Token usage:")
    print(f"   Prompt tokens:     {usage.prompt_tokens}")
    print(f"   Completion tokens: {usage.completion_tokens}")
    print(f"   Total tokens:      {usage.total_tokens}")
    print(f"\n💡 At 30,000 TPM limit:")
    print(f"   Max frames/minute: {int(30000 / usage.prompt_tokens)}")

if __name__ == "__main__":
    # Use first frame from test video
    frames_dir = "./frames/3GbrKQ7G2P0"
    first_frame = sorted(os.listdir(frames_dir))[0]
    check_single_frame_tokens(f"{frames_dir}/{first_frame}")