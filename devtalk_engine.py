"""DevTalk Engine - Main orchestrator for Voice↔Code conversion"""
from typing import Dict, Any, Optional
from modules import (
    SpeechModule,
    NLPModule,
    IRBuilder,
    CodeGenerator,
    CodeExplainer,
    TTSModule
)

class DevTalkEngine:
    """Main engine orchestrating all DevTalk components"""
    
    def __init__(self, api_key: str = "", use_gemini: bool = False, tts_engine: str = "edge"):
        self.speech = SpeechModule()
        self.nlp = NLPModule(api_key=api_key, use_gemini=use_gemini)
        self.ir_builder = IRBuilder()
        self.code_gen = CodeGenerator(api_key=api_key, use_gemini=use_gemini)
        self.explainer = CodeExplainer(api_key=api_key, use_gemini=use_gemini)
        self.tts = TTSModule(engine=tts_engine)
        
        self.api_key = api_key
        self.use_gemini = use_gemini
    
    # ==================== VOICE → CODE ====================
    
    def voice_to_code(self, output_language: str = "python") -> Dict[str, Any]:
        """Complete pipeline: Voice → Transcription → NLP → IR → Code"""
        result = {
            "success": False,
            "transcription": None,
            "intent": None,
            "ir": None,
            "code": None,
            "error": None
        }
        
        # Step 1: Capture and transcribe speech
        print("\n🎤 Starting voice capture...")
        transcription = self.speech.listen_and_transcribe()
        
        if not transcription:
            result["error"] = "Failed to capture or transcribe speech"
            return result
        
        result["transcription"] = transcription
        print(f"📝 Transcription: {transcription}")
        
        # Continue with text-to-code pipeline
        return self.text_to_code(transcription, output_language, result)
    
    def text_to_code(self, text: str, output_language: str = "python", 
                     result: Dict[str, Any] = None) -> Dict[str, Any]:
        """Pipeline: Text → NLP → IR → Code"""
        if result is None:
            result = {
                "success": False,
                "transcription": text,
                "intent": None,
                "ir": None,
                "code": None,
                "error": None
            }
        
        # Step 2: Extract intent using NLP
        print("\n🧠 Extracting intent...")
        intent = self.nlp.extract_intent(text)
        result["intent"] = intent
        print(f"📋 Intent: {intent.get('intent_type')} - {intent.get('name')}")
        
        # Step 3: Build IR
        print("\n🔧 Building intermediate representation...")
        ir = self.ir_builder.build_ir(intent)
        result["ir"] = ir
        print(f"📊 IR:\n{self.ir_builder.ir_to_string(ir)}")
        
        # Step 4: Generate code
        print(f"\n💻 Generating {output_language} code...")
        code = self.code_gen.generate(intent, output_language)
        result["code"] = code
        result["success"] = True
        
        print(f"\n✅ Generated Code:\n{code}")
        return result

    # ==================== CODE → VOICE ====================
    
    def code_to_voice(self, code: str, language: str = "python", 
                      explain_lang: str = "english") -> Dict[str, Any]:
        """Complete pipeline: Code → AST/Analysis → Explanation → TTS"""
        result = {
            "success": False,
            "code": code,
            "structure": None,
            "explanation": None,
            "audio_file": None,
            "error": None
        }
        
        # Step 1: Analyze code structure
        print("\n🔍 Analyzing code structure...")
        structure = self.explainer.get_code_structure(code, language)
        result["structure"] = structure
        
        if "error" not in structure:
            print(f"📊 Found: {len(structure.get('functions', []))} functions, "
                  f"{len(structure.get('classes', []))} classes")
        
        # Step 2: Generate explanation
        print(f"\n📝 Generating explanation in {explain_lang}...")
        explanation = self.explainer.explain(code, language, explain_lang)
        result["explanation"] = explanation
        print(f"💬 Explanation: {explanation}")
        
        # Step 3: Convert to speech
        print(f"\n🔊 Converting to speech...")
        audio_file = self.tts.speak(explanation, explain_lang)
        
        if audio_file:
            result["audio_file"] = audio_file
            result["success"] = True
            print(f"✅ Audio saved to: {audio_file}")
        else:
            result["error"] = "Failed to generate audio"
        
        return result
    
    def explain_code(self, code: str, language: str = "python", 
                     explain_lang: str = "english") -> str:
        """Just get text explanation without TTS"""
        return self.explainer.explain(code, language, explain_lang)
    
    # ==================== UTILITY METHODS ====================
    
    def set_api_key(self, api_key: str, use_gemini: bool = False):
        """Update API key for all modules"""
        self.api_key = api_key
        self.use_gemini = use_gemini
        self.nlp = NLPModule(api_key=api_key, use_gemini=use_gemini)
        self.code_gen = CodeGenerator(api_key=api_key, use_gemini=use_gemini)
        self.explainer = CodeExplainer(api_key=api_key, use_gemini=use_gemini)
    
    def set_tts_engine(self, engine: str):
        """Change TTS engine (gtts or edge)"""
        self.tts = TTSModule(engine=engine)


# Quick usage functions
def voice_to_code(api_key: str = "", language: str = "python") -> str:
    """Quick function: Voice → Code"""
    engine = DevTalkEngine(api_key=api_key)
    result = engine.voice_to_code(language)
    return result.get("code", "")


def text_to_code(text: str, api_key: str = "", language: str = "python") -> str:
    """Quick function: Text → Code"""
    engine = DevTalkEngine(api_key=api_key)
    result = engine.text_to_code(text, language)
    return result.get("code", "")


def code_to_voice(code: str, api_key: str = "", language: str = "python", 
                  explain_lang: str = "english") -> str:
    """Quick function: Code → Voice (returns audio file path)"""
    engine = DevTalkEngine(api_key=api_key)
    result = engine.code_to_voice(code, language, explain_lang)
    return result.get("audio_file", "")
