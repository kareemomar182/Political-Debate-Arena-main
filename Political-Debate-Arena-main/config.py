import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
GOVERNMENT_MODEL = os.getenv("GOVERNMENT_MODEL", "qwen2.5:3b")
OPPOSITION_MODEL = os.getenv("OPPOSITION_MODEL", "llama3.2:3b")
MAX_ROUNDS = 10
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "180"))
