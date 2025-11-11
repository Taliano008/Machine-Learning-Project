"""
Conditional routing logic for the graph
"""
from typing import Dict, Any


def route_after_understanding(state: Dict[str, Any]) -> str:
    """
    Route to next node based on query understanding
    
    Args:
        state: Current agent state
        
    Returns:
        Next node name
    """
    next_action = state.get('next_action', 'analyze')
    
    # Map actions to node names
    action_map = {
        'analyze': 'analyze',
        'retrieve_context': 'retrieve_context',
        'map_columns': 'map_columns',
        'clarify': 'format_response'
    }
    
    return action_map.get(next_action, 'analyze')


def route_after_analysis(state: Dict[str, Any]) -> str:
    """Route after analysis based on results"""
    
    # Always visualize if we have results
    if state.get('current_analysis', {}).get('results'):
        return 'visualize'
    
    # Skip to formatting if no results
    return 'format_response'