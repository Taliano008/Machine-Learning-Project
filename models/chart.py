"""
Chart Data Model
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class Chart(BaseModel):
    """Chart data model"""
    
    type: str = Field(..., description="Chart type")
    column: Optional[str] = Field(None, description="Primary column")
    columns: Optional[List[str]] = Field(None, description="Multiple columns")
    title: Optional[str] = Field(None, description="Chart title")
    data: Optional[Any] = Field(None, description="Chart data")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        arbitrary_types_allowed = True