from fastapi import FastAPI
from pydantic import BaseModel
from faster_whisper import WhisperModel
import base64
import tempfile
import os

app = FastAPI()

model = WhisperModel("base", device="cpu", compute_type="int8")

class TestInput(BaseModel):
    text: str

class AudioInput(BaseModel):
    audio_base64: str

@app.get("/")
def root():
    return {"status": "ok"}

@app.post("/test")
def test_connection(data: TestInput):
    return {
        "status": "ok",
        "received_text": data.text
    }

@app.post("/transcribe_base64")
async def transcribe_base64(data: AudioInput):
    try:
        audio_bytes = base64.b64decode(data.audio_base64, validate=True)
    except Exception:
        return {"error": "Invalid base64 input"}

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
        temp_audio.write(audio_bytes)
        temp_path = temp_audio.name

    try:
        segments, info = model.transcribe(temp_path, language="ru")
        transcript = " ".join(segment.text.strip() for segment in segments)
    except Exception as e:
        os.remove(temp_path)
        return {"error": f"Transcription failed: {str(e)}"}

    os.remove(temp_path)
    return {"transcript": transcript}

@app.post("/transcribe_demo")
def transcribe_demo():
    return {
        "transcript": "John will finish API integration by Friday. Sarah will prepare UI redesign next week. Deployment planning is still unclear."
    }


@app.post("/transcribe_file")
async def transcribe_file(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1] or ".mp3"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
        temp_audio.write(await file.read())
        temp_path = temp_audio.name

    try:
        segments, info = model.transcribe(temp_path, language="ru")
        transcript = " ".join(segment.text.strip() for segment in segments)
    except Exception as e:
        os.remove(temp_path)
        return {"error": f"Transcription failed: {str(e)}"}

    os.remove(temp_path)

    return {"transcript": transcript}