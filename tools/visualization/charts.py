"""
Chart Generation Functions
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional
from pathlib import Path
import io
import base64
from datetime import datetime

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 10


def create_bar_chart(
    df: pd.DataFrame,
    column: str,
    title: Optional[str] = None,
    max_categories: int = 20
) -> plt.Figure:
    """
    Create bar chart for categorical variable
    
    Args:
        df: Input DataFrame
        column: Column to visualize
        title: Chart title
        max_categories: Maximum categories to show
        
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    value_counts = df[column].value_counts().head(max_categories)
    
    ax.bar(
        range(len(value_counts)),
        value_counts.values,
        color='steelblue',
        alpha=0.8,
        edgecolor='black'
    )
    
    ax.set_xticks(range(len(value_counts)))
    ax.set_xticklabels(value_counts.index, rotation=45, ha='right')
    ax.set_xlabel(column, fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title(title or f"Distribution of {column}", fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, v in enumerate(value_counts.values):
        ax.text(i, v, str(v), ha='center', va='bottom')
    
    plt.tight_layout()
    
    return fig


def create_distribution_plot(
    df: pd.DataFrame,
    column: str,
    title: Optional[str] = None
) -> plt.Figure:
    """
    Create distribution plot (histogram + KDE)
    
    Args:
        df: Input DataFrame
        column: Column to visualize
        title: Chart title
        
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    data = df[column].dropna()
    
    # Histogram
    ax.hist(data, bins=30, alpha=0.7, color='steelblue', edgecolor='black')
    ax.set_xlabel(column, fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    
    # KDE
    ax2 = ax.twinx()
    data.plot(kind='kde', ax=ax2, color='red', linewidth=2)
    ax2.set_ylabel('Density', color='red', fontsize=12)
    ax2.tick_params(axis='y', labelcolor='red')
    
    ax.set_title(title or f"Distribution of {column}", fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    return fig


def create_correlation_heatmap(
    df: pd.DataFrame,
    columns: Optional[list] = None,
    title: Optional[str] = None
) -> plt.Figure:
    """
    Create correlation heatmap
    
    Args:
        df: Input DataFrame
        columns: Columns to include (None = all numeric)
        title: Chart title
        
    Returns:
        Matplotlib figure
    """
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    corr_matrix = df[columns].corr()
    
    fig, ax = plt.subplots(figsize=(12, 10))
    
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt='.2f',
        cmap='coolwarm',
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8},
        ax=ax,
        vmin=-1,
        vmax=1
    )
    
    ax.set_title(title or "Correlation Heatmap", fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    
    return fig


def create_grouped_bar_chart(
    df: pd.DataFrame,
    var1: str,
    var2: str,
    title: Optional[str] = None
) -> plt.Figure:
    """
    Create grouped bar chart for crosstab
    
    Args:
        df: Input DataFrame
        var1: First variable (x-axis)
        var2: Second variable (groups)
        title: Chart title
        
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create crosstab
    ct = pd.crosstab(df[var1], df[var2])
    
    # Plot
    ct.plot(kind='bar', ax=ax, width=0.8)
    
    ax.set_xlabel(var1, fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title(title or f"{var1} by {var2}", fontsize=14, fontweight='bold')
    ax.legend(title=var2, bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(axis='y', alpha=0.3)
    
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    return fig


def create_box_plot(
    df: pd.DataFrame,
    variable: str,
    group_variable: Optional[str] = None,
    title: Optional[str] = None
) -> plt.Figure:
    """
    Create box plot
    
    Args:
        df: Input DataFrame
        variable: Variable to plot
        group_variable: Optional grouping variable
        title: Chart title
        
    Returns:
        Matplotlib figure
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if group_variable:
        df.boxplot(column=variable, by=group_variable, ax=ax)
        ax.set_xlabel(group_variable, fontsize=12)
    else:
        df.boxplot(column=variable, ax=ax)
    
    ax.set_ylabel(variable, fontsize=12)
    ax.set_title(title or f"Box Plot of {variable}", fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    plt.suptitle('')  # Remove default title
    plt.tight_layout()
    
    return fig


def save_figure(
    fig: plt.Figure,
    filename: Optional[str] = None,
    folder: Optional[str] = "data/exports/charts",
    dpi: int = 150,
    close: bool = True,
    return_base64: bool = False
) -> dict:
    """
    Save a matplotlib figure to disk and optionally return base64-encoded PNG.

    Args:
        fig: Matplotlib figure to save
        filename: Optional filename (without path). If None, uses timestamp
        folder: Folder to save images into (created if missing)
        dpi: Image DPI
        close: Whether to close the figure after saving
        return_base64: If True, also return a base64-encoded PNG string

    Returns:
        dict with keys: 'path' (str) and optionally 'base64' (str)
    """
    out_dir = Path(folder)
    out_dir.mkdir(parents=True, exist_ok=True)

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"chart_{timestamp}.png"
    else:
        # ensure filename ends with .png
        if not filename.lower().endswith('.png'):
            filename = f"{filename}.png"

    out_path = out_dir / filename

    # Save to disk
    fig.savefig(out_path, dpi=dpi, bbox_inches='tight')

    result = {"path": str(out_path)}

    if return_base64:
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
        buf.seek(0)
        b64 = base64.b64encode(buf.read()).decode('utf-8')
        result['base64'] = b64
        buf.close()

    if close:
        try:
            plt.close(fig)
        except Exception:
            pass

    return result


def create_likert_chart(
    df: pd.DataFrame,
    column: str,
    order: Optional[list] = None,
    title: Optional[str] = None,
) -> plt.Figure:
    """
    Create a simple Likert-style bar chart for a single column.

    This function supports numeric Likert (1-5) or textual responses. If `order`
    is provided it will be used to order the categories; otherwise categories
    are sorted by numeric value (if possible) or by frequency.
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    series = df[column].dropna()
    # Try to coerce to numeric scale
    try:
        numeric = pd.to_numeric(series, errors='coerce')
        if numeric.notna().sum() >= max(2, int(len(series) * 0.2)):
            # treat as numeric likert
            counts = numeric.value_counts().sort_index()
            labels = [str(int(x)) for x in counts.index]
        else:
            raise ValueError
    except Exception:
        counts = series.value_counts()
        labels = counts.index.tolist()

    # Apply provided order if available
    if order:
        ordered = [lbl for lbl in order if lbl in counts.index]
        counts = counts.reindex(ordered).fillna(0)
        labels = ordered

    perc = (counts / counts.sum()) * 100

    bars = ax.bar(range(len(perc)), perc.values, color=sns.color_palette('RdYlBu', n_colors=len(perc)))
    ax.set_xticks(range(len(perc)))
    ax.set_xticklabels(labels, rotation=45, ha='right')
    ax.set_ylabel('Percent (%)', fontsize=12)
    ax.set_title(title or f"Likert distribution for {column}", fontsize=14, fontweight='bold')

    # Annotate
    for i, v in enumerate(perc.values):
        ax.text(i, v + 0.5, f"{v:.1f}%", ha='center', va='bottom')

    plt.tight_layout()
    return fig


def create_one_hot_mean_chart(
    df: pd.DataFrame,
    prefix: str,
    title: Optional[str] = None,
) -> plt.Figure:
    """
    Create a bar chart showing means (proportions) of one-hot encoded columns.

    The function looks for columns that start with `prefix` (e.g. 'q1_') and
    computes the mean of each column (assuming 0/1 encoding), showing percentage
    of respondents who selected each option.
    """
    # Find one-hot columns
    oh_cols = [c for c in df.columns if str(c).startswith(prefix)]

    if not oh_cols:
        raise ValueError(f"No one-hot columns found with prefix '{prefix}'")

    means = df[oh_cols].mean().sort_values(ascending=False)
    labels = [c.replace(prefix, '') for c in means.index]
    perc = means * 100

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(range(len(perc)), perc.values, color='steelblue', edgecolor='black')
    ax.set_xticks(range(len(perc)))
    ax.set_xticklabels(labels, rotation=45, ha='right')
    ax.set_ylabel('Percent selecting option (%)', fontsize=12)
    ax.set_title(title or f"Selection proportions for {prefix}", fontsize=14, fontweight='bold')

    for i, v in enumerate(perc.values):
        ax.text(i, v, f"{v:.1f}%", ha='center', va='bottom')

    plt.tight_layout()
    return fig