"""
Column Mapping Node
"""
import json
from typing import Dict, Any
from llm.claude_client import call_claude
from config.prompts import COLUMN_MAPPING_PROMPT
from utils.logger import get_logger
from rag.pinecone_manager import PineconeManager
import pandas as pd
import re

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Map dataset columns to questionnaire questions
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with column mappings
    """
    logger.info("Processing column mappings")
    
    columns_to_map = state.get("current_analysis", {}).get("columns", [])
    
    if not columns_to_map:
        state["mapping_status"] = "complete"
        state["next_action"] = "analyze"
        return state
    
    # Load dataset to get column info
    dataset_path = state.get("dataset_path")
    if not dataset_path:
        state["mapping_status"] = "complete"
        state["next_action"] = "analyze"
        return state
    
    try:
        df = pd.read_csv(dataset_path)
    except:
        try:
            df = pd.read_excel(dataset_path)
        except Exception as e:
            logger.error(f"Could not load dataset: {e}")
            state["mapping_status"] = "complete"
            state["next_action"] = "analyze"
            return state
    
    # Initialize RAG
    rag_manager = PineconeManager()
    if not rag_manager.initialized:
        rag_manager.initialize()
    
    mappings = state.get("column_mappings", {})
    
    for col in columns_to_map:
        if col in mappings:
            continue  # Already mapped
        
        if col not in df.columns:
            continue
        
        # Get column info
        series = df[col]
        data_type = str(series.dtype)
        sample_values = series.dropna().head(5).tolist()
        unique_count = series.nunique()
        
        # Get value distribution for categorical
        if unique_count < 20:
            value_dist = series.value_counts().head(10).to_dict()
        else:
            value_dist = {}
        
        # Search for relevant questions
        search_query = f"column {col} {data_type} {sample_values}"
        results = rag_manager.search_context(query=search_query, k=3)
        
        question_contexts = "\n\n".join([
            f"Context {i+1}: {doc.page_content}"
            for i, doc in enumerate(results)
        ])
        
        # Build prompt
        prompt = COLUMN_MAPPING_PROMPT.format(
            column_name=col,
            data_type=data_type,
            sample_values=str(sample_values),
            unique_count=unique_count,
            value_distribution=str(value_dist),
            question_contexts=question_contexts if question_contexts else "No question context found"
        )
        
        try:
            # Call Claude
            response = await call_claude(
                prompt=prompt,
                system="You are an expert at mapping dataset columns to survey questions. Return only valid JSON."
            )
            
            mapping = json.loads(response)
            
            if mapping.get("confidence", 0) > 30:
                mappings[col] = mapping
                logger.info(f"Mapped {col} with confidence {mapping.get('confidence')}")
            else:
                logger.info(f"No good mapping for {col}")
                
        except Exception as e:
            logger.error(f"Error mapping column {col}: {e}")
            continue
    
    state["column_mappings"] = mappings
    state["mapping_status"] = "complete"
    state["next_action"] = "analyze"
    
    return state