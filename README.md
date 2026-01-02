# 🎤 DevTalk IDE

A 2-way Voice ↔ Code conversion engine supporting Urdu and English.

## Features

### 🎤 Voice → Code
- Speak programming logic in natural language (Urdu/English)
- Speech transcription using Google Speech Recognition
- NLP-based intent extraction (variables, loops, conditions, functions)
- Intermediate Representation (IR) generation
- Code generation in Python, JavaScript, Java, C++

### 📝 Code → Voice
- Paste any code for analysis
- AST-based code parsing (Python)
- Human-readable explanation generation
- Text-to-Speech output (English/Urdu)

## Installation

```bash
cd devtalk
pip install -r requirements.txt
```

### Optional: Set up API keys for better results

```bash
cp .env.example .env
# Edit .env and add your OpenAI or Gemini API key
```

## Usage

### Web Interface

```bash
python app.py
# Open http://localhost:5000
```

### Command Line

```bash
# Text to Code
python cli.py text2code "Create a function that calculates factorial"
python cli.py text2code "Ek function banao jo even numbers filter kare" --lang python

# Code to Explanation
python cli.py code2text "def add(a, b): return a + b"
python cli.py code2text --file mycode.py --explain-lang urdu

# Code to Voice
python cli.py code2voice "def hello(): print('Hi')" --output hello.mp3

# Voice to Code (requires microphone)
python cli.py voice2code --lang python
```

### Python API

```python
from devtalk_engine import DevTalkEngine

engine = DevTalkEngine(api_key="your-api-key")

# Text to Code
result = engine.text_to_code("Create a sorting function", "python")
print(result["code"])

# Code to Explanation
explanation = engine.explain_code("def add(a,b): return a+b", "python", "english")
print(explanation)

# Code to Voice
result = engine.code_to_voice("def hello(): print('Hi')", "python", "english")
print(result["audio_file"])
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      DevTalk IDE                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  🎤 Voice → Code Pipeline                                   │
│  ┌──────────┐  ┌─────────┐  ┌──────────┐  ┌─────────────┐  │
│  │  Speech  │→ │   NLP   │→ │    IR    │→ │    Code     │  │
│  │  Module  │  │ Module  │  │  Builder │  │  Generator  │  │
│  └──────────┘  └─────────┘  └──────────┘  └─────────────┘  │
│                                                             │
│  📝 Code → Voice Pipeline                                   │
│  ┌──────────┐  ┌─────────────┐  ┌─────────┐                │
│  │   Code   │→ │  Explainer  │→ │   TTS   │                │
│  │  Parser  │  │   (AST)     │  │ Module  │                │
│  └──────────┘  └─────────────┘  └─────────┘                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Modules

| Module | Purpose |
|--------|---------|
| `speech_module.py` | Microphone capture, STT (Urdu/English) |
| `nlp_module.py` | Intent extraction, variable/loop/function detection |
| `ir_builder.py` | Intermediate representation generation |
| `code_generator.py` | Multi-language code generation |
| `code_explainer.py` | AST analysis, explanation generation |
| `tts_module.py` | Text-to-Speech (gTTS, Edge TTS) |

## Example

### Input (Urdu)
```
"Ek function banao jo array me se even numbers filter kare, 
phir unka sum return kare. Agar array khali ho to 0 return karo."
```

### Output (Python)
```python
def even_sum(arr):
    if not arr:
        return 0
    return sum([x for x in arr if x % 2 == 0])
```

### Code Explanation
```
"This function takes an array as input. It first checks if the array 
is empty and returns 0 if so. Otherwise, it filters even numbers 
using list comprehension and returns their sum."
```

## Requirements

- Python 3.8+
- Microphone (for voice input)
- Internet connection (for STT/TTS)
- Optional: OpenAI or Gemini API key for better NLP

## License

MIT
