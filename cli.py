"""DevTalk CLI - Command Line Interface"""
import argparse
import sys
import os
from dotenv import load_dotenv
from devtalk_engine import DevTalkEngine

load_dotenv()

def main():
    parser = argparse.ArgumentParser(
        description="DevTalk IDE - Voice ↔ Code Conversion",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Text to Code
  python cli.py text2code "Create a function that filters even numbers from array"
  python cli.py text2code "Ek function banao jo factorial calculate kare" --lang javascript
  
  # Code to Explanation
  python cli.py code2text "def add(a, b): return a + b"
  python cli.py code2text --file mycode.py --explain-lang urdu
  
  # Code to Voice
  python cli.py code2voice "def hello(): print('Hi')" --output hello.mp3
  
  # Voice to Code (requires microphone)
  python cli.py voice2code --lang python
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Text to Code
    t2c = subparsers.add_parser("text2code", help="Convert text to code")
    t2c.add_argument("text", nargs="?", help="Natural language description")
    t2c.add_argument("--lang", "-l", default="python", choices=["python", "javascript", "java", "cpp"])
    t2c.add_argument("--output", "-o", help="Output file")
    
    # Code to Text
    c2t = subparsers.add_parser("code2text", help="Explain code in natural language")
    c2t.add_argument("code", nargs="?", help="Code to explain")
    c2t.add_argument("--file", "-f", help="Read code from file")
    c2t.add_argument("--lang", "-l", default="python", choices=["python", "javascript", "java", "cpp"])
    c2t.add_argument("--explain-lang", "-e", default="english", choices=["english", "urdu"])
    
    # Code to Voice
    c2v = subparsers.add_parser("code2voice", help="Explain code and convert to speech")
    c2v.add_argument("code", nargs="?", help="Code to explain")
    c2v.add_argument("--file", "-f", help="Read code from file")
    c2v.add_argument("--lang", "-l", default="python", choices=["python", "javascript", "java", "cpp"])
    c2v.add_argument("--explain-lang", "-e", default="english", choices=["english", "urdu"])
    c2v.add_argument("--output", "-o", default="output.mp3", help="Output audio file")
    
    # Voice to Code
    v2c = subparsers.add_parser("voice2code", help="Convert voice to code")
    v2c.add_argument("--lang", "-l", default="python", choices=["python", "javascript", "java", "cpp"])
    v2c.add_argument("--output", "-o", help="Output file")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize engine
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY", "")
    use_gemini = bool(os.getenv("GEMINI_API_KEY"))
    engine = DevTalkEngine(api_key=api_key, use_gemini=use_gemini)
    
    if args.command == "text2code":
        if not args.text:
            print("Enter your programming request (Ctrl+D to finish):")
            args.text = sys.stdin.read().strip()
        
        result = engine.text_to_code(args.text, args.lang)
        
        if result["success"]:
            print("\n" + "="*50)
            print("Generated Code:")
            print("="*50)
            print(result["code"])
            
            if args.output:
                with open(args.output, "w") as f:
                    f.write(result["code"])
                print(f"\n✅ Saved to {args.output}")
        else:
            print(f"❌ Error: {result.get('error')}")
    
    elif args.command == "code2text":
        code = args.code
        if args.file:
            with open(args.file, "r") as f:
                code = f.read()
        elif not code:
            print("Enter code to explain (Ctrl+D to finish):")
            code = sys.stdin.read().strip()
        
        explanation = engine.explain_code(code, args.lang, args.explain_lang)
        print("\n" + "="*50)
        print("Explanation:")
        print("="*50)
        print(explanation)
    
    elif args.command == "code2voice":
        code = args.code
        if args.file:
            with open(args.file, "r") as f:
                code = f.read()
        elif not code:
            print("Enter code to explain (Ctrl+D to finish):")
            code = sys.stdin.read().strip()
        
        result = engine.code_to_voice(code, args.lang, args.explain_lang)
        
        if result["success"]:
            print(f"\n✅ Audio saved to: {result['audio_file']}")
            print(f"\nExplanation: {result['explanation']}")
        else:
            print(f"❌ Error: {result.get('error')}")
    
    elif args.command == "voice2code":
        result = engine.voice_to_code(args.lang)
        
        if result["success"]:
            print("\n" + "="*50)
            print("Generated Code:")
            print("="*50)
            print(result["code"])
            
            if args.output:
                with open(args.output, "w") as f:
                    f.write(result["code"])
                print(f"\n✅ Saved to {args.output}")
        else:
            print(f"❌ Error: {result.get('error')}")

if __name__ == "__main__":
    main()
