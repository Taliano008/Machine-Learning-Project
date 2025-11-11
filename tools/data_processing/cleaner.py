"""
Data Cleaning
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple


class DataCleaner:
    """Clean and preprocess datasets"""
    
    @staticmethod
    def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows"""
        return df.drop_duplicates()
    
    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        numeric_strategy: str = 'median',
        categorical_strategy: str = 'mode'
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Handle missing values
        
        Args:
            df: Input DataFrame
            numeric_strategy: Strategy for numeric columns ('mean', 'median', 'drop')
            categorical_strategy: Strategy for categorical columns ('mode', 'unknown', 'drop')
            
        Returns:
            (cleaned DataFrame, report)
        """
        df_clean = df.copy()
        report = {
            "original_missing": int(df.isna().sum().sum()),
            "columns_processed": [],
            "rows_dropped": 0
        }
        
        # Numeric columns
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df_clean[col].isna().any():
                missing_count = df_clean[col].isna().sum()
                
                if numeric_strategy == 'mean':
                    df_clean[col].fillna(df_clean[col].mean(), inplace=True)
                elif numeric_strategy == 'median':
                    df_clean[col].fillna(df_clean[col].median(), inplace=True)
                elif numeric_strategy == 'drop':
                    df_clean = df_clean.dropna(subset=[col])
                    report["rows_dropped"] += missing_count
                
                report["columns_processed"].append({
                    "column": col,
                    "type": "numeric",
                    "missing_count": int(missing_count),
                    "strategy": numeric_strategy
                })
        
        # Categorical columns
        categorical_cols = df_clean.select_dtypes(include=['object', 'category']).columns
        for col in categorical_cols:
            if df_clean[col].isna().any():
                missing_count = df_clean[col].isna().sum()
                
                if categorical_strategy == 'mode':
                    mode_value = df_clean[col].mode()
                    if len(mode_value) > 0:
                        df_clean[col].fillna(mode_value[0], inplace=True)
                elif categorical_strategy == 'unknown':
                    df_clean[col].fillna('Unknown', inplace=True)
                elif categorical_strategy == 'drop':
                    df_clean = df_clean.dropna(subset=[col])
                    report["rows_dropped"] += missing_count
                
                report["columns_processed"].append({
                    "column": col,
                    "type": "categorical",
                    "missing_count": int(missing_count),
                    "strategy": categorical_strategy
                })
        
        report["final_missing"] = int(df_clean.isna().sum().sum())
        report["final_shape"] = df_clean.shape
        
        return df_clean, report
    
    @staticmethod
    def drop_high_missing_columns(
        df: pd.DataFrame,
        threshold: float = 50.0
    ) -> Tuple[pd.DataFrame, list]:
        """
        Drop columns with high percentage of missing values
        
        Args:
            df: Input DataFrame
            threshold: Percentage threshold
            
        Returns:
            (cleaned DataFrame, list of dropped columns)
        """
        df_clean = df.copy()
        dropped = []
        
        for col in df.columns:
            missing_pct = (df[col].isna().sum() / len(df)) * 100
            if missing_pct > threshold:
                df_clean = df_clean.drop(columns=[col])
                dropped.append(col)
        
        return df_clean, dropped