import base64
import requests

with open("meeting.mp3", "rb") as f:
    encoded = base64.b64encode(f.read()).decode("utf-8")

response = requests.post(
    "https://YOUR-CLOUDFLARE-URL.trycloudflare.com/transcribe_base64",
    json={
        "audio_base64": encoded
    }
)

print(response.json())