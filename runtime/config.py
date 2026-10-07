import os

from dotenv import load_dotenv

load_dotenv()

MODEL = "qwen3:8b"
OLLAMA_HOST = os.getenv("OLLAMA_HOST")
