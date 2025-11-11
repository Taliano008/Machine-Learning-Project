"""
Embedding Generation
"""
from typing import List
from openai import OpenAI
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None


def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding for text
    
    Args:
        text: Input text
        
    Returns:
        Embedding vector
    """
    if not client:
        raise ValueError("OpenAI API key not configured")
    
    try:
        response = client.embeddings.create(
            model=settings.EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding
        
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts
    
    Args:
        texts: List of input texts
        
    Returns:
        List of embedding vectors
    """
    if not client:
        raise ValueError("OpenAI API key not configured")
    
    try:
        response = client.embeddings.create(
            model=settings.EMBEDDING_MODEL,
            input=texts
        )
        return [item.embedding for item in response.data]
        
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        raise