"""
Insight Generation Node
"""
import json
from typing import Dict, Any
from llm.claude_client import call_claude
from config.prompts import INSIGHT_GENERATION_PROMPT
from utils.logger import get_logger

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate insights from analysis results
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with generated insights
    """
    logger.info("Generating insights")
    
    analysis_type = state.get("current_analysis", {}).get("intent", "descriptive")
    results = state.get("current_analysis", {}).get("results", {})
    
    if not results:
        return state
    
    # Get question context if available
    columns = state.get("current_analysis", {}).get("columns", [])
    column_mappings = state.get("column_mappings", {})
    
    question_context = []
    for col in columns:
        if col in column_mappings:
            mapping = column_mappings[col]
            question_context.append(f"{col}: {mapping.get('matched_question_text', 'Unknown')}")
    
    question_context_str = "\n".join(question_context) if question_context else "No question context available"
    
    # Build prompt
    prompt = INSIGHT_GENERATION_PROMPT.format(
        analysis_type=analysis_type,
        analysis_results=json.dumps(results, indent=2, default=str)[:3000],  # Limit size
        question_context=question_context_str
    )
    
    try:
        # Call Claude
        response = await call_claude(
            prompt=prompt,
            system="You are an expert survey data analyst. Generate clear, actionable insights. Return only valid JSON array."
        )
        
        # Parse insights
        insights = json.loads(response)
        
        if not isinstance(insights, list):
            insights = [insights]
        
        # Add insights to state
        if "insights" not in state:
            state["insights"] = []
        
        state["insights"].extend(insights)
        
        logger.info(f"Generated {len(insights)} insights")
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse insights: {e}")
        logger.error(f"Response was: {response}")
    except Exception as e:
        logger.error(f"Error generating insights: {e}", exc_info=True)
    
    return state