"""Speech Module - Handles STT (Speech-to-Text) for Urdu/English"""
from typing import Optional
import sys

# Try to import speech_recognition (may fail on Python 3.13+)
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    SR_AVAILABLE = False
    sr = None

class SpeechModule:
    def __init__(self):
        self.recognizer = None
        self.microphone = None
        
        if SR_AVAILABLE:
            self.recognizer = sr.Recognizer()
        else:
            print("⚠️  Speech recognition not available (Python 3.13+ compatibility issue)")
            print("   Use text input instead, or downgrade to Python 3.12")
        
    def initialize_microphone(self) -> bool:
        """Initialize microphone for recording"""
        if not SR_AVAILABLE:
            print("❌ Speech recognition not available")
            return False
            
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            return True
        except Exception as e:
            print(f"Microphone initialization failed: {e}")
            return False
    
    def listen_and_transcribe(self, timeout: int = 10) -> Optional[str]:
        """Listen to microphone and transcribe speech to text"""
        if not SR_AVAILABLE:
            print("❌ Speech recognition not available on Python 3.13+")
            print("   Please use text input instead")
            return None
            
        if not self.microphone:
            if not self.initialize_microphone():
                return None
        
        try:
            print("🎤 Listening... Speak now!")
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=30)
            
            print("🔄 Transcribing...")
            # Use Google's speech recognition (supports Urdu + English)
            text = self.recognizer.recognize_google(audio, language="ur-PK")
            return text
        except sr.WaitTimeoutError:
            print("⏰ Listening timed out")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Speech recognition error: {e}")
            return None
    
    def transcribe_audio_file(self, file_path: str) -> Optional[str]:
        """Transcribe audio from a file"""
        if not SR_AVAILABLE:
            print("❌ Speech recognition not available")
            return None
            
        try:
            with sr.AudioFile(file_path) as source:
                audio = self.recognizer.record(source)
            text = self.recognizer.recognize_google(audio, language="ur-PK")
            return text
        except Exception as e:
            print(f"❌ Error transcribing file: {e}")
            return None
    
    @staticmethod
    def is_available() -> bool:
        """Check if speech recognition is available"""
        return SR_AVAILABLE
