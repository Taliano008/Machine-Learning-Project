"""
Descriptive Statistics
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional


def calculate_descriptive_stats(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Calculate comprehensive descriptive statistics
    
    Args:
        df: Input DataFrame
        columns: Columns to analyze (None = all numeric)
        
    Returns:
        Dictionary with statistics
    """
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    results = {}
    
    for col in columns:
        if col not in df.columns:
            continue
        
        series = df[col].dropna()
        
        if len(series) == 0:
            continue
        
        stats = {
            "count": int(len(series)),
            "missing": int(df[col].isna().sum()),
            "missing_pct": float((df[col].isna().sum() / len(df)) * 100),
            "unique": int(series.nunique()),
        }
        
        # Numeric statistics
        if pd.api.types.is_numeric_dtype(series):
            stats.update({
                "mean": float(series.mean()),
                "median": float(series.median()),
                "std": float(series.std()),
                "min": float(series.min()),
                "max": float(series.max()),
                "q25": float(series.quantile(0.25)),
                "q50": float(series.quantile(0.50)),
                "q75": float(series.quantile(0.75)),
                "range": float(series.max() - series.min()),
            })
            
            # Detect outliers
            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = series[(series < lower_bound) | (series > upper_bound)]
            
            stats["outliers_count"] = int(len(outliers))
            stats["outliers_pct"] = float((len(outliers) / len(series)) * 100)
        
        # Categorical statistics
        else:
            value_counts = series.value_counts()
            stats.update({
                "top_value": str(value_counts.index[0]),
                "top_frequency": int(value_counts.iloc[0]),
                "top_percentage": float((value_counts.iloc[0] / len(series)) * 100),
                "value_distribution": {
                    str(k): int(v) for k, v in value_counts.head(10).items()
                }
            })
        
        results[col] = stats
    
    return results


def calculate_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate overall dataset summary
    
    Args:
        df: Input DataFrame
        
    Returns:
        Summary dictionary
    """
    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "numeric_columns": len(df.select_dtypes(include=[np.number]).columns),
        "categorical_columns": len(df.select_dtypes(include=['object', 'category']).columns),
        "total_missing": int(df.isna().sum().sum()),
        "missing_percentage": float((df.isna().sum().sum() / (df.shape[0] * df.shape[1])) * 100),
        "duplicate_rows": int(df.duplicated().sum())
    }