"""DevTalk Demo - Example usage of the DevTalk engine"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from devtalk_engine import DevTalkEngine

def demo_text_to_code():
    """Demo: Convert natural language to code"""
    print("\n" + "="*60)
    print("🎤 DEMO: Text → Code")
    print("="*60)
    
    engine = DevTalkEngine()
    
    # Example 1: Urdu input
    urdu_request = "Ek function banao jo array me se even numbers filter kare, phir unka sum return kare. Agar array khali ho to 0 return karo."
    print(f"\n📝 Input (Urdu): {urdu_request}")
    
    result = engine.text_to_code(urdu_request, "python")
    print(f"\n💻 Generated Python Code:\n{result['code']}")
    
    # Example 2: English input
    english_request = "Create a function that takes a string and returns it reversed. Handle empty string case."
    print(f"\n📝 Input (English): {english_request}")
    
    result = engine.text_to_code(english_request, "javascript")
    print(f"\n💻 Generated JavaScript Code:\n{result['code']}")


def demo_code_to_explanation():
    """Demo: Convert code to explanation"""
    print("\n" + "="*60)
    print("📝 DEMO: Code → Explanation")
    print("="*60)
    
    engine = DevTalkEngine()
    
    # Python code example
    python_code = '''
def factorial(n):
    if n <= 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result
'''
    print(f"\n💻 Input Code:\n{python_code}")
    
    explanation = engine.explain_code(python_code, "python", "english")
    print(f"\n💬 Explanation (English):\n{explanation}")
    
    # JavaScript code example
    js_code = '''
function reverseString(s) {
    return s.split("").reverse().join("");
}
'''
    print(f"\n💻 Input Code:\n{js_code}")
    
    explanation = engine.explain_code(js_code, "javascript", "english")
    print(f"\n💬 Explanation:\n{explanation}")


def demo_code_to_voice():
    """Demo: Convert code to voice (generates audio file)"""
    print("\n" + "="*60)
    print("🔊 DEMO: Code → Voice")
    print("="*60)
    
    engine = DevTalkEngine(tts_engine="gtts")  # Use gtts for demo (no API needed)
    
    code = '''
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True
'''
    print(f"\n💻 Input Code:\n{code}")
    
    result = engine.code_to_voice(code, "python", "english")
    
    if result["success"]:
        print(f"\n✅ Audio saved to: {result['audio_file']}")
        print(f"\n💬 Explanation: {result['explanation']}")
    else:
        print(f"\n❌ Error: {result.get('error')}")


def demo_with_api():
    """Demo with API key (better results)"""
    print("\n" + "="*60)
    print("🚀 DEMO: With AI API (Better Results)")
    print("="*60)
    
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("\n⚠️  No API key found. Set OPENAI_API_KEY or GEMINI_API_KEY environment variable.")
        print("   Without API, the system uses rule-based processing (limited accuracy).")
        return
    
    use_gemini = bool(os.getenv("GEMINI_API_KEY"))
    engine = DevTalkEngine(api_key=api_key, use_gemini=use_gemini)
    
    # Complex request
    request = """
    Create a Python class called BankAccount with:
    - Constructor that takes account_number and initial_balance
    - deposit method that adds money
    - withdraw method that subtracts money (check for sufficient balance)
    - get_balance method
    - Handle negative amounts as errors
    """
    
    print(f"\n📝 Complex Request:\n{request}")
    
    result = engine.text_to_code(request, "python")
    print(f"\n💻 Generated Code:\n{result['code']}")


if __name__ == "__main__":
    print("🎤 DevTalk IDE - Demo")
    print("=" * 60)
    
    # Run demos
    demo_text_to_code()
    demo_code_to_explanation()
    
    # Uncomment to test TTS (requires gTTS or edge-tts installed)
    # demo_code_to_voice()
    
    # Uncomment to test with API
    # demo_with_api()
    
    print("\n" + "="*60)
    print("✅ Demo complete!")
    print("="*60)
