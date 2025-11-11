"""
Query Understanding Node
"""
import json
from typing import Dict, Any
from llm.claude_client import call_claude
from config.prompts import QUERY_UNDERSTANDING_PROMPT
from utils.logger import get_logger

import re

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Understand user query intent and determine next actions
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with understanding results
    """
    logger.info("Processing query understanding")
    
    query = state.get("current_query", "")
    dataset_metadata = state.get("dataset_metadata", {})
    columns = dataset_metadata.get("columns", [])
    shape = (dataset_metadata.get("num_rows", 0), dataset_metadata.get("num_columns", 0))
    messages = state.get("messages", [])
    context = messages[-3:] if len(messages) > 3 else messages
    
    # Build prompt
    prompt = QUERY_UNDERSTANDING_PROMPT.format(
        query=query,
        columns=columns[:50],  # Limit for prompt
        shape=f"{shape[0]} rows × {shape[1]} columns",
        context=json.dumps([{"role": m.get("role"), "content": m.get("content")[:100]} for m in context], indent=2)
    )
    
    # Call Claude
    try:
        response = await call_claude(
            prompt=prompt,
            system="You are an expert at understanding survey data analysis requests. Return only valid JSON."
        )
        
        # Clean markdown code blocks before parsing
        cleaned_response = response.strip()
        if cleaned_response.startswith('```'):
            cleaned_response = re.sub(r'^```(?:json)?\s*\n?', '', cleaned_response)
            cleaned_response = re.sub(r'\n?```\s*$', '', cleaned_response)
        
        # Parse response
        understanding = json.loads(cleaned_response.strip())
        # Update state
        state["current_analysis"] = {
            "intent": understanding.get("intent", "descriptive"),
            "columns": understanding.get("columns", []),
            "filters": understanding.get("filters", {}),
            "groupby": understanding.get("groupby"),
            "timestamp": None
        }
        
        # Determine next action
        if understanding.get("clarification_needed"):
            state["next_action"] = "clarify"
            state["formatted_response"] = understanding.get("clarification_question", "I need more information to answer that question.")
        elif understanding.get("needs_context"):
            state["next_action"] = "retrieve_context"
        elif state.get("mapping_status") != "complete" and understanding.get("columns"):
            state["next_action"] = "map_columns"
        else:
            state["next_action"] = "analyze"
        
        logger.info(f"Query understood: {understanding.get('intent')}, next: {state['next_action']}")
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse understanding: {e}")
        logger.error(f"Response was: {response}")
        state["next_action"] = "analyze"  # Fallback to analysis
        state["current_analysis"] = {
            "intent": "descriptive",
            "columns": [],
            "filters": {}
        }
    except Exception as e:
        logger.error(f"Error in query understanding: {e}", exc_info=True)
        state["next_action"] = "analyze"
        state["current_analysis"] = {
            "intent": "descriptive",
            "columns": [],
            "filters": {}
        }
    
    return state