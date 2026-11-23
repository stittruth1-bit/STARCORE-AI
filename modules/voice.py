from pathlib import Path
from openai import OpenAI
from config import API_KEY

def transcribe_audio(path: str) -> str:
    audio_path = Path(path)
    if not audio_path.is_file():
        return f"Audio file not found: {audio_path}"
    client = OpenAI(api_key=API_KEY)
    with audio_path.open("rb") as audio:
        result = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio
        )
    return result.text

def speak_text(text: str) -> str:
    output = Path("data/starcore_speech.mp3")
    output.parent.mkdir(parents=True, exist_ok=True)
    client = OpenAI(api_key=API_KEY)
    with client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=text
    ) as response:
        response.stream_to_file(output)
    return f"Speech audio saved to {output}"
