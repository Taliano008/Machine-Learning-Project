"""
Main LangGraph Workflow Definition
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from .state import AnalysisState
from .nodes import (
    enhanced_visualization,
    query_understanding,
    rag_retrieval,
    column_mapping,
    analysis,
    insight_generation,
    recommendation,
    response_formatting
)
from .routing import route_after_understanding, route_after_analysis


def create_agent_graph():
    """Create and compile the main analysis graph"""
    
    # Initialize graph
    workflow = StateGraph(AnalysisState)
    
    # Add nodes
    workflow.add_node("understand_query", query_understanding.process)
    workflow.add_node("retrieve_context", rag_retrieval.process)
    workflow.add_node("map_columns", column_mapping.process)
    workflow.add_node("analyze", analysis.process)
    workflow.add_node("visualize", enhanced_visualization.process)
    workflow.add_node("generate_insights", insight_generation.process)
    workflow.add_node("generate_recommendations", recommendation.process)
    workflow.add_node("format_response", response_formatting.process)
    
    # Set entry point
    workflow.set_entry_point("understand_query")
    
    # Add conditional edges from understanding
    workflow.add_conditional_edges(
        "understand_query",
        route_after_understanding
    )
    
    # Add regular edges
    workflow.add_edge("retrieve_context", "understand_query")
    workflow.add_edge("map_columns", "understand_query")
    
    # Analysis pipeline
    workflow.add_conditional_edges(
        "analyze",
        route_after_analysis,
        {
            "visualize": "visualize",
            "format_response": "format_response"
        }
    )
    
    workflow.add_edge("visualize", "generate_insights")
    workflow.add_edge("generate_insights", "generate_recommendations")
    workflow.add_edge("generate_recommendations", "format_response")
    workflow.add_edge("format_response", END)
    
    # Compile with memory
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    
    return app


# Global graph instance
agent_graph = create_agent_graph()