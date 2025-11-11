"""
Anthropic Claude API Client
"""
import os
from typing import Optional, List, Dict, Any
from anthropic import AsyncAnthropic
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)

# Initialize client
client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def call_claude(
    prompt: str,
    system: str = "",
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    model: Optional[str] = None
) -> str:
    """
    Call Claude API with prompt
    
    Args:
        prompt: User prompt
        system: System prompt
        temperature: Temperature (0-1)
        max_tokens: Max tokens to generate
        model: Model to use
        
    Returns:
        Generated text
    """
    try:
        response = await client.messages.create(
            model=model or settings.CLAUDE_MODEL,
            max_tokens=max_tokens or settings.MAX_TOKENS,
            temperature=temperature or settings.TEMPERATURE,
            system=system if system else None,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return response.content[0].text
        
    except Exception as e:
        logger.error(f"Claude API error: {e}", exc_info=True)
        raise


async def call_claude_streaming(
    prompt: str,
    system: str = "",
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    model: Optional[str] = None
):
    """
    Call Claude API with streaming
    
    Args:
        prompt: User prompt
        system: System prompt
        temperature: Temperature (0-1)
        max_tokens: Max tokens to generate
        model: Model to use
        
    Yields:
        Text chunks
    """
    try:
        async with client.messages.stream(
            model=model or settings.CLAUDE_MODEL,
            max_tokens=max_tokens or settings.MAX_TOKENS,
            temperature=temperature or settings.TEMPERATURE,
            system=system if system else None,
            messages=[
                {"role": "user", "content": prompt}
            ]
        ) as stream:
            async for text in stream.text_stream:
                yield text
                
    except Exception as e:
        logger.error(f"Claude streaming error: {e}", exc_info=True)
        raise