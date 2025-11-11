"""
Session State Management
"""
import streamlit as st
from typing import Any
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


class SessionManager:
    """Manage Streamlit session state"""
    
    def __init__(self):
        self._initialize_state()
    
    def _initialize_state(self):
        """Initialize default session state"""
        defaults = {
            'initialized': False,
            'session_id': self._generate_session_id(),
            'session_start': datetime.now(),
            'questionnaire_processed': False,
            'dataset_processed': False,
            'questionnaire_text': '',
            'questionnaire_structure': {},
            'questionnaire_metadata': {},
            'chunks_indexed': 0,
            'dataset': None,
            'dataset_path': '',
            'dataset_metadata': {},
            'dataset_profile': {},
            'column_mappings': {},
            'mapping_status': 'pending',
            'insights': [],
            'charts': [],
            'recommendations': [],
            'analysis_history': []
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    @staticmethod
    def _generate_session_id() -> str:
        """Generate unique session ID"""
        return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get value from session state"""
        return st.session_state.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set value in session state"""
        st.session_state[key] = value
    
    def update(self, **kwargs):
        """Update multiple values"""
        for key, value in kwargs.items():
            st.session_state[key] = value
    
    def clear(self):
        """Clear session state"""
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        self._initialize_state()
        logger.info("Session cleared")