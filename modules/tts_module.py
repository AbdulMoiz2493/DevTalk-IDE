"""TTS Module - Text-to-Speech for explanations"""
import asyncio
import os
from typing import Optional

class TTSModule:
    """Converts text to speech using various TTS engines"""
    
    def __init__(self, engine: str = "gtts"):
        self.engine = engine
        self.output_dir = "audio_output"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def speak(self, text: str, language: str = "en", output_file: str = None) -> Optional[str]:
        """Convert text to speech and save/play"""
        if self.engine == "gtts":
            return self._speak_gtts(text, language, output_file)
        elif self.engine == "edge":
            return asyncio.run(self._speak_edge(text, language, output_file))
        else:
            print(f"Unknown TTS engine: {self.engine}")
            return None
    
    def _speak_gtts(self, text: str, language: str, output_file: str = None) -> Optional[str]:
        """Use Google TTS"""
        try:
            from gtts import gTTS
            
            # Map language codes
            lang_map = {"english": "en", "urdu": "ur", "en": "en", "ur": "ur"}
            lang = lang_map.get(language.lower(), "en")
            
            tts = gTTS(text=text, lang=lang, slow=False)
            
            if not output_file:
                output_file = os.path.join(self.output_dir, "output.mp3")
            
            tts.save(output_file)
            print(f"✅ Audio saved to: {output_file}")
            return output_file
        except Exception as e:
            print(f"❌ gTTS error: {e}")
            return None
    
    async def _speak_edge(self, text: str, language: str, output_file: str = None) -> Optional[str]:
        """Use Microsoft Edge TTS (better quality)"""
        try:
            import edge_tts
            
            # Voice selection based on language
            voices = {
                "en": "en-US-AriaNeural",
                "english": "en-US-AriaNeural",
                "ur": "ur-PK-AsadNeural",
                "urdu": "ur-PK-AsadNeural"
            }
            voice = voices.get(language.lower(), "en-US-AriaNeural")
            
            if not output_file:
                output_file = os.path.join(self.output_dir, "output.mp3")
            
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_file)
            
            print(f"✅ Audio saved to: {output_file}")
            return output_file
        except Exception as e:
            print(f"❌ Edge TTS error: {e}")
            return None
    
    def list_voices(self) -> list:
        """List available voices for Edge TTS"""
        try:
            import edge_tts
            voices = asyncio.run(edge_tts.list_voices())
            return [{"name": v["Name"], "locale": v["Locale"]} for v in voices]
        except Exception as e:
            print(f"Error listing voices: {e}")
            return []
