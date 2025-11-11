"""
Response Formatting Node
"""
import json
from typing import Dict, Any
from llm.claude_client import call_claude
from config.prompts import RESPONSE_FORMATTING_PROMPT
from utils.logger import get_logger

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format final response for user
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with formatted response
    """
    logger.info("Formatting response")
    
    query = state.get("current_query", "")
    results = state.get("current_analysis", {}).get("results", {})
    insights = state.get("insights", [])
    charts = state.get("charts", [])
    
    # Check if this is a clarification
    if state.get("next_action") == "clarify":
        # Response already set in query understanding
        return state
    
    # Summarize insights
    insights_summary = []
    for insight in insights[-5:]:
        insights_summary.append({
            "title": insight.get("title", ""),
            "details": insight.get("details", "")[:200]
        })
    
    # Summarize charts
    chart_summary = [
        f"{chart.get('type', 'chart')} for {chart.get('column') or chart.get('columns')}"
        for chart in charts[-5:]
    ]
    
    # Build prompt
    prompt = RESPONSE_FORMATTING_PROMPT.format(
        query=query,
        results=json.dumps(results, indent=2, default=str)[:2000],
        insights=json.dumps(insights_summary, indent=2),
        charts=", ".join(chart_summary) if chart_summary else "No charts generated"
    )
    
    try:
        # Call Claude
        response = await call_claude(
            prompt=prompt,
            system="You are a helpful survey data analyst. Format responses clearly and concisely."
        )
        
        state["formatted_response"] = response
        
        logger.info("Response formatted")
        
    except Exception as e:
        logger.error(f"Error formatting response: {e}", exc_info=True)
        
        # Fallback formatting
        response_parts = []
        
        if insights:
            response_parts.append("### Key Findings\n")
            for insight in insights[-3:]:
                response_parts.append(f"**{insight.get('title')}**\n{insight.get('details')}\n")
        
        if chart_summary:
            response_parts.append(f"\n### Visualizations\nGenerated {len(chart_summary)} charts for your analysis.\n")
        
        state["formatted_response"] = "\n".join(response_parts) if response_parts else "Analysis complete. Please review the results above."
    
    return state