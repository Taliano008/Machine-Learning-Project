"""
Text Chunking for RAG
"""
from typing import List
import re


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
    separators: List[str] = None
) -> List[str]:
    """
    Chunk text with overlap
    
    Args:
        text: Text to chunk
        chunk_size: Target chunk size
        overlap: Overlap between chunks
        separators: List of separators (priority order)
        
    Returns:
        List of text chunks
    """
    if separators is None:
        separators = ["\n\n", "\n", ". ", " "]
    
    chunks = []
    current_chunk = ""
    
    # Split by paragraphs first
    paragraphs = text.split("\n\n")
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # If adding this paragraph exceeds chunk size
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(current_chunk)
            
            # Start new chunk with overlap
            if overlap > 0 and len(current_chunk) > overlap:
                current_chunk = current_chunk[-overlap:] + "\n\n" + para
            else:
                current_chunk = para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
    
    # Add final chunk
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks


def chunk_by_questions(text: str) -> List[str]:
    """
    Chunk text by questions (for questionnaires)
    
    Args:
        text: Questionnaire text
        
    Returns:
        List of question chunks
    """
    chunks = []
    
    # Patterns for question detection
    patterns = [
        r'(?:Question|Q)\s+\d+[:.)]',
        r'^\d+\.',
        r'^[A-Z]\.'
    ]
    
    current_chunk = ""
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check if line starts a new question
        is_question_start = any(re.match(pattern, line) for pattern in patterns)
        
        if is_question_start and current_chunk:
            chunks.append(current_chunk)
            current_chunk = line
        else:
            if current_chunk:
                current_chunk += "\n" + line
            else:
                current_chunk = line
    
    # Add final chunk
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks