"""
Correlation Analysis
"""
import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr
from typing import Dict, Any, Optional, List


def calculate_correlations(
    df: pd.DataFrame,
    variables: Optional[List[str]] = None,
    method: str = "pearson"
) -> Dict[str, Any]:
    """
    Calculate correlation matrix for numerical variables
    
    Args:
        df: Input DataFrame
        variables: List of variables to correlate (if None, uses all numeric columns)
        method: Correlation method ('pearson', 'spearman', 'kendall')
        
    Returns:
        Dictionary with correlation results
    """
    # Select numeric columns if variables not specified
    if variables is None:
        numeric_df = df.select_dtypes(include=[np.number])
    else:
        numeric_df = df[variables].select_dtypes(include=[np.number])
    
    if numeric_df.empty or numeric_df.shape[1] < 2:
        return {
            "error": "Need at least 2 numeric variables for correlation analysis",
            "variables_analyzed": list(numeric_df.columns)
        }
    
    # Calculate correlation matrix
    corr_matrix = numeric_df.corr(method=method)
    
    # Find significant correlations (excluding diagonal)
    significant_pairs = []
    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            var1 = corr_matrix.columns[i]
            var2 = corr_matrix.columns[j]
            corr_value = corr_matrix.iloc[i, j]
            
            # Calculate p-value for Pearson correlation
            if method == "pearson":
                try:
                    _, p_value = pearsonr(numeric_df[var1], numeric_df[var2])
                    is_significant = p_value < 0.05
                except:
                    p_value = None
                    is_significant = False
                    
                significant_pairs.append({
                    "variable_1": var1,
                    "variable_2": var2,
                    "correlation": float(corr_value),
                    "p_value": float(p_value) if p_value is not None else None,
                    "significant": is_significant,
                    "strength": "very strong" if abs(corr_value) > 0.9 else "strong" if abs(corr_value) > 0.7 else "moderate" if abs(corr_value) > 0.5 else "weak" if abs(corr_value) > 0.3 else "very weak"
                })
            else:
                significant_pairs.append({
                    "variable_1": var1,
                    "variable_2": var2,
                    "correlation": float(corr_value),
                    "strength": "very strong" if abs(corr_value) > 0.9 else "strong" if abs(corr_value) > 0.7 else "moderate" if abs(corr_value) > 0.5 else "weak" if abs(corr_value) > 0.3 else "very weak"
                })
    
    # Sort by absolute correlation value
    significant_pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)
    
    results = {
        "method": method,
        "variables_analyzed": list(numeric_df.columns),
        "correlation_matrix": corr_matrix.to_dict(),
        "significant_pairs": significant_pairs,
        "sample_size": len(numeric_df)
    }
    
    return results