"""NLP Module - Intent extraction from natural language (Urdu/English)"""
import os
import json
from typing import Dict, Any, Optional

class NLPModule:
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
    
    def extract_intent(self, user_input: str) -> Dict[str, Any]:
        """Extract programming intent from natural language"""
        prompt = self._build_extraction_prompt(user_input)
        
        if self.client:
            return self._extract_with_ai(prompt)
        else:
            return self._extract_with_rules(user_input)
    
    def _build_extraction_prompt(self, user_input: str) -> str:
        return f"""Analyze this programming request (may be in Urdu, English, or mixed):
"{user_input}"

Extract and return a JSON object with:
{{
    "intent_type": "function|class|script|algorithm",
    "name": "suggested function/class name",
    "description": "what it should do",
    "parameters": [{{"name": "param1", "type": "inferred_type", "description": "purpose"}}],
    "return_type": "expected return type",
    "logic_steps": ["step 1", "step 2", ...],
    "control_flow": ["if/else conditions", "loops needed"],
    "edge_cases": ["edge case 1", "edge case 2"],
    "data_structures": ["array", "object", etc if needed]
}}

Return ONLY valid JSON, no markdown or explanation."""

    def _extract_with_ai(self, prompt: str) -> Dict[str, Any]:
        """Use AI to extract intent"""
        try:
            if self.use_gemini:
                response = self.client.generate_content(prompt)
                result_text = response.text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3
                )
                result_text = response.choices[0].message.content
            
            # Clean and parse JSON
            result_text = result_text.strip()
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
            
            return json.loads(result_text)
        except Exception as e:
            print(f"AI extraction error: {e}")
            return self._extract_with_rules(prompt)
    
    def _extract_with_rules(self, user_input: str) -> Dict[str, Any]:
        """Rule-based intent extraction (fallback)"""
        user_lower = user_input.lower()
        
        intent = {
            "intent_type": "function",
            "name": "my_function",
            "description": user_input,
            "parameters": [],
            "return_type": "any",
            "logic_steps": [],
            "control_flow": [],
            "edge_cases": [],
            "data_structures": []
        }
        
        # Detect function keywords
        if any(kw in user_lower for kw in ["function", "banao", "بناؤ", "method"]):
            intent["intent_type"] = "function"
        elif any(kw in user_lower for kw in ["class", "کلاس"]):
            intent["intent_type"] = "class"
        
        # Detect data structures
        if any(kw in user_lower for kw in ["array", "list", "لسٹ", "ارے"]):
            intent["data_structures"].append("array")
        if any(kw in user_lower for kw in ["object", "dict", "آبجیکٹ"]):
            intent["data_structures"].append("object")
        
        # Detect control flow
        if any(kw in user_lower for kw in ["if", "agar", "اگر", "condition"]):
            intent["control_flow"].append("conditional")
        if any(kw in user_lower for kw in ["loop", "for", "while", "لوپ"]):
            intent["control_flow"].append("loop")
        
        # Detect operations
        if any(kw in user_lower for kw in ["sum", "جمع", "add", "total"]):
            intent["logic_steps"].append("calculate sum")
        if any(kw in user_lower for kw in ["filter", "فلٹر", "چھانٹ"]):
            intent["logic_steps"].append("filter elements")
        if any(kw in user_lower for kw in ["even", "جفت"]):
            intent["logic_steps"].append("check even numbers")
        if any(kw in user_lower for kw in ["odd", "طاق"]):
            intent["logic_steps"].append("check odd numbers")
        
        # Detect edge cases
        if any(kw in user_lower for kw in ["empty", "خالی", "null", "none"]):
            intent["edge_cases"].append("handle empty input")
        
        return intent
