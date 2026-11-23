import os
from dotenv import load_dotenv

load_dotenv()

ASSISTANT_NAME = os.getenv("STARCORE_NAME", "STARCORE")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
API_KEY = os.getenv("OPENAI_API_KEY", "")
DATA_DIR = os.getenv("STARCORE_DATA_DIR", "data")
MAX_MEMORY_ITEMS = int(os.getenv("STARCORE_MAX_MEMORY_ITEMS", "30"))
SYSTEM_PROMPT = os.getenv(
    "STARCORE_SYSTEM_PROMPT",
    """You are STARCORE, a capable, careful AI assistant.
Be clear, useful, and honest. Never claim to have performed actions you
have not performed. Ask before consequential external actions. Treat
aerospace and robotics features in this project as simulations unless
explicitly connected to properly tested hardware with safety controls."""
)
