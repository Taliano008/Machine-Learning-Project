"""
Insight Data Model
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class Insight(BaseModel):
    """Insight data model"""
    
    title: str = Field(..., description="One-sentence key finding")
    details: str = Field(..., description="Detailed explanation")
    statistics: Dict[str, Any] = Field(default_factory=dict, description="Key statistics")
    implication: Optional[str] = Field(None, description="Practical implication")
    confidence: str = Field("medium", description="Confidence level (high/medium/low)")
    chart_type: Optional[str] = Field(None, description="Associated chart type")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "73% of respondents rated satisfaction 4 or 5",
                "details": "Out of 500 respondents, 365 gave high satisfaction scores...",
                "statistics": {"percentage": 73, "count": 365, "total": 500},
                "implication": "Overall satisfaction is strong but room for improvement",
                "confidence": "high",
                "chart_type": "bar"
            }
        }