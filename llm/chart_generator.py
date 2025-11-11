"""
Direct LLM Chart Generator - Real-time chart generation
"""
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
from typing import Dict, Any, Optional, Tuple
import re
import numpy as np
from datetime import datetime


class LLMChartGenerator:
    """
    Generate charts directly based on LLM analysis without pre-storage
    """
    
    def __init__(self):
        # Set matplotlib style
        sns.set_theme(style="whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)
        plt.rcParams['font.size'] = 10
    
    async def generate_chart_from_query(
        self, 
        query: str, 
        df: pd.DataFrame,
        return_figure: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a chart directly from user query using LLM intelligence
        
        Args:
            query: User's chart request
            df: DataFrame to visualize
            return_figure: Whether to return matplotlib figure object
            
        Returns:
            Dict with chart data (base64 image, config, etc.)
        """
        try:
            # Get LLM recommendation
            config = await self._get_chart_config(query, df)
            
            # Generate chart
            fig = await self._create_chart(config, df)
            
            # Convert to various formats
            result = {
                'config': config,
                'title': config.get('title', 'Chart'),
                'type': config.get('chart_type', 'unknown'),
                'timestamp': datetime.now().isoformat()
            }
            
            if return_figure:
                result['figure'] = fig
            
            # Convert to base64 for web display
            buffer = io.BytesIO()
            fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            result['base64'] = img_base64
            
            buffer.close()
            
            # Close figure if not returning it
            if not return_figure:
                plt.close(fig)
            
            return result
            
        except Exception as e:
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    async def _get_chart_config(self, query: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Use LLM to analyze query and determine optimal chart configuration
        """
        from llm.claude_client import call_claude
        
        # Analyze dataset
        dataset_info = self._analyze_dataset(df)
        
        prompt = f"""
        User wants: "{query}"
        
        Dataset Analysis:
        - Shape: {df.shape[0]} rows × {df.shape[1]} columns
        - Numeric columns: {dataset_info['numeric_columns']}
        - Categorical columns: {dataset_info['categorical_columns']}
        - Sample data: {json.dumps(dataset_info['sample_data'], default=str)}
        
        Determine the best chart and return JSON:
        {{
            "chart_type": "bar|histogram|scatter|box|heatmap|line|pie|violin",
            "x_column": "column_name",
            "y_column": "column_name or null",
            "group_column": "column_name or null", 
            "title": "Descriptive chart title",
            "style": "default|seaborn|minimal",
            "filters": {{"column": "condition"}},
            "special_handling": {{
                "is_likert": false,
                "is_time_series": false,
                "is_one_hot_encoded": false,
                "prefix": ""
            }},
            "reasoning": "Why this chart type and configuration"
        }}
        
        Chart Type Guidelines:
        - "distribution of X" or "histogram of X" → histogram
        - "compare X by Y" or "X vs Y" → bar, box, or violin
        - "correlation" or "relationship between" → scatter or heatmap
        - "trend over time" → line
        - "proportion of" → pie
        - "all categories" or "frequency" → bar
        - Scale 1-5 or 1-7 responses → histogram with special likert handling
        """
        
        try:
            response = await call_claude(
                prompt=prompt,
                system="You are a data visualization expert. Always return valid JSON."
            )
            
            config = json.loads(response)
            return config
            
        except Exception as e:
            # Fallback configuration
            return self._fallback_config(query, df)
    
    async def _create_chart(self, config: Dict[str, Any], df: pd.DataFrame) -> plt.Figure:
        """
        Create the actual chart based on configuration
        """
        chart_type = config.get('chart_type', 'bar')
        x_col = config.get('x_column')
        y_col = config.get('y_column')
        group_col = config.get('group_column')
        title = config.get('title', 'Chart')
        
        # Apply filters
        filtered_df = self._apply_filters(df, config.get('filters', {}))
        
        # Create figure
        fig, ax = plt.subplots(figsize=(12, 8))
        
        try:
            if chart_type == 'bar':
                await self._create_bar_chart(ax, filtered_df, x_col, title)
            
            elif chart_type == 'histogram':
                await self._create_histogram(ax, filtered_df, x_col, title, config)
            
            elif chart_type == 'scatter':
                await self._create_scatter(ax, filtered_df, x_col, y_col, group_col, title)
            
            elif chart_type == 'box':
                await self._create_box_plot(ax, filtered_df, x_col, y_col, title)
            
            elif chart_type == 'heatmap':
                await self._create_heatmap(ax, filtered_df, title)
            
            elif chart_type == 'line':
                await self._create_line_chart(ax, filtered_df, x_col, y_col, title)
            
            elif chart_type == 'pie':
                await self._create_pie_chart(ax, filtered_df, x_col, title)
            
            elif chart_type == 'violin':
                await self._create_violin_plot(ax, filtered_df, x_col, y_col, title)
            
            else:
                # Default to bar chart
                await self._create_bar_chart(ax, filtered_df, x_col or filtered_df.columns[0], title)
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            # Create error chart
            ax.text(0.5, 0.5, f"Error creating chart:\n{str(e)}", 
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_title(f"Error: {title}")
            return fig
    
    async def _create_bar_chart(self, ax, df: pd.DataFrame, col: str, title: str):
        """Create bar chart"""
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found")
        
        value_counts = df[col].value_counts().head(20)
        
        bars = ax.bar(range(len(value_counts)), value_counts.values, 
                     color='steelblue', alpha=0.8, edgecolor='black')
        
        ax.set_xticks(range(len(value_counts)))
        ax.set_xticklabels(value_counts.index, rotation=45, ha='right')
        ax.set_ylabel('Count')
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Add value labels
        for i, v in enumerate(value_counts.values):
            ax.text(i, v, str(v), ha='center', va='bottom')
    
    async def _create_histogram(self, ax, df: pd.DataFrame, col: str, title: str, config: Dict):
        """Create histogram"""
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found")
        
        data = pd.to_numeric(df[col], errors='coerce').dropna()
        
        # Check if it's a Likert scale
        special = config.get('special_handling', {})
        if special.get('is_likert', False):
            bins = range(int(data.min()), int(data.max()) + 2)
        else:
            bins = 30
        
        ax.hist(data, bins=bins, alpha=0.7, color='steelblue', edgecolor='black')
        ax.set_xlabel(col)
        ax.set_ylabel('Frequency')
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    async def _create_scatter(self, ax, df: pd.DataFrame, x_col: str, y_col: str, group_col: str, title: str):
        """Create scatter plot"""
        if x_col not in df.columns or y_col not in df.columns:
            raise ValueError("Required columns not found")
        
        if group_col and group_col in df.columns:
            groups = df[group_col].unique()[:10]  # Limit groups
            colors = plt.cm.Set3(np.linspace(0, 1, len(groups)))
            
            for group, color in zip(groups, colors):
                mask = df[group_col] == group
                ax.scatter(df.loc[mask, x_col], df.loc[mask, y_col], 
                          label=str(group), color=color, alpha=0.6)
            ax.legend()
        else:
            ax.scatter(df[x_col], df[y_col], alpha=0.6, color='steelblue')
        
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    async def _create_box_plot(self, ax, df: pd.DataFrame, x_col: str, y_col: str, title: str):
        """Create box plot"""
        if y_col:
            df.boxplot(column=x_col, by=y_col, ax=ax)
        else:
            df.boxplot(column=x_col, ax=ax)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.suptitle('')  # Remove default title
    
    async def _create_heatmap(self, ax, df: pd.DataFrame, title: str):
        """Create correlation heatmap"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            raise ValueError("Need at least 2 numeric columns for heatmap")
        
        corr = df[numeric_cols].corr()
        
        sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, 
                   square=True, ax=ax, vmin=-1, vmax=1)
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    async def _create_line_chart(self, ax, df: pd.DataFrame, x_col: str, y_col: str, title: str):
        """Create line chart"""
        if x_col not in df.columns or y_col not in df.columns:
            raise ValueError("Required columns not found")
        
        # Sort by x column
        df_sorted = df.sort_values(x_col)
        ax.plot(df_sorted[x_col], df_sorted[y_col], marker='o', linewidth=2)
        
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    async def _create_pie_chart(self, ax, df: pd.DataFrame, col: str, title: str):
        """Create pie chart"""
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found")
        
        value_counts = df[col].value_counts().head(10)
        
        ax.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%')
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    async def _create_violin_plot(self, ax, df: pd.DataFrame, x_col: str, y_col: str, title: str):
        """Create violin plot"""
        if x_col not in df.columns or y_col not in df.columns:
            raise ValueError("Required columns not found")
        
        # Use seaborn for violin plot
        sns.violinplot(data=df, x=y_col, y=x_col, ax=ax)
        ax.set_title(title, fontsize=14, fontweight='bold')
    
    def _analyze_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze dataset to provide context to LLM"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Sample data for each column type
        sample_data = {}
        
        for col in (numeric_cols + categorical_cols)[:10]:
            if col in numeric_cols:
                sample_data[col] = {
                    'type': 'numeric',
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean())
                }
            else:
                sample_data[col] = {
                    'type': 'categorical',
                    'unique_count': df[col].nunique(),
                    'top_values': df[col].value_counts().head(3).to_dict()
                }
        
        return {
            'numeric_columns': numeric_cols,
            'categorical_columns': categorical_cols,
            'sample_data': sample_data
        }
    
    def _apply_filters(self, df: pd.DataFrame, filters: Dict[str, str]) -> pd.DataFrame:
        """Apply filters to dataframe"""
        filtered_df = df.copy()
        
        for col, condition in filters.items():
            if col in filtered_df.columns:
                try:
                    filtered_df = filtered_df.query(f"`{col}` {condition}")
                except Exception:
                    pass  # Skip invalid filters
        
        return filtered_df
    
    def _fallback_config(self, query: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Fallback configuration when LLM fails"""
        
        # Simple keyword-based logic
        query_lower = query.lower()
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if 'distribution' in query_lower or 'histogram' in query_lower:
            col = numeric_cols[0] if numeric_cols else categorical_cols[0]
            chart_type = 'histogram' if numeric_cols else 'bar'
        
        elif 'correlation' in query_lower:
            chart_type = 'heatmap'
            col = None
        
        elif 'compare' in query_lower or 'vs' in query_lower:
            chart_type = 'box'
            col = categorical_cols[0] if categorical_cols else numeric_cols[0]
        
        else:
            # Default to bar chart of first column
            col = categorical_cols[0] if categorical_cols else numeric_cols[0]
            chart_type = 'bar'
        
        return {
            'chart_type': chart_type,
            'x_column': col,
            'y_column': None,
            'title': f"Analysis: {query}",
            'reasoning': 'Fallback configuration'
        }


# Example usage function
async def generate_chart_for_streamlit(query: str, df: pd.DataFrame) -> Dict[str, Any]:
    """
    Convenience function for Streamlit integration
    
    Returns chart data suitable for st.image() display
    """
    generator = LLMChartGenerator()
    result = await generator.generate_chart_from_query(query, df)
    
    if 'base64' in result:
        # Return data suitable for Streamlit
        return {
            'success': True,
            'image_data': base64.b64decode(result['base64']),
            'title': result.get('title'),
            'type': result.get('type'),
            'base64': result['base64']
        }
    else:
        return {
            'success': False,
            'error': result.get('error', 'Unknown error')
        }