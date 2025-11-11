"""
Crosstabulation Analysis
"""
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency
from typing import Dict, Any, Optional


def perform_crosstab(
    df: pd.DataFrame,
    var1: str,
    var2: str,
    normalize: Optional[str] = None
) -> Dict[str, Any]:
    """
    Perform crosstabulation analysis
    
    Args:
        df: Input DataFrame
        var1: First variable
        var2: Second variable
        normalize: Normalization ('index', 'columns', 'all', None)
        
    Returns:
        Dictionary with crosstab results
    """
    # Create crosstab
    ct = pd.crosstab(df[var1], df[var2], normalize=normalize, margins=True)
    
    results = {
        "variable_1": var1,
        "variable_2": var2,
        "crosstab": ct.to_dict(),
    }
    
    # Chi-square test
    ct_no_margins = pd.crosstab(df[var1], df[var2])
    
    try:
        chi2, p_value, dof, expected = chi2_contingency(ct_no_margins)
        
        # Cramér's V
        n = ct_no_margins.sum().sum()
        min_dim = min(ct_no_margins.shape[0] - 1, ct_no_margins.shape[1] - 1)
        cramers_v = np.sqrt(chi2 / (n * min_dim)) if min_dim > 0 else 0
        
        results["chi_square_test"] = {
            "statistic": float(chi2),
            "p_value": float(p_value),
            "degrees_of_freedom": int(dof),
            "significant": p_value < 0.05,
            "cramers_v": float(cramers_v),
            "effect_size": "small" if cramers_v < 0.3 else "medium" if cramers_v < 0.5 else "large",
            "interpretation": "Variables are significantly associated" if p_value < 0.05 else "No significant association"
        }
        
    except Exception as e:
        results["chi_square_test"] = {"error": str(e)}
    
    return results