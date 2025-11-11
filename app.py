"""
Survey Insight Agent - Main Streamlit Application
Complete UI with all tabs integrated - Professional Clean Design
"""
import streamlit as st
import pandas as pd
import asyncio
from pathlib import Path
import sys
import json
from datetime import datetime
import io

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.settings import settings
from agents.graph import agent_graph
from tools.data_processing.loader import DataLoader
from tools.data_processing.validator import FileValidator
from tools.data_processing.cleaner import DataCleaner
from tools.document_processing.pdf_parser import PDFParser
from rag.pinecone_manager import PineconeManager
from utils.session_manager import SessionManager
from utils.logger import setup_logger, get_logger
import matplotlib.pyplot as plt

# Setup
logger = setup_logger()
session = SessionManager()

# Page config
st.set_page_config(
    page_title="Survey Insight Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with white background and all components visible
st.markdown("""
<style>
    /* Main background - WHITE */
    .stApp {
        background-color: #ffffff;
    }
    
    /* Sidebar - WHITE background */
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background-color: #ffffff !important;
    }
    
    /* Sidebar text visibility */
    [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #262730 !important;
    }
    
    /* Sidebar markdown headers */
    [data-testid="stSidebar"] h2 {
        color: #1f77b4 !important;
        font-weight: 600;
    }
    
    [data-testid="stSidebar"] h4 {
        color: #1f77b4 !important;
        font-weight: 600;
        margin-top: 1rem;
    }
    
    /* Sidebar divider */
    [data-testid="stSidebar"] hr {
        border-color: #e0e0e0;
    }
    
    /* Header styling - Blue gradient */
    .main-header {
        background: linear-gradient(135deg, #1f77b4 0%, #0d5a8f 100%);
        padding: 2.5rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(31, 119, 180, 0.2);
    }
    
    .main-header h1 {
        color: #ffffff;
        font-size: 2.8rem;
        font-weight: 700;
        margin: 0;
        text-align: center;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .main-header p {
        color: #ffffff;
        text-align: center;
        font-size: 1.2rem;
        margin: 0.8rem 0 0 0;
        opacity: 0.95;
    }
    
    /* Navigation buttons */
    .stButton > button {
        background-color: #1f77b4 !important;
        color: white !important;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 2px 8px rgba(31, 119, 180, 0.25);
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        background-color: #0d5a8f !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(31, 119, 180, 0.35);
    }
    
    .stButton > button:active {
        background-color: #0a4870 !important;
    }
    
    /* Primary button */
    .stButton > button[kind="primary"] {
        background-color: #28a745 !important;
    }
    
    .stButton > button[kind="primary"]:hover {
        background-color: #218838 !important;
    }
    
    /* Secondary button */
    .stButton > button[kind="secondary"] {
        background-color: #6c757d !important;
    }
    
    .stButton > button[kind="secondary"]:hover {
        background-color: #5a6268 !important;
    }
    
    /* Metric cards - Blue theme */
    .metric-card {
        background: linear-gradient(135deg, #1f77b4 0%, #0d5a8f 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 12px rgba(31, 119, 180, 0.2);
        margin-bottom: 1rem;
    }
    
    .metric-value {
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
        color: #ffffff;
    }
    
    .metric-label {
        font-size: 1rem;
        opacity: 0.95;
        margin-top: 0.5rem;
        color: #ffffff;
    }
    
    /* Streamlit Metrics */
    [data-testid="stMetricValue"] {
        color: #1f77b4 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #262730 !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stMetricDelta"] {
        color: #262730 !important;
    }
    
    /* Info cards */
    .info-card {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 12px;
        border: 2px solid #f0f2f6;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        margin-bottom: 1.5rem;
    }
    
    .info-card h3 {
        color: #1f77b4;
        margin-top: 0;
        font-size: 1.4rem;
        font-weight: 600;
    }
    
    .info-card p, .info-card li {
        color: #262730;
        line-height: 1.6;
    }
    
    /* Feature boxes */
    .feature-box {
        background: linear-gradient(135deg, #f0f2f6 0%, #e1e4e8 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
    }
    
    .feature-box h3 {
        color: #1f77b4;
        margin-top: 0;
        font-size: 1.3rem;
    }
    
    .feature-box ul {
        color: #262730;
        line-height: 1.8;
    }
    
    .feature-box li {
        color: #262730 !important;
    }
    
    /* Upload section */
    .upload-section {
        background-color: #f0f2f6;
        padding: 2.5rem;
        border-radius: 12px;
        border: 3px dashed #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .upload-section h3 {
        color: #1f77b4;
        margin-top: 0;
        font-size: 1.5rem;
    }
    
    .upload-section p {
        color: #262730;
        font-size: 1rem;
    }
    
    /* Main content padding */
    .main-content {
        padding-bottom: 2rem;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background-color: #f0f2f6;
        padding: 0.75rem;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        border: 2px solid #f0f2f6;
        color: #262730 !important;
        font-weight: 500;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #1f77b4;
        color: white !important;
        border-color: #1f77b4;
    }
    
    /* Section headers */
    h1, h2, h3, h4, h5, h6 {
        color: #262730 !important;
    }
    
    h2 {
        font-weight: 600;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    h3 {
        font-weight: 600;
    }
    
    /* Text colors - ENSURE VISIBILITY */
    p, li, span, label, div {
        color: #262730 !important;
    }
    
    /* Streamlit default text */
    .stMarkdown, .stText {
        color: #262730 !important;
    }
    
    /* Success messages - Green with dark text */
    .stSuccess {
        background-color: #d4edda !important;
        border: 1px solid #c3e6cb !important;
        border-left: 4px solid #28a745 !important;
        color: #155724 !important;
        padding: 1rem !important;
        border-radius: 8px !important;
    }
    
    .stSuccess p, .stSuccess div, .stSuccess span {
        color: #155724 !important;
    }
    
    /* Warning messages - Yellow with dark text */
    .stWarning {
        background-color: #fff3cd !important;
        border: 1px solid #ffeaa7 !important;
        border-left: 4px solid #ffc107 !important;
        color: #856404 !important;
        padding: 1rem !important;
        border-radius: 8px !important;
    }
    
    .stWarning p, .stWarning div, .stWarning span {
        color: #856404 !important;
    }
    
    /* Error messages - Red with dark text */
    .stError {
        background-color: #f8d7da !important;
        border: 1px solid #f5c6cb !important;
        border-left: 4px solid #dc3545 !important;
        color: #721c24 !important;
        padding: 1rem !important;
        border-radius: 8px !important;
    }
    
    .stError p, .stError div, .stError span {
        color: #721c24 !important;
    }
    
    /* Info messages - Blue with dark text */
    .stInfo {
        background-color: #d1ecf1 !important;
        border: 1px solid #bee5eb !important;
        border-left: 4px solid #17a2b8 !important;
        color: #0c5460 !important;
        padding: 1rem !important;
        border-radius: 8px !important;
    }
    
    .stInfo p, .stInfo div, .stInfo span {
        color: #0c5460 !important;
    }
    
    /* Dataframe styling */
    .dataframe {
        border: 2px solid #f0f2f6 !important;
        border-radius: 8px;
        color: #262730 !important;
    }
    
    .dataframe th {
        background-color: #f0f2f6 !important;
        color: #262730 !important;
        font-weight: 600 !important;
    }
    
    .dataframe td {
        color: #262730 !important;
    }
    
    /* File uploader */
    .stFileUploader {
        background-color: #f0f2f6;
        border-radius: 8px;
        padding: 1rem;
        border: 2px dashed #1f77b4;
    }
    
    .stFileUploader label {
        color: #262730 !important;
        font-weight: 600 !important;
    }
    
    .stFileUploader [data-testid="stFileUploaderDropzone"] {
        background-color: #ffffff;
    }
    
    .stFileUploader [data-testid="stFileUploaderDropzoneInstructions"] {
        color: #262730 !important;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background-color: #1f77b4 !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #1f77b4 !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Chat messages */
    .stChatMessage {
        background-color: #f0f2f6;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.5rem;
    }
    
    .stChatMessage p {
        color: #262730 !important;
    }
    
    .stChatMessage[data-testid="user-message"] {
        background-color: #e3f2fd;
    }
    
    .stChatMessage[data-testid="assistant-message"] {
        background-color: #f0f2f6;
    }
    
    /* Download button */
    .stDownloadButton > button {
        background-color: #1f77b4 !important;
        color: white !important;
        border-radius: 8px;
        border: none;
        font-weight: 600;
    }
    
    .stDownloadButton > button:hover {
        background-color: #0d5a8f !important;
    }
    
    /* Input fields - White background with dark text */
    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox select,
    .stMultiSelect select {
        color: #262730 !important;
        background-color: #ffffff !important;
        border: 2px solid #e0e0e0 !important;
        border-radius: 8px;
    }
    
    .stTextInput input:focus,
    .stTextArea textarea:focus,
    .stSelectbox select:focus {
        border-color: #1f77b4 !important;
        box-shadow: 0 0 0 2px rgba(31, 119, 180, 0.2);
    }
    
    /* Labels for inputs */
    .stTextInput label,
    .stTextArea label,
    .stSelectbox label,
    .stMultiSelect label,
    .stNumberInput label,
    .stSlider label {
        color: #262730 !important;
        font-weight: 600 !important;
    }
    
    /* Chat input */
    .stChatInput textarea {
        color: #262730 !important;
        background-color: #ffffff !important;
        border: 2px solid #e0e0e0 !important;
    }
    
    .stChatInput textarea:focus {
        border-color: #1f77b4 !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f0f2f6 !important;
        color: #262730 !important;
        font-weight: 600 !important;
        border-radius: 8px;
    }
    
    .streamlit-expanderHeader:hover {
        background-color: #e0e0e0 !important;
    }
    
    .streamlit-expanderContent {
        background-color: #ffffff;
        border: 1px solid #f0f2f6;
        border-radius: 0 0 8px 8px;
    }
    
    /* Selectbox dropdown */
    [data-baseweb="select"] {
        background-color: #ffffff !important;
    }
    
    [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #262730 !important;
        border: 2px solid #e0e0e0 !important;
    }
    
    /* Multiselect */
    [data-baseweb="tag"] {
        background-color: #1f77b4 !important;
        color: white !important;
    }
    
    /* Slider */
    .stSlider [data-testid="stTickBar"] {
        color: #262730 !important;
    }
    
    .stSlider [data-baseweb="slider"] {
        background-color: #e0e0e0;
    }
    
    .stSlider [data-baseweb="slider"] [role="slider"] {
        background-color: #1f77b4 !important;
    }
    
    /* Number input */
    .stNumberInput input {
        color: #262730 !important;
        background-color: #ffffff !important;
        border: 2px solid #e0e0e0 !important;
    }
    
    /* Caption text */
    .caption, [data-testid="stCaption"] {
        color: #666666 !important;
    }
    
    /* Code blocks */
    .stCodeBlock {
        background-color: #f5f5f5 !important;
    }
    
    code {
        color: #262730 !important;
        background-color: #f5f5f5 !important;
    }
    
    /* Json display */
    .stJson {
        background-color: #f5f5f5;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Balloons and snow */
    .stBalloons, .stSnow {
        z-index: 9999;
    }
</style>
""", unsafe_allow_html=True)

def display_chart_item(chart_data, key_prefix=""):
    """
    Robust chart renderer supporting multiple formats
    """
    import base64 as _b64
    from pathlib import Path as _Path
    import io as _io
    from matplotlib.figure import Figure as _Figure
    
    try:
        # Direct Matplotlib figure
        if isinstance(chart_data, _Figure):
            st.pyplot(chart_data)
            try:
                plt.close(chart_data)
            except Exception:
                pass
            return

        # Dict formats
        if isinstance(chart_data, dict):
            # Check for matplotlib figure first
            fig = chart_data.get('figure')
            if isinstance(fig, _Figure):
                st.pyplot(fig)
                try:
                    plt.close(fig)
                except Exception:
                    pass
                return

            # Image path on disk
            image_path = chart_data.get('image_path') or chart_data.get('path') or chart_data.get('file')
            if image_path:
                image_path = str(image_path)
                if _Path(image_path).exists():
                    try:
                        st.image(image_path, use_column_width=True)
                        
                        # Download button
                        with open(image_path, 'rb') as f:
                            st.download_button(
                                "📥 Download Chart",
                                f,
                                file_name=_Path(image_path).name,
                                mime="image/png",
                                key=f"dl_{key_prefix}_{_Path(image_path).stem}"
                            )
                        return
                    except Exception as e:
                        st.warning(f"Could not load image from path: {e}")

            # Base64-encoded PNG
            b64 = chart_data.get('base64')
            if b64:
                try:
                    # Remove data URL prefix if present
                    if 'base64,' in b64:
                        b64 = b64.split('base64,')[1]
                    
                    data = _b64.b64decode(b64)
                    st.image(_io.BytesIO(data), use_column_width=True)
                    
                    # Download button
                    st.download_button(
                        "📥 Download Chart",
                        data,
                        file_name=f"chart_{key_prefix}.png",
                        mime="image/png",
                        key=f"dl_{key_prefix}_b64"
                    )
                    return
                except Exception as e:
                    st.error(f"Invalid base64 chart data: {e}")
                    return

            # If dict has type/column info but no displayable data
            chart_type = chart_data.get('type', 'chart')
            column = chart_data.get('column') or chart_data.get('columns')
            st.info(f"📊 {chart_type.title()} chart for {column} was generated but not available for display")
            return

        # String path to file
        if isinstance(chart_data, str):
            if _Path(chart_data).exists():
                st.image(chart_data, use_column_width=True)
                try:
                    with open(chart_data, 'rb') as f:
                        st.download_button(
                            "📥 Download Chart",
                            f,
                            file_name=_Path(chart_data).name,
                            mime="image/png",
                            key=f"dl_{key_prefix}_{_Path(chart_data).stem}"
                        )
                except Exception:
                    pass
                return
            else:
                st.warning(f"Chart file not found: {chart_data}")
                return

        # Fallback
        st.info("📊 Chart data received but format not recognized")
        st.json(str(chart_data)[:500])
        
    except Exception as e:
        st.error(f"Failed to render chart: {e}")
        import traceback
        st.code(traceback.format_exc())


def render_header():
    """Render the main header"""
    st.markdown("""
    <div class="main-header">
        <h1>🔬 Survey Insight Agent</h1>
        <p>AI-Powered Survey Data Analysis with RAG-Enhanced Insights</p>
    </div>
    """, unsafe_allow_html=True)


def render_navigation():
    """Render navigation menu"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if st.button("🏠 Dashboard", use_container_width=True, key="nav_dashboard"):
            st.session_state.current_tab = "dashboard"
            st.rerun()
    
    with col2:
        if st.button("💬 Chat Analysis", use_container_width=True, key="nav_chat"):
            st.session_state.current_tab = "chat"
            st.rerun()
    
    with col3:
        if st.button("🧹 Data Cleaning", use_container_width=True, key="nav_cleaning"):
            st.session_state.current_tab = "cleaning"
            st.rerun()
    
    with col4:
        if st.button("📈 Insights", use_container_width=True, key="nav_insights"):
            st.session_state.current_tab = "insights"
            st.rerun()
    
    with col5:
        if st.button("⚙️ Settings", use_container_width=True, key="nav_settings"):
            st.session_state.current_tab = "settings"
            st.rerun()


def render_sidebar():
    """Render sidebar with file upload and controls"""
    with st.sidebar:
        st.markdown("## 🎛️ Control Panel")
        
        # Session status
        if session.get('initialized', False):
            st.success("✅ Session Active")
            
            duration = (datetime.now() - session.get('session_start')).total_seconds() / 60
            st.metric("Duration", f"{duration:.0f} min")
            
            if st.button("🔄 New Session", type="secondary", use_container_width=True):
                session.clear()
                st.rerun()
        else:
            st.info("ℹ️ No active session")
            if st.button("🚀 Start Session", type="primary", use_container_width=True):
                session.set('initialized', True)
                session.set('session_start', datetime.now())
                st.rerun()
        
        st.markdown("---")
        
        # File uploads
        st.markdown("### 📁 Upload Files")
        
        # Questionnaire upload
        st.markdown("#### 📄 Questionnaire (PDF)")
        questionnaire_file = st.file_uploader(
            "Upload survey questionnaire",
            type=['pdf'],
            key="questionnaire_upload",
            help="PDF file containing survey questions"
        )
        
        if questionnaire_file and not session.get('questionnaire_processed', False):
            with st.spinner("Processing questionnaire..."):
                try:
                    # Validate
                    is_valid, error, metadata = FileValidator.validate_pdf(questionnaire_file)
                    
                    if is_valid:
                        # Save file
                        pdf_path = settings.UPLOAD_DIR / questionnaire_file.name
                        with open(pdf_path, 'wb') as f:
                            f.write(questionnaire_file.getbuffer())
                        
                        # Parse PDF
                        parser = PDFParser()
                        text_content = parser.extract_text(pdf_path)
                        structure = parser.parse_structure(text_content)
                        
                        # Index in RAG
                        rag_manager = PineconeManager()
                        rag_manager.initialize()
                        chunks_indexed = rag_manager.index_questionnaire(
                            text_content=text_content,
                            metadata={'source': questionnaire_file.name}
                        )
                        
                        # Store in session
                        session.update(
                            questionnaire_text=text_content,
                            questionnaire_structure=structure,
                            questionnaire_metadata=metadata,
                            questionnaire_processed=True,
                            chunks_indexed=chunks_indexed
                        )
                        
                        st.success(f"✅ Questionnaire processed ({metadata['num_pages']} pages, {chunks_indexed} chunks)")
                    else:
                        st.error(f"❌ {error}")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    logger.error(f"Questionnaire processing error: {e}", exc_info=True)
        
        if session.get('questionnaire_processed'):
            st.success(f"✅ Questionnaire loaded")
            st.caption(f"📄 Pages: {session.get('questionnaire_metadata', {}).get('num_pages', 0)}")
            st.caption(f"📦 Chunks: {session.get('chunks_indexed', 0)}")
        
        st.markdown("---")
        
        # Dataset upload
        st.markdown("#### 📊 Dataset (CSV/Excel)")
        dataset_file = st.file_uploader(
            "Upload survey responses",
            type=['csv', 'xlsx', 'xls'],
            key="dataset_upload",
            help="CSV or Excel file with survey responses"
        )
        
        if dataset_file and not session.get('dataset_processed', False):
            with st.spinner("Loading dataset..."):
                try:
                    # Validate
                    is_valid, error, metadata = FileValidator.validate_csv(dataset_file)
                    
                    if is_valid:
                        # Load dataset
                        loader = DataLoader()
                        
                        # Save temporarily
                        dataset_path = settings.UPLOAD_DIR / dataset_file.name
                        with open(dataset_path, 'wb') as f:
                            f.write(dataset_file.getbuffer())
                        
                        df = loader.load_dataset(dataset_path)
                        
                        # Profile dataset
                        profile = loader.profile_dataset(df)
                        
                        # Store in session
                        session.update(
                            dataset=df,
                            dataset_path=str(dataset_path),
                            dataset_metadata=metadata,
                            dataset_profile=profile,
                            dataset_processed=True
                        )
                        
                        st.success(f"✅ Dataset loaded ({metadata['num_rows']:,} rows × {metadata['num_columns']} cols)")
                    else:
                        st.error(f"❌ {error}")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    logger.error(f"Dataset loading error: {e}", exc_info=True)
        
        if session.get('dataset_processed'):
            st.success("✅ Dataset loaded")
            metadata = session.get('dataset_metadata', {})
            st.caption(f"📊 Rows: {metadata.get('num_rows', 0):,}")
            st.caption(f"📋 Columns: {metadata.get('num_columns', 0)}")
        
        st.markdown("---")
        
        # Quick stats
        if session.get('dataset_processed'):
            st.markdown("### 📈 Quick Stats")
            profile = session.get('dataset_profile', {})
            basic_info = profile.get('basic_info', {})
            missing = profile.get('missing_data', {})
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Rows", f"{basic_info.get('num_rows', 0):,}")
            with col2:
                st.metric("Columns", basic_info.get('num_columns', 0))
            
            st.metric("Missing %", f"{missing.get('missing_percentage', 0):.1f}%")
            st.metric("Duplicates", basic_info.get('duplicate_rows', 0))


def render_dashboard():
    """Render main dashboard"""
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    st.markdown("## 📊 Dashboard")
    
    if not session.get('dataset_processed'):
        st.info("👈 Upload questionnaire and dataset in the sidebar to begin")
        
        # Show features
        st.markdown("### 🎯 Key Features")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="feature-box">
                <h3>📤 Upload</h3>
                <ul>
                    <li>PDF Questionnaire</li>
                    <li>CSV/Excel Dataset</li>
                    <li>Automatic validation</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="feature-box">
                <h3>🔍 Analyze</h3>
                <ul>
                    <li>Statistical analysis</li>
                    <li>Visualizations</li>
                    <li>AI insights</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="feature-box">
                <h3>💬 Interact</h3>
                <ul>
                    <li>Ask questions</li>
                    <li>Get recommendations</li>
                    <li>Export reports</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Dataset overview
    st.markdown("### 📋 Dataset Overview")
    
    profile = session.get('dataset_profile', {})
    basic_info = profile.get('basic_info', {})
    missing = profile.get('missing_data', {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{basic_info.get('num_rows', 0):,}</div>
            <div class="metric-label">Total Rows</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{basic_info.get('num_columns', 0)}</div>
            <div class="metric-label">Variables</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        missing_pct = missing.get('missing_percentage', 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{100 - missing_pct:.1f}%</div>
            <div class="metric-label">Data Quality</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{basic_info.get('duplicate_rows', 0)}</div>
            <div class="metric-label">Duplicates</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Data preview
    st.markdown("### 👁️ Data Preview")
    df = session.get('dataset')
    if df is not None:
        st.dataframe(df.head(10), width='stretch')
    
    st.markdown("---")
    
    # Column information
    st.markdown("### 📊 Column Information")
    
    if df is not None:
        column_info = []
        for col in df.columns:
            dtype = str(df[col].dtype)
            missing_count = df[col].isna().sum()
            missing_pct = (missing_count / len(df)) * 100
            unique = df[col].nunique()
            
            column_info.append({
                'Column': col,
                'Type': dtype,
                'Missing': f"{missing_count} ({missing_pct:.1f}%)",
                'Unique': unique
            })
        
        st.dataframe(
            pd.DataFrame(column_info),
            width='stretch',
            hide_index=True
        )
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_chat_fixed():
    """Fixed version of render_chat with better chart handling"""
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    st.markdown("## 💬 Chat Analysis")
    
    # Chart rendering controls
    max_charts_default = st.session_state.get('max_charts_per_msg', 4)
    st.session_state['max_charts_per_msg'] = st.number_input(
        "Charts per message (display limit)",
        min_value=1,
        max_value=50,
        value=int(max_charts_default),
        step=1,
        key="max_charts_per_msg"
    )
    st.caption("UI shows up to this many charts per message. Use 'Show more' on messages to load additional charts.")
    
    if not session.get('dataset_processed'):
        st.warning("⚠️ Please upload a dataset first")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Initialize messages
    if 'messages' not in st.session_state:
        st.session_state.messages = [{
            'role': 'assistant',
            'content': """👋 Hello! I'm your Survey Insight Agent. I can help you analyze your survey data.

**Try asking:**
- "What's the overall satisfaction rate?"
- "Show me satisfaction by age group"
- "What correlates with satisfaction?"
- "Are there any surprising patterns?"
- "Compare responses by region"
"""
        }]
    
    # Display chat history
    for idx, message in enumerate(st.session_state.messages):
        with st.chat_message(message['role']):
            st.markdown(message['content'])
            
            # Display charts if present
            if 'charts' in message and message['charts']:
                st.markdown("---")
                st.markdown("### 📊 Visualizations")
                
                charts_list = message['charts']
                limit = int(st.session_state.get('max_charts_per_msg', 4))
                visible_state = st.session_state.setdefault('visible_charts_per_msg', {})
                n_to_show = visible_state.get(idx, min(limit, len(charts_list)))
                
                for chart_idx, chart_data in enumerate(charts_list[:n_to_show]):
                    # Create unique key for each chart
                    unique_key = f"msg_{idx}_chart_{chart_idx}"
                    
                    # Show chart title if available
                    if isinstance(chart_data, dict):
                        title = chart_data.get('title')
                        if title:
                            st.markdown(f"**{title}**")
                    
                    # Display the chart
                    display_chart_item(chart_data, key_prefix=unique_key)
                    
                    if chart_idx < n_to_show - 1:
                        st.markdown("---")
                
                if n_to_show < len(charts_list):
                    if st.button(f"Show more charts ({n_to_show}/{len(charts_list)})", key=f"show_more_{idx}"):
                        visible_state[idx] = min(n_to_show + limit, len(charts_list))
                        st.rerun()
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your survey data..."):
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': prompt
        })
        
        # Display user message
        with st.chat_message('user'):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message('assistant'):
            with st.spinner("🤔 Analyzing..."):
                try:
                    # Prepare state
                    df = session.get('dataset')
                    agent_state = {
                        'questionnaire_text': session.get('questionnaire_text', ''),
                        'questionnaire_metadata': session.get('questionnaire_metadata', {}),
                        'dataset_path': session.get('dataset_path'),
                        'dataset_metadata': session.get('dataset_metadata', {}),
                        'column_mappings': session.get('column_mappings', {}),
                        'mapping_status': session.get('mapping_status', 'pending'),
                        'messages': [{'role': m['role'], 'content': m['content']} 
                                   for m in st.session_state.messages],
                        'current_query': prompt,
                        'analysis_history': session.get('analysis_history', []),
                        'current_analysis': {},
                        'insights': session.get('insights', []),
                        'charts': session.get('charts', []),
                        'recommendations': session.get('recommendations', []),
                        'pinecone_index_name': settings.PINECONE_INDEX_NAME,
                        'indexed_chunks': session.get('chunks_indexed', 0),
                        'next_action': 'understand_query'
                    }
                    
                    # Run agent
                    result = asyncio.run(
                        agent_graph.ainvoke(
                            agent_state,
                            config={"configurable": {"thread_id": session.get('session_id', 'default')}}
                        )
                    )
                    
                    # Extract response
                    response_text = result.get('formatted_response', 'I analyzed your data, but encountered an issue formatting the response.')
                    
                    # Get charts - they should have image_path or base64
                    charts = result.get('charts', [])
                    
                    # IMPORTANT: Convert charts to serializable format
                    serializable_charts = []
                    for chart in charts:
                        if isinstance(chart, dict):
                            # Keep only serializable data
                            chart_copy = {
                                'type': chart.get('type'),
                                'column': chart.get('column'),
                                'columns': chart.get('columns'),
                                'title': chart.get('title'),
                                'image_path': chart.get('image_path') or chart.get('path') or chart.get('file'),
                                'base64': chart.get('base64')
                            }
                            # Remove None values
                            chart_copy = {k: v for k, v in chart_copy.items() if v is not None}
                            serializable_charts.append(chart_copy)
                    
                    # Display response
                    st.markdown(response_text)
                    
                    # Display charts (respect display limit)
                    if serializable_charts:
                        st.markdown("---")
                        st.markdown("### 📊 Visualizations")
                        
                        limit = int(st.session_state.get('max_charts_per_msg', 4))
                        for i, chart_data in enumerate(serializable_charts[:limit]):
                            # Show title if available
                            if chart_data.get('title'):
                                st.markdown(f"**{chart_data['title']}**")
                            
                            display_chart_item(chart_data, key_prefix=f"resp_{i}")
                            
                            if i < min(len(serializable_charts), limit) - 1:
                                st.markdown("---")
                        if len(serializable_charts) > limit:
                            st.info(f"Showing first {limit} of {len(serializable_charts)} charts. Use 'Show more' on the message to load the rest.")
                    
                    # Store assistant message with serializable charts
                    st.session_state.messages.append({
                        'role': 'assistant',
                        'content': response_text,
                        'charts': serializable_charts
                    })
                    
                    # Update session with results
                    session.update(
                        insights=result.get('insights', []),
                        charts=serializable_charts,  # Store serializable version
                        recommendations=result.get('recommendations', []),
                        analysis_history=result.get('analysis_history', [])
                    )
                    
                except Exception as e:
                    error_msg = f"❌ Sorry, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    logger.error(f"Chat error: {e}", exc_info=True)
                    
                    # Show traceback for debugging
                    import traceback
                    with st.expander("🔍 Error Details"):
                        st.code(traceback.format_exc())
                    
                    st.session_state.messages.append({
                        'role': 'assistant',
                        'content': error_msg
                    })
    
    st.markdown('</div>', unsafe_allow_html=True)



def render_cleaning():
    """Render data cleaning interface"""
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    st.markdown("## 🧹 Data Cleaning")
    
    if not session.get('dataset_processed'):
        st.warning("⚠️ Please upload a dataset first")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    df = session.get('dataset')
    if df is None:
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    st.markdown("### Current Data Quality")
    
    profile = session.get('dataset_profile', {})
    missing = profile.get('missing_data', {})
    basic = profile.get('basic_info', {})
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Missing Data", f"{missing.get('missing_percentage', 0):.1f}%")
    with col2:
        st.metric("Duplicate Rows", basic.get('duplicate_rows', 0))
    with col3:
        st.metric("Complete Rows", missing.get('complete_rows', 0))
    
    st.markdown("---")
    
    # Cleaning operations
    st.markdown("### 🛠️ Cleaning Operations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Remove Duplicates")
        duplicates = basic.get('duplicate_rows', 0)
        if duplicates > 0:
            st.warning(f"⚠️ Found {duplicates} duplicate rows")
            if st.button("Remove Duplicates", key="remove_dupes", use_container_width=True):
                cleaner = DataCleaner()
                df_cleaned = cleaner.remove_duplicates(df)
                session.set('dataset', df_cleaned)
                st.success(f"✅ Removed {duplicates} duplicate rows")
                st.rerun()
        else:
            st.success("✅ No duplicates found")
    
    with col2:
        st.markdown("#### Handle Missing Values")
        missing_cols = missing.get('columns_with_missing', {})
        if missing_cols:
            st.warning(f"⚠️ Found missing values in {len(missing_cols)} columns")
            
            strategy = st.selectbox(
                "Strategy for numeric columns",
                ["mean", "median", "drop"],
                key="missing_strategy"
            )
            
            if st.button("Apply Cleaning", key="apply_missing", use_container_width=True):
                cleaner = DataCleaner()
                df_cleaned, report = cleaner.handle_missing_values(
                    df,
                    numeric_strategy=strategy
                )
                session.set('dataset', df_cleaned)
                st.success(f"✅ Cleaned missing values")
                st.json(report)
                st.rerun()
        else:
            st.success("✅ No missing values")
    
    st.markdown("---")
    
    # Column management
    st.markdown("### 📊 Column Management")
    
    columns_to_drop = st.multiselect(
        "Select columns to remove",
        options=df.columns.tolist(),
        key="columns_to_drop"
    )
    
    if columns_to_drop:
        if st.button("Drop Selected Columns", key="drop_cols", use_container_width=True):
            df_cleaned = df.drop(columns=columns_to_drop)
            session.set('dataset', df_cleaned)
            st.success(f"✅ Removed {len(columns_to_drop)} columns")
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_insights_fixed():
    """Fixed version of render_insights"""
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    st.markdown("## 📈 Insights Gallery")
    
    insights = session.get('insights', [])
    
    if not insights:
        st.info("💬 No insights generated yet. Go to Chat Analysis to generate insights from your data.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Filter options
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### {len(insights)} Insights Generated")
    with col2:
        sort_by = st.selectbox("Sort by", ["Recent", "Confidence"], key="sort_insights")
    
    st.markdown("---")
    
    # Pagination
    total_insights = len(insights)
    per_page = st.session_state.get('insights_per_page', 5)
    per_page = st.number_input("Insights per page", min_value=1, max_value=50, value=int(per_page), step=1, key="insights_per_page")
    total_pages = max(1, (total_insights + per_page - 1) // per_page)
    current_page = st.session_state.get('insights_page', 1)
    current_page = int(st.number_input("Page", min_value=1, max_value=total_pages, value=min(current_page, total_pages), step=1, key="insights_page"))
    start = (current_page - 1) * per_page
    end = start + per_page
    insights_subset = insights[start:end]
    st.caption(f"Showing {start+1}-{min(end, total_insights)} of {total_insights}")
    
    # Display insights
    for idx, insight in enumerate(insights_subset, start=start):
        with st.expander(f"💡 {insight.get('title', f'Insight {idx+1}')}", expanded=(idx - start) < 3):
            # Details
            st.markdown(f"**Details:** {insight.get('details', '')}")
            
            # Statistics
            if 'statistics' in insight and insight['statistics']:
                st.markdown("**Key Statistics:**")
                stats = insight['statistics']
                cols = st.columns(min(len(stats), 4))
                for i, (key, value) in enumerate(stats.items()):
                    with cols[i % len(cols)]:
                        st.metric(key, value)
            
            # Chart
            if 'chart' in insight and insight['chart']:
                st.markdown("**Visualization:**")
                display_chart_item(insight['chart'], key_prefix=f"ins_{idx}")
            
            # Implication
            if 'implication' in insight and insight['implication']:
                st.markdown(f"**Implication:** {insight['implication']}")
            
            # Confidence
            confidence = insight.get('confidence', 'medium')
            color = {'high': '🟢', 'medium': '🟡', 'low': '🔴'}.get(confidence, '⚪')
            st.markdown(f"**Confidence:** {color} {confidence.title()}")
    
    st.markdown('</div>', unsafe_allow_html=True)


print("✅ Fixed functions created. Apply these changes to app.py:")
print("1. Replace display_chart_item function")
print("2. Replace render_chat function") 
print("3. Replace render_insights function")


def render_settings():
    """Render settings page"""
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    st.markdown("## ⚙️ Settings")
    
    st.markdown("### 🔧 Analysis Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        confidence_threshold = st.slider(
            "Confidence Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            help="Minimum confidence for auto-mapping"
        )
        
        top_k_retrieval = st.number_input(
            "RAG Retrieval Count",
            min_value=1,
            max_value=20,
            value=5,
            help="Number of context chunks to retrieve"
        )
    
    with col2:
        temperature = st.slider(
            "LLM Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.3,
            help="Higher = more creative, Lower = more focused"
        )
        
        max_tokens = st.number_input(
            "Max Response Tokens",
            min_value=1000,
            max_value=8000,
            value=4096,
            help="Maximum length of LLM responses"
        )
    
    st.markdown("---")
    
    st.markdown("### 💾 Session Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Export Session", key="export_session", use_container_width=True):
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'messages': st.session_state.get('messages', []),
                'insights': session.get('insights', []),
                'recommendations': session.get('recommendations', [])
            }
            
            st.download_button(
                label="Download Session Data",
                data=json.dumps(session_data, indent=2),
                file_name=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
    
    with col2:
        if st.button("🗑️ Clear Session", key="clear_session", use_container_width=True):
            session.clear()
            st.success("Session cleared!")
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)


def main():
    """Main application"""
    
    # Initialize session state for current tab
    if 'current_tab' not in st.session_state:
        st.session_state.current_tab = 'dashboard'
    
    # Header
    render_header()
    
    # Navigation
    render_navigation()
    
    # Sidebar
    render_sidebar()
    
    # Main content based on current tab
    if st.session_state.current_tab == 'dashboard':
        render_dashboard()
    elif st.session_state.current_tab == 'chat':
        render_chat_fixed()
    elif st.session_state.current_tab == 'cleaning':
        render_cleaning()
    elif st.session_state.current_tab == 'insights':
        render_insights_fixed()
    elif st.session_state.current_tab == 'settings':
        render_settings()


if __name__ == "__main__":
    main()
