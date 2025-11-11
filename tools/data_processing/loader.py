"""
Data Loading
"""
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)


class DataLoader:
    """Load and profile datasets"""
    
    @staticmethod
    def load_dataset(file_path: Path) -> pd.DataFrame:
        """
        Load dataset from file
        
        Args:
            file_path: Path to data file
            
        Returns:
            pandas DataFrame
        """
        extension = file_path.suffix.lower()
        
        if extension == '.csv':
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                try:
                    return pd.read_csv(file_path, encoding=encoding)
                except UnicodeDecodeError:
                    continue
            raise ValueError("Unable to read CSV with common encodings")
        
        elif extension in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        
        else:
            raise ValueError(f"Unsupported file format: {extension}")
    
    @staticmethod
    def profile_dataset(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate dataset profile
        
        Args:
            df: pandas DataFrame
            
        Returns:
            Profile dictionary
        """
        profile = {
            "basic_info": {
                "num_rows": len(df),
                "num_columns": len(df.columns),
                "columns": df.columns.tolist(),
                "memory_usage_mb": df.memory_usage(deep=True).sum() / (1024 * 1024),
                "duplicate_rows": int(df.duplicated().sum())
            },
            "missing_data": {
                "total_missing": int(df.isna().sum().sum()),
                "missing_percentage": float(
                    (df.isna().sum().sum() / (df.shape[0] * df.shape[1])) * 100
                ),
                "columns_with_missing": {
                    col: int(df[col].isna().sum())
                    for col in df.columns
                    if df[col].isna().sum() > 0
                },
                "complete_rows": int(df.notna().all(axis=1).sum())
            },
            "data_types": {
                "numeric": len(df.select_dtypes(include=['number']).columns),
                "categorical": len(df.select_dtypes(include=['object', 'category']).columns),
                "datetime": len(df.select_dtypes(include=['datetime64']).columns)
            }
        }
        
        return profile