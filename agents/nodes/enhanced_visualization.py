"""
Enhanced Visualization Generation Node - LLM-Driven
"""
from typing import Dict, Any
import pandas as pd
from utils.logger import get_logger
from pathlib import Path
import sys
import json

# Add our enhanced chart manager
from tools.visualization.enhanced_chart_manager import EnhancedChartManager

logger = get_logger(__name__)

# Global chart manager instance
chart_manager = EnhancedChartManager()


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate visualizations using LLM intelligence
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with generated charts
    """
    logger.info("Generating LLM-driven visualizations")
    
    # Load dataset
    dataset_path = state.get("dataset_path")
    if not dataset_path:
        return state
    
    try:
        df = pd.read_csv(dataset_path)
    except:
        try:
            df = pd.read_excel(dataset_path)
        except Exception as e:
            logger.error(f"Could not load dataset: {e}")
            return state
    
    # Get user query and analysis context
    query = state.get("current_query", "")
    intent = state.get("current_analysis", {}).get("intent", "descriptive")
    columns = state.get("current_analysis", {}).get("columns", [])
    
    charts = []
    
    try:
        # Use LLM to determine what charts to generate
        chart_requests = await _determine_chart_requests(query, intent, columns, df)
        
        # Generate each requested chart
        for request in chart_requests:
            try:
                chart_result = await chart_manager.generate_chart(
                    query=request['query'],
                    df=df,
                    force_regenerate=False
                )
                
                if 'error' not in chart_result:
                    charts.append({
                        "type": chart_result.get('type'),
                        "title": chart_result.get('title'),
                        "image_path": chart_result.get('image_path'),
                        "base64": chart_result.get('base64'),
                        "column": request.get('primary_column'),
                        "columns": request.get('columns', []),
                        "generated_by": "llm"
                    })
                    logger.info(f"Generated chart: {chart_result.get('title')}")
                else:
                    logger.warning(f"Chart generation failed: {chart_result.get('error')}")
                    
            except Exception as e:
                logger.error(f"Error generating chart for request {request}: {e}")
                continue
        
        # Add charts to state
        if "charts" not in state:
            state["charts"] = []
        
        state["charts"].extend(charts)
        
        logger.info(f"Generated {len(charts)} LLM-driven charts")
        
    except Exception as e:
        logger.error(f"Error in LLM-driven visualization: {e}", exc_info=True)
        
        # Fallback to original logic if LLM approach fails
        await _fallback_chart_generation(state, df, intent, columns)
    
    return state


async def _determine_chart_requests(query: str, intent: str, columns: list, df: pd.DataFrame) -> list:
    """
    Use LLM to determine what charts should be generated
    """
    from llm.claude_client import call_claude
    
    # Get dataset info
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    prompt = f"""
    User query: "{query}"
    Analysis intent: {intent}
    Specified columns: {columns}
    
    Dataset info:
    - Shape: {df.shape[0]} rows × {df.shape[1]} columns  
    - Numeric columns: {numeric_cols[:10]}
    - Categorical columns: {categorical_cols[:10]}
    
    Determine what charts would best answer the user's question. Return JSON array:
    [
        {{
            "query": "specific chart request like 'show distribution of age'",
            "priority": 1-5,
            "primary_column": "main column name", 
            "columns": ["list", "of", "columns"],
            "reasoning": "why this chart helps answer the query"
        }}
    ]
    
    Guidelines:
    - Generate 1-3 most relevant charts
    - Prioritize charts that directly answer the query
    - Consider the analysis intent ({intent})
    - If user asks about specific columns, focus on those
    - For general queries, suggest the most insightful charts
    """
    
    try:
        response = await call_claude(
            prompt=prompt,
            system="You are a data visualization expert. Return only valid JSON array."
        )
        
        requests = json.loads(response)
        
        # Sort by priority and limit to top 3
        if isinstance(requests, list):
            requests = sorted(requests, key=lambda x: x.get('priority', 3), reverse=True)[:3]
            return requests
        else:
            return [requests] if isinstance(requests, dict) else []
            
    except Exception as e:
        logger.error(f"Error determining chart requests: {e}")
        
        # Fallback to simple requests based on intent
        return _fallback_chart_requests(query, intent, columns, df)


def _fallback_chart_requests(query: str, intent: str, columns: list, df: pd.DataFrame) -> list:
    """
    Fallback chart requests when LLM fails
    """
    requests = []
    
    if columns:
        for col in columns[:2]:  # Limit to first 2 columns
            if col in df.columns:
                if pd.api.types.is_numeric_dtype(df[col]):
                    requests.append({
                        "query": f"show distribution of {col}",
                        "priority": 4,
                        "primary_column": col,
                        "columns": [col]
                    })
                else:
                    requests.append({
                        "query": f"show categories of {col}",
                        "priority": 4, 
                        "primary_column": col,
                        "columns": [col]
                    })
    else:
        # Default to first numeric and first categorical
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if numeric_cols:
            requests.append({
                "query": f"show distribution of {numeric_cols[0]}",
                "priority": 3,
                "primary_column": numeric_cols[0],
                "columns": [numeric_cols[0]]
            })
        
        if categorical_cols:
            requests.append({
                "query": f"show categories of {categorical_cols[0]}",
                "priority": 3,
                "primary_column": categorical_cols[0], 
                "columns": [categorical_cols[0]]
            })
    
    return requests


async def _fallback_chart_generation(state: Dict[str, Any], df: pd.DataFrame, intent: str, columns: list):
    """
    Fallback to original chart generation logic
    """
    from tools.visualization.charts import (
        create_bar_chart, create_distribution_plot, 
        create_correlation_heatmap, create_grouped_bar_chart,
        save_figure
    )
    import re
    
    charts = []
    
    try:
        if intent == "descriptive":
            # Create distribution plots for numeric columns
            for col in columns[:3]:  # Limit to 3 charts
                if col in df.columns:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        fig = create_distribution_plot(df, col)
                        # Save figure and append metadata
                        safe_name = re.sub(r"[^0-9A-Za-z_.-]", "_", f"distribution_{col}")
                        saved = save_figure(fig, filename=safe_name, return_base64=True)
                        charts.append({
                            "type": "distribution",
                            "column": col,
                            "title": f"Distribution of {col}",
                            "image_path": saved.get("path"),
                            "base64": saved.get("base64"),
                            "generated_by": "fallback"
                        })
                    else:
                        fig = create_bar_chart(df, col)
                        safe_name = re.sub(r"[^0-9A-Za-z_.-]", "_", f"bar_{col}")
                        saved = save_figure(fig, filename=safe_name, return_base64=True)
                        charts.append({
                            "type": "bar",
                            "column": col,
                            "title": f"Distribution of {col}",
                            "image_path": saved.get("path"),
                            "base64": saved.get("base64"),
                            "generated_by": "fallback"
                        })
        
        elif intent == "correlation":
            # Create correlation heatmap
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if len(numeric_cols) >= 2:
                fig = create_correlation_heatmap(df, numeric_cols[:20])
                safe_name = "correlation_heatmap"
                saved = save_figure(fig, filename=safe_name, return_base64=True)
                charts.append({
                    "type": "heatmap",
                    "columns": numeric_cols[:20],
                    "title": "Correlation Heatmap",
                    "image_path": saved.get("path"),
                    "base64": saved.get("base64"),
                    "generated_by": "fallback"
                })
        
        # Add fallback charts to state
        if "charts" not in state:
            state["charts"] = []
        
        state["charts"].extend(charts)
        
        logger.info(f"Generated {len(charts)} fallback charts")
        
    except Exception as e:
        logger.error(f"Error in fallback chart generation: {e}", exc_info=True)