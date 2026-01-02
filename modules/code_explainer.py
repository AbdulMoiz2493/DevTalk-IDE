"""Code Explainer - Parses code and generates human-readable explanations"""
import ast
from typing import Dict, Any, List, Optional

class CodeExplainer:
    """Analyzes code and generates explanations"""
    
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
    
    def explain(self, code: str, language: str = "python", output_lang: str = "english") -> str:
        """Generate explanation for code"""
        if self.client:
            return self._explain_with_ai(code, language, output_lang)
        
        if language == "python":
            return self._explain_python_ast(code)
        else:
            return self._explain_generic(code)
    
    def _explain_with_ai(self, code: str, language: str, output_lang: str) -> str:
        """Use AI to explain code"""
        lang_instruction = "in Urdu" if output_lang.lower() in ["urdu", "ur"] else "in English"
        
        prompt = f"""Explain this {language} code {lang_instruction} in a clear, conversational way:

```{language}
{code}
```

Requirements:
1. Explain what the code does step by step
2. Mention the purpose of each function/method
3. Explain any loops, conditions, or complex logic
4. Keep it simple and easy to understand
5. Use natural language as if explaining to a beginner

Return ONLY the explanation, no code."""

        try:
            if self.use_gemini:
                response = self.client.generate_content(prompt)
                return response.text.strip()
            else:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.5
                )
                return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"AI explanation error: {e}")
            if language == "python":
                return self._explain_python_ast(code)
            return self._explain_generic(code)

    def _explain_python_ast(self, code: str) -> str:
        """Explain Python code using AST analysis"""
        try:
            tree = ast.parse(code)
            explanations = []
            
            # Only process top-level nodes to avoid duplicates
            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    explanations.append(self._explain_function(node))
                elif isinstance(node, ast.ClassDef):
                    explanations.append(self._explain_class(node))
            
            if not explanations:
                explanations.append(self._explain_script(tree))
            
            return " ".join(explanations)
        except SyntaxError as e:
            return f"Could not parse code: {e}"
    
    def _explain_function(self, node: ast.FunctionDef) -> str:
        """Explain a function definition"""
        name = node.name
        args = [arg.arg for arg in node.args.args]
        
        explanation = f"This function '{name}' takes {len(args)} parameter(s)"
        if args:
            explanation += f" ({', '.join(args)})"
        explanation += ". "
        
        # Analyze function body
        has_loop = any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(node))
        has_condition = any(isinstance(n, ast.If) for n in ast.walk(node))
        has_return = any(isinstance(n, ast.Return) for n in ast.walk(node))
        
        if has_loop:
            explanation += "It uses a loop to iterate through data. "
        if has_condition:
            explanation += "It includes conditional logic to make decisions. "
        if has_return:
            explanation += "It returns a result. "
        
        # Check for common patterns
        for n in ast.walk(node):
            if isinstance(n, ast.ListComp):
                explanation += "It uses list comprehension for efficient data processing. "
                break
            elif isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name):
                    if n.func.id in ['sum', 'len', 'max', 'min', 'sorted', 'filter', 'map']:
                        explanation += f"It uses the built-in '{n.func.id}' function. "
        
        return explanation
    
    def _explain_class(self, node: ast.ClassDef) -> str:
        """Explain a class definition"""
        name = node.name
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
        public_methods = [m for m in methods if not m.startswith('_')]
        private_methods = [m for m in methods if m.startswith('_') and not m.startswith('__')]
        
        explanation = f"This is a class named '{name}'. "
        
        if public_methods:
            explanation += f"It has {len(public_methods)} public method(s): {', '.join(public_methods)}. "
        if private_methods:
            explanation += f"It also has {len(private_methods)} private helper method(s). "
        
        # Analyze what the class does based on method names
        if '__init__' in methods:
            explanation += "It has a constructor for initialization. "
        
        return explanation
    
    def _explain_script(self, tree: ast.Module) -> str:
        """Explain a script (no functions/classes)"""
        explanation = "This code "
        
        has_import = any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in tree.body)
        has_assignment = any(isinstance(n, ast.Assign) for n in tree.body)
        has_print = any(
            isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and 
            isinstance(n.value.func, ast.Name) and n.value.func.id == 'print'
            for n in tree.body
        )
        
        parts = []
        if has_import:
            parts.append("imports modules")
        if has_assignment:
            parts.append("defines variables")
        if has_print:
            parts.append("prints output")
        
        if parts:
            explanation += ", ".join(parts) + "."
        else:
            explanation += "performs some operations."
        
        return explanation
    
    def _explain_generic(self, code: str) -> str:
        """Generic code explanation (non-Python)"""
        explanation = "This code "
        
        if "function" in code or "def " in code or "=>" in code:
            explanation += "defines a function "
        if "class " in code:
            explanation += "defines a class "
        if "for" in code or "while" in code:
            explanation += "that uses loops "
        if "if" in code:
            explanation += "with conditional logic "
        if "return" in code:
            explanation += "and returns a value"
        
        return explanation.strip() + "."
    
    def get_code_structure(self, code: str, language: str = "python") -> Dict[str, Any]:
        """Get structured analysis of code"""
        if language != "python":
            return {"error": "Only Python AST analysis supported without AI"}
        
        try:
            tree = ast.parse(code)
            structure = {
                "functions": [],
                "classes": [],
                "imports": [],
                "variables": []
            }
            
            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    structure["functions"].append({
                        "name": node.name,
                        "args": [arg.arg for arg in node.args.args],
                        "line": node.lineno
                    })
                elif isinstance(node, ast.ClassDef):
                    structure["classes"].append({
                        "name": node.name,
                        "methods": [n.name for n in node.body if isinstance(n, ast.FunctionDef)],
                        "line": node.lineno
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        structure["imports"].extend(alias.name for alias in node.names)
                    else:
                        structure["imports"].append(node.module)
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            structure["variables"].append(target.id)
            
            return structure
        except SyntaxError as e:
            return {"error": str(e)}
