"""
RAG Retrieval Node
"""
from typing import Dict, Any
from rag.pinecone_manager import PineconeManager
from utils.logger import get_logger

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Retrieve relevant questionnaire context from RAG
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with retrieved context
    """
    logger.info("Retrieving questionnaire context")
    
    query = state.get("current_query", "")
    columns = state.get("current_analysis", {}).get("columns", [])
    
    # Build search query
    search_query = query
    if columns:
        search_query += f" Related to: {', '.join(columns)}"
    
    try:
        # Initialize RAG
        rag_manager = PineconeManager()
        if not rag_manager.initialized:
            rag_manager.initialize()
        
        # Search for context
        results = rag_manager.search_context(
            query=search_query,
            k=5
        )
        
        # Store context in state
        context_texts = [doc.page_content for doc in results]
        
        if not hasattr(state, 'retrieved_contexts'):
            state['retrieved_contexts'] = []
        
        state['retrieved_contexts'].extend(context_texts)
        
        logger.info(f"Retrieved {len(results)} context chunks")
        
    except Exception as e:
        logger.error(f"Error in RAG retrieval: {e}", exc_info=True)
        state['retrieved_contexts'] = []
    
    # Continue to next step
    state["next_action"] = "analyze"
    
    return state