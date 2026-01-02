"""IR Builder - Converts intent to Intermediate Representation"""
from typing import Dict, Any, List

class IRBuilder:
    """Builds intermediate representation from extracted intent"""
    
    def build_ir(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Convert intent to IR structure"""
        ir = {
            "type": intent.get("intent_type", "function"),
            "name": self._sanitize_name(intent.get("name", "my_function")),
            "params": self._build_params(intent.get("parameters", [])),
            "return_type": intent.get("return_type", "any"),
            "body": self._build_body(intent),
            "docstring": intent.get("description", "")
        }
        return ir
    
    def _sanitize_name(self, name: str) -> str:
        """Convert name to valid identifier"""
        name = name.lower().replace(" ", "_").replace("-", "_")
        # Remove non-alphanumeric except underscore
        return "".join(c for c in name if c.isalnum() or c == "_")
    
    def _build_params(self, parameters: List[Dict]) -> List[Dict]:
        """Build parameter list"""
        params = []
        for p in parameters:
            params.append({
                "name": self._sanitize_name(p.get("name", "param")),
                "type": p.get("type", "any"),
                "default": p.get("default", None)
            })
        return params
    
    def _build_body(self, intent: Dict[str, Any]) -> List[Dict]:
        """Build IR body from intent"""
        body = []
        
        # Add edge case checks first
        for edge_case in intent.get("edge_cases", []):
            if "empty" in edge_case.lower():
                body.append({
                    "type": "if",
                    "condition": "input_is_empty",
                    "then": [{"type": "return", "value": "default_value"}]
                })
        
        # Add control flow
        for cf in intent.get("control_flow", []):
            if "loop" in cf.lower():
                body.append({
                    "type": "loop",
                    "iterator": "item",
                    "iterable": "collection",
                    "body": []
                })
            elif "conditional" in cf.lower():
                body.append({
                    "type": "if",
                    "condition": "condition",
                    "then": [],
                    "else": []
                })
        
        # Add logic steps
        for step in intent.get("logic_steps", []):
            body.append({
                "type": "operation",
                "description": step
            })
        
        # Add return
        body.append({
            "type": "return",
            "value": "result"
        })
        
        return body
    
    def ir_to_string(self, ir: Dict[str, Any], indent: int = 0) -> str:
        """Convert IR to readable string format"""
        lines = []
        prefix = "  " * indent
        
        # Function signature
        params_str = ", ".join(p["name"] for p in ir.get("params", []))
        lines.append(f"{prefix}{ir['type']}: {ir['name']}({params_str})")
        
        if ir.get("docstring"):
            lines.append(f"{prefix}  # {ir['docstring']}")
        
        # Body
        for item in ir.get("body", []):
            lines.append(self._ir_item_to_string(item, indent + 1))
        
        return "\n".join(lines)
    
    def _ir_item_to_string(self, item: Dict, indent: int) -> str:
        """Convert single IR item to string"""
        prefix = "  " * indent
        item_type = item.get("type", "")
        
        if item_type == "if":
            return f"{prefix}if {item.get('condition', '')} → ..."
        elif item_type == "loop":
            return f"{prefix}loop {item.get('iterator', 'i')} in {item.get('iterable', 'items')} → ..."
        elif item_type == "return":
            return f"{prefix}return {item.get('value', '')}"
        elif item_type == "operation":
            return f"{prefix}→ {item.get('description', '')}"
        else:
            return f"{prefix}{item}"
