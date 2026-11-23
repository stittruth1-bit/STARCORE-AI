import base64
import mimetypes
from pathlib import Path
from openai import OpenAI
from config import API_KEY, MODEL

def analyze_image(path: str) -> str:
    file_path = Path(path)
    if not file_path.is_file():
        return f"Image not found: {file_path}"
    mime = mimetypes.guess_type(file_path.name)[0] or "image/jpeg"
    if not mime.startswith("image/"):
        return "That file does not appear to be an image."
    encoded = base64.b64encode(file_path.read_bytes()).decode("utf-8")
    client = OpenAI(api_key=API_KEY)
    response = client.responses.create(
        model=MODEL,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": "Describe this image accurately."},
                {"type": "input_image", "image_url": f"data:{mime};base64,{encoded}"}
            ]
        }]
    )
    return response.output_text.strip()
