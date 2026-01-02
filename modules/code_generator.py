"""Code Generator - Converts IR or intent to actual code"""
from typing import Dict, Any, Optional

class CodeGenerator:
    """Generates code from IR or directly from intent using AI"""
    
    def __init__(self, api_key: str = "", use_gemini: bool = False):
        self.api_key = api_key
        self.use_gemini = use_gemini
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize AI client"""
        if self.use_gemini and self.api_key:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel('gemini-pro')
        elif self.api_key:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
    
    def generate(self, intent: Dict[str, Any], language: str = "python") -> str:
        """Generate code from intent"""
        if self.client:
            return self._generate_with_ai(intent, language)
        else:
            return self._generate_from_ir(intent, language)
    
    def _generate_with_ai(self, intent: Dict[str, Any], language: str) -> str:
        """Use AI to generate code"""
        prompt = f"""Generate {language} code based on this specification:

Intent Type: {intent.get('intent_type', 'function')}
Name: {intent.get('name', 'my_function')}
Description: {intent.get('description', '')}
Parameters: {intent.get('parameters', [])}
Return Type: {intent.get('return_type', 'any')}
Logic Steps: {intent.get('logic_steps', [])}
Control Flow: {intent.get('control_flow', [])}
Edge Cases: {intent.get('edge_cases', [])}
Data Structures: {intent.get('data_structures', [])}

Requirements:
1. Write clean, production-ready {language} code
2. Include proper error handling for edge cases
3. Add brief comments explaining logic
4. Follow {language} best practices and conventions

Return ONLY the code, no markdown formatting or explanation."""

        try:
            if self.use_gemini:
                response = self.client.generate_content(prompt)
                code = response.text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3
                )
                code = response.choices[0].message.content
            
            # Clean up code
            code = code.strip()
            if code.startswith("```"):
                lines = code.split("\n")
                code = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
            
            return code
        except Exception as e:
            print(f"AI generation error: {e}")
            return self._generate_from_ir(intent, language)

    def _generate_from_ir(self, intent: Dict[str, Any], language: str) -> str:
        """Generate code from IR (fallback without AI)"""
        generators = {
            "python": self._generate_python,
            "javascript": self._generate_javascript,
            "java": self._generate_java,
            "cpp": self._generate_cpp
        }
        
        generator = generators.get(language, self._generate_python)
        return generator(intent)
    
    def _generate_python(self, intent: Dict[str, Any]) -> str:
        """Generate Python code"""
        name = intent.get("name", "my_function").lower().replace(" ", "_")
        params = intent.get("parameters", [])
        param_str = ", ".join(p.get("name", "param") for p in params) if params else "data"
        description = intent.get("description", "Generated function")
        
        code = f'''def {name}({param_str}):
    """
    {description}
    """
    # Handle edge cases
    if not {param_str.split(",")[0].strip()}:
        return None
    
    result = None
    
    # Main logic
    # TODO: Implement based on: {intent.get("logic_steps", [])}
    
    return result
'''
        return code
    
    def _generate_javascript(self, intent: Dict[str, Any]) -> str:
        """Generate JavaScript code"""
        name = self._to_camel_case(intent.get("name", "myFunction"))
        params = intent.get("parameters", [])
        param_str = ", ".join(p.get("name", "param") for p in params) if params else "data"
        description = intent.get("description", "Generated function")
        
        code = f'''/**
 * {description}
 */
function {name}({param_str}) {{
    // Handle edge cases
    if (!{param_str.split(",")[0].strip()}) {{
        return null;
    }}
    
    let result = null;
    
    // Main logic
    // TODO: Implement based on: {intent.get("logic_steps", [])}
    
    return result;
}}
'''
        return code
    
    def _generate_java(self, intent: Dict[str, Any]) -> str:
        """Generate Java code"""
        name = self._to_camel_case(intent.get("name", "myFunction"))
        description = intent.get("description", "Generated function")
        
        code = f'''/**
 * {description}
 */
public static Object {name}(Object data) {{
    // Handle edge cases
    if (data == null) {{
        return null;
    }}
    
    Object result = null;
    
    // Main logic
    // TODO: Implement based on: {intent.get("logic_steps", [])}
    
    return result;
}}
'''
        return code
    
    def _generate_cpp(self, intent: Dict[str, Any]) -> str:
        """Generate C++ code"""
        name = intent.get("name", "my_function").lower().replace(" ", "_")
        description = intent.get("description", "Generated function")
        
        code = f'''/**
 * {description}
 */
auto {name}(auto data) {{
    // Handle edge cases
    if (data.empty()) {{
        return decltype(data){{}};
    }}
    
    auto result = data;
    
    // Main logic
    // TODO: Implement based on: {intent.get("logic_steps", [])}
    
    return result;
}}
'''
        return code
    
    def _to_camel_case(self, name: str) -> str:
        """Convert to camelCase"""
        words = name.replace("-", " ").replace("_", " ").split()
        if not words:
            return "myFunction"
        return words[0].lower() + "".join(w.capitalize() for w in words[1:])
