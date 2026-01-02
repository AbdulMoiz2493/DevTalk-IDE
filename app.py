"""DevTalk Web Application - Flask Backend"""
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
from dotenv import load_dotenv
from devtalk_engine import DevTalkEngine

load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app)

# Initialize engine
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY", "")
USE_GEMINI = bool(os.getenv("GEMINI_API_KEY"))
engine = DevTalkEngine(api_key=API_KEY, use_gemini=USE_GEMINI)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/text-to-code', methods=['POST'])
def text_to_code():
    """Convert natural language text to code"""
    data = request.json
    text = data.get('text', '')
    language = data.get('language', 'python')
    
    if not text:
        return jsonify({"error": "No text provided"}), 400
    
    result = engine.text_to_code(text, language)
    return jsonify(result)

@app.route('/api/code-to-explanation', methods=['POST'])
def code_to_explanation():
    """Convert code to text explanation"""
    data = request.json
    code = data.get('code', '')
    language = data.get('language', 'python')
    explain_lang = data.get('explain_lang', 'english')
    
    if not code:
        return jsonify({"error": "No code provided"}), 400
    
    explanation = engine.explain_code(code, language, explain_lang)
    return jsonify({"explanation": explanation})

@app.route('/api/code-to-voice', methods=['POST'])
def code_to_voice():
    """Convert code to voice explanation"""
    data = request.json
    code = data.get('code', '')
    language = data.get('language', 'python')
    explain_lang = data.get('explain_lang', 'english')
    
    if not code:
        return jsonify({"error": "No code provided"}), 400
    
    result = engine.code_to_voice(code, language, explain_lang)
    
    # Fix audio file path for response
    if result.get("audio_file"):
        result["audio_file"] = os.path.basename(result["audio_file"])
    
    return jsonify(result)

@app.route('/api/audio/<filename>')
def get_audio(filename):
    """Serve generated audio files"""
    audio_path = os.path.join('audio_output', filename)
    if os.path.exists(audio_path):
        return send_file(audio_path, mimetype='audio/mpeg')
    return jsonify({"error": "Audio file not found"}), 404

@app.route('/api/set-key', methods=['POST'])
def set_api_key():
    """Update API key"""
    data = request.json
    api_key = data.get('api_key', '')
    use_gemini = data.get('use_gemini', False)
    
    engine.set_api_key(api_key, use_gemini)
    return jsonify({"success": True})

if __name__ == '__main__':
    os.makedirs('audio_output', exist_ok=True)
    print("🚀 DevTalk IDE starting on http://localhost:5000")
    app.run(debug=True, port=5000)
