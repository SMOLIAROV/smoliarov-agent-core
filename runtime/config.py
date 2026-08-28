import os
from dotenv import load_dotenv


load_dotenv()

MODEL = "qwen2.5:7b"
OLLAMA_HOST = os.getenv("OLLAMA_HOST")