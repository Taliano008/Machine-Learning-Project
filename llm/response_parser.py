"""
Parse structured responses from LLM
"""
import json
import re
from typing import Dict, Any, Optional, List


def extract_json(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON from text that may contain markdown code blocks
    
    Args:
        text: Text potentially containing JSON
        
    Returns:
        Parsed JSON or None
    """
    # Try direct parsing first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON in code blocks
    json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    if matches:
        try:
            return json.loads(matches[0])
        except json.JSONDecodeError:
            pass
    
    # Try to find any JSON-like structure
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    return None


def extract_list(text: str) -> List[str]:
    """
    Extract list items from text
    
    Args:
        text: Text containing list
        
    Returns:
        List of items
    """
    items = []
    
    # Numbered lists
    numbered_pattern = r'^\s*\d+\.\s+(.+)$'
    for line in text.split('\n'):
        match = re.match(numbered_pattern, line)
        if match:
            items.append(match.group(1).strip())
    
    if items:
        return items
    
    # Bullet lists
    bullet_pattern = r'^\s*[-*•]\s+(.+)$'
    for line in text.split('\n'):
        match = re.match(bullet_pattern, line)
        if match:
            items.append(match.group(1).strip())
    
    return items


def extract_code(text: str, language: Optional[str] = None) -> Optional[str]:
    """
    Extract code from markdown code blocks
    
    Args:
        text: Text containing code blocks
        language: Specific language to extract
        
    Returns:
        Extracted code or None
    """
    if language:
        pattern = f'```{language}\s*\n(.*?)```'
    else:
        pattern = r'```(?:\w+)?\s*\n(.*?)```'
    
    matches = re.findall(pattern, text, re.DOTALL)
    
    if matches:
        return matches[0].strip()
    
    return None


def parse_structured_response(text: str, expected_format: str = "json") -> Any:
    """
    Parse structured response based on expected format
    
    Args:
        text: Response text
        expected_format: Expected format (json, list, code, text)
        
    Returns:
        Parsed response
    """
    if expected_format == "json":
        return extract_json(text)
    elif expected_format == "list":
        return extract_list(text)
    elif expected_format == "code":
        return extract_code(text)
    else:
        return text.strip()