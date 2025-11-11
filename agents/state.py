"""
LangGraph State Definitions
"""
from typing import TypedDict, List, Dict, Any, Annotated, Optional
import operator


class AnalysisState(TypedDict):
    """Complete state for analysis session"""
    
    # File Data
    questionnaire_text: str
    questionnaire_metadata: Dict[str, Any]
    dataset_path: Optional[str]
    dataset_metadata: Dict[str, Any]
    
    # Mappings
    column_mappings: Dict[str, Dict[str, Any]]
    mapping_status: str  # "pending", "complete", "needs_review"
    
    # Conversation
    messages: Annotated[List[Dict[str, str]], operator.add]
    current_query: str
    
    # Analysis State
    analysis_history: Annotated[List[Dict[str, Any]], operator.add]
    current_analysis: Dict[str, Any]
    
    # Insights & Visualizations
    insights: Annotated[List[Dict[str, Any]], operator.add]
    charts: Annotated[List[Dict[str, Any]], operator.add]
    recommendations: List[Dict[str, Any]]
    
    # RAG
    pinecone_index_name: str
    indexed_chunks: int
    
    # Routing
    next_action: str
    
    # Response
    formatted_response: str