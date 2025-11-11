"""
Group Comparison Analysis
"""
import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Any


def perform_group_comparison(
    df: pd.DataFrame,
    variable: str,
    group_variable: str
) -> Dict[str, Any]:
    """
    Perform group comparison (t-test or ANOVA)
    
    Args:
        df: Input DataFrame
        variable: Continuous variable to compare
        group_variable: Grouping variable
        
    Returns:
        Dictionary with comparison results
    """
    groups = df[group_variable].unique()
    num_groups = len(groups)
    
    results = {
        "variable": variable,
        "group_variable": group_variable,
        "num_groups": num_groups,
        "groups": {}
    }
    
    # Calculate statistics for each group
    for group in groups:
        group_data = df[df[group_variable] == group][variable].dropna()
        
        results["groups"][str(group)] = {
            "n": int(len(group_data)),
            "mean": float(group_data.mean()),
            "median": float(group_data.median()),
            "std": float(group_data.std()),
            "min": float(group_data.min()),
            "max": float(group_data.max())
        }
    
    # Perform statistical test
    if num_groups == 2:
        # Independent samples t-test
        group1_data = df[df[group_variable] == groups[0]][variable].dropna()
        group2_data = df[df[group_variable] == groups[1]][variable].dropna()
        
        t_stat, p_value = stats.ttest_ind(group1_data, group2_data)
        
        # Effect size (Cohen's d)
        pooled_std = np.sqrt(
            ((len(group1_data) - 1) * group1_data.std()**2 + 
             (len(group2_data) - 1) * group2_data.std()**2) /
            (len(group1_data) + len(group2_data) - 2)
        )
        cohens_d = (group1_data.mean() - group2_data.mean()) / pooled_std
        
        results["test"] = {
            "type": "t-test",
            "statistic": float(t_stat),
            "p_value": float(p_value),
            "significant": p_value < 0.05,
            "cohens_d": float(cohens_d),
            "effect_size": _interpret_cohens_d(abs(cohens_d)),
            "interpretation": "Significant difference between groups" if p_value < 0.05 else "No significant difference"
        }
        
    elif num_groups > 2:
        # One-way ANOVA
        group_data = [df[df[group_variable] == g][variable].dropna() for g in groups]
        
        f_stat, p_value = stats.f_oneway(*group_data)
        
        results["test"] = {
            "type": "ANOVA",
            "statistic": float(f_stat),
            "p_value": float(p_value),
            "significant": p_value < 0.05,
            "interpretation": "Significant difference among groups" if p_value < 0.05 else "No significant difference"
        }
    
    return results


def _interpret_cohens_d(d: float) -> str:
    """Interpret Cohen's d effect size"""
    if d < 0.2:
        return "negligible"
    elif d < 0.5:
        return "small"
    elif d < 0.8:
        return "medium"
    else:
        return "large"