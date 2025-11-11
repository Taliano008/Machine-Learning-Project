"""
Recommendation Generation Node
"""
import json
from typing import Dict, Any
from llm.claude_client import call_claude
from config.prompts import RECOMMENDATION_PROMPT
from utils.logger import get_logger

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate recommendations based on insights
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with recommendations
    """
    logger.info("Generating recommendations")
    
    insights = state.get("insights", [])
    
    if not insights:
        return state
    
    # Summarize findings
    findings = [
        f"- {insight.get('title', 'Finding')}: {insight.get('details', '')[:100]}"
        for insight in insights[-5:]  # Last 5 insights
    ]
    findings_str = "\n".join(findings)
    
    # Get data quality issues
    dataset_metadata = state.get("dataset_metadata", {})
    data_quality = {
        "missing_percentage": dataset_metadata.get("missing_percentage", 0),
        "duplicate_rows": dataset_metadata.get("duplicate_rows", 0)
    }
    
    # Get statistical patterns
    results = state.get("current_analysis", {}).get("results", {})
    patterns = {
        "correlations": results.get("significant_correlations", [])[:3] if "significant_correlations" in results else [],
        "outliers": results.get("outliers", {})
    }
    
    # Build prompt
    prompt = RECOMMENDATION_PROMPT.format(
        findings=findings_str,
        data_quality=json.dumps(data_quality, indent=2),
        patterns=json.dumps(patterns, indent=2, default=str)[:1000]
    )
    
    try:
        # Call Claude
        response = await call_claude(
            prompt=prompt,
            system="You are an expert survey research consultant. Generate actionable recommendations. Return only valid JSON array."
        )
        
        # Parse recommendations
        recommendations = json.loads(response)
        
        if not isinstance(recommendations, list):
            recommendations = [recommendations]
        
        state["recommendations"] = recommendations
        
        logger.info(f"Generated {len(recommendations)} recommendations")
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse recommendations: {e}")
        logger.error(f"Response was: {response}")
        state["recommendations"] = []
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}", exc_info=True)
        state["recommendations"] = []
    
    return state