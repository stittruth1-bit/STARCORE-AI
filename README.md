# STARCORE AI

A modular Python command-line AI assistant with model-powered chat, local JSON
conversation memory, image analysis, audio transcription, speech generation,
and an educational orbital-mechanics calculator.

## Requirements

- Python 3.10 or newer
- An OpenAI API key with API billing/usage enabled
- Internet connection for model, vision, and audio requests

## Setup (Windows)

```powershell
cd STARCORE-AI
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` in a text editor and replace `your_api_key_here` with your API key.

## Setup (macOS / Linux)

```bash
cd STARCORE-AI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your API key.

## Run

```bash
python main.py
```

Type `/help` for commands.

## Commands

- `/status`
- `/remember your note`
- `/notes`
- `/clear`
- `/orbit`
- `/image path/to/image.jpg`
- `/transcribe path/to/audio.mp3`
- `/speak Hello from STARCORE`
- `/quit`

## Security and limitations

- Keep `.env` private. Never share or commit your API key.
- API usage may incur charges; check your provider's pricing and usage limits.
- Conversation memory is stored locally in `data/memory.json`. It is not encrypted.
  Delete that file or use `/clear` to remove stored conversation history.
- Image and audio content is sent to the configured API provider for processing.
- The orbit calculator is a simplified educational estimate, not flight software.
- Robotics, autonomous control, launch operations, and spacecraft hardware are
  not implemented. Add them only with appropriate engineering review, simulation,
  hardware interlocks, and safety procedures.
