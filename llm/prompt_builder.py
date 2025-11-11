"""
Dynamic Prompt Builder
"""
from typing import Dict, Any, List, Optional


class PromptBuilder:
    """Build prompts dynamically with context"""
    
    def __init__(self):
        self.sections = []
    
    def add_section(self, title: str, content: str, required: bool = True):
        """Add a section to the prompt"""
        self.sections.append({
            "title": title,
            "content": content,
            "required": required
        })
        return self
    
    def add_context(self, context: Dict[str, Any]):
        """Add context information"""
        context_str = "\n".join([f"- {k}: {v}" for k, v in context.items()])
        self.add_section("Context", context_str, required=False)
        return self
    
    def add_examples(self, examples: List[Dict[str, str]]):
        """Add few-shot examples"""
        examples_str = "\n\n".join([
            f"Example {i+1}:\nInput: {ex['input']}\nOutput: {ex['output']}"
            for i, ex in enumerate(examples)
        ])
        self.add_section("Examples", examples_str, required=False)
        return self
    
    def add_constraints(self, constraints: List[str]):
        """Add constraints/requirements"""
        constraints_str = "\n".join([f"- {c}" for c in constraints])
        self.add_section("Requirements", constraints_str, required=True)
        return self
    
    def build(self) -> str:
        """Build the final prompt"""
        parts = []
        
        for section in self.sections:
            if section["required"] or section["content"]:
                parts.append(f"## {section['title']}\n{section['content']}")
        
        return "\n\n".join(parts)
    
    def clear(self):
        """Clear all sections"""
        self.sections = []
        return self