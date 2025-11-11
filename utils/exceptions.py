"""
Custom Exception Classes
"""


class SurveyInsightError(Exception):
    """Base exception for Survey Insight Agent"""
    pass


class FileValidationError(SurveyInsightError):
    """File validation error"""
    pass


class DataProcessingError(SurveyInsightError):
    """Data processing error"""
    pass


class AnalysisError(SurveyInsightError):
    """Analysis error"""
    pass


class RAGError(SurveyInsightError):
    """RAG operation error"""
    pass


class LLMError(SurveyInsightError):
    """LLM API error"""
    pass