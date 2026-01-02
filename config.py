"""Configuration for DevTalk IDE"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys (set these in .env file)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Default settings
DEFAULT_OUTPUT_LANGUAGE = "python"
SUPPORTED_LANGUAGES = ["python", "javascript", "java", "cpp"]

# TTS Settings
TTS_LANGUAGE = "en"  # or "ur" for Urdu
TTS_VOICE = "en-US-AriaNeural"  # Edge TTS voice

# Speech Recognition
SPEECH_TIMEOUT = 10  # seconds
