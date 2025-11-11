"""
Enhanced Chart Manager - LLM-Driven with Smart Caching
"""
import json
import hashlib
import pickle
from pathlib import Path
from typing import Dict, Any, Optional, List
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

from llm.claude_client import call_claude
from tools.visualization.charts import (
    create_bar_chart, create_distribution_plot, create_correlation_heatmap,
    create_grouped_bar_chart, create_box_plot, create_likert_chart, 
    create_one_hot_mean_chart, save_figure
)


class EnhancedChartManager:
    """
    LLM-driven chart generation with intelligent caching
    """
    
    def __init__(self, cache_dir: str = "data/chart_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Chart type mapping
        self.chart_functions = {
            'bar': create_bar_chart,
            'histogram': create_distribution_plot, 
            'distribution': create_distribution_plot,
            'correlation': create_correlation_heatmap,
            'heatmap': create_correlation_heatmap,
            'grouped_bar': create_grouped_bar_chart,
            'box': create_box_plot,
            'boxplot': create_box_plot,
            'likert': create_likert_chart,
            'one_hot': create_one_hot_mean_chart
        }
    
    async def generate_chart(
        self, 
        query: str, 
        df: pd.DataFrame, 
        force_regenerate: bool = False
    ) -> Dict[str, Any]:
        """
        Generate chart based on user query with LLM intelligence
        
        Args:
            query: User's chart request
            df: DataFrame to analyze
            force_regenerate: Skip cache and regenerate
            
        Returns:
            Dict with chart info including path and base64
        """
        
        # Create cache key
        cache_key = self._create_cache_key(query, df)
        
        # Check cache first (unless forced regeneration)
        if not force_regenerate:
            cached = self._get_from_cache(cache_key)
            if cached:
                return cached
        
        # Get LLM recommendation
        chart_config = await self._get_llm_chart_config(query, df)
        
        # Generate the chart
        chart_result = await self._create_chart_from_config(chart_config, df)
        
        # Cache the result
        self._save_to_cache(cache_key, chart_result)
        
        return chart_result
    
    async def _get_llm_chart_config(self, query: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Use LLM to determine optimal chart configuration"""
        
        # Get column info for context
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Sample data for context
        sample_data = {}
        for col in (numeric_cols + categorical_cols)[:10]:
            if col in numeric_cols:
                sample_data[col] = {
                    'type': 'numeric',
                    'range': [df[col].min(), df[col].max()],
                    'mean': df[col].mean()
                }
            else:
                sample_data[col] = {
                    'type': 'categorical', 
                    'unique_values': df[col].value_counts().head(5).to_dict()
                }
        
        prompt = f"""
        The user wants: "{query}"
        
        Dataset info:
        - Shape: {df.shape[0]} rows × {df.shape[1]} columns
        - Numeric columns: {numeric_cols}
        - Categorical columns: {categorical_cols}
        - Sample data: {json.dumps(sample_data, default=str)}
        
        Choose the best visualization and return JSON:
        {{
            "chart_type": "bar|histogram|distribution|correlation|heatmap|grouped_bar|box|likert|one_hot",
            "x_column": "column_name or null",
            "y_column": "column_name or null", 
            "group_column": "column_name or null",
            "columns": ["list", "of", "columns"] or null,
            "title": "Descriptive chart title",
            "filters": {{"column": "condition"}} or null,
            "reasoning": "Why this chart type is optimal"
        }}
        
        Guidelines:
        - For "what's the distribution of X" → histogram/distribution
        - For "compare X by Y" → grouped_bar or box
        - For "correlation between variables" → heatmap
        - For "show all categories of X" → bar
        - For likert scales (1-5, 1-7) → likert
        - For one-hot encoded columns (prefix_option) → one_hot
        """
        
        try:
            response = await call_claude(
                prompt=prompt,
                system="You are a data visualization expert. Return only valid JSON."
            )
            
            config = json.loads(response)
            return config
            
        except Exception as e:
            # Fallback to simple configuration
            return {
                "chart_type": "bar",
                "x_column": categorical_cols[0] if categorical_cols else numeric_cols[0],
                "title": f"Analysis for: {query}",
                "reasoning": f"Fallback due to error: {e}"
            }
    
    async def _create_chart_from_config(self, config: Dict[str, Any], df: pd.DataFrame) -> Dict[str, Any]:
        """Create chart based on LLM configuration"""
        
        chart_type = config.get('chart_type', 'bar')
        
        # Apply filters if specified
        filtered_df = df.copy()
        filters = config.get('filters', {})
        if filters:
            for col, condition in filters.items():
                if col in filtered_df.columns:
                    try:
                        filtered_df = filtered_df.query(f"`{col}` {condition}")
                    except:
                        pass
        
        # Generate chart based on type
        try:
            if chart_type in self.chart_functions:
                func = self.chart_functions[chart_type]
                
                # Prepare arguments based on chart type
                if chart_type in ['bar', 'histogram', 'distribution', 'likert']:
                    col = config.get('x_column') or config.get('columns', [None])[0]
                    if col and col in filtered_df.columns:
                        fig = func(filtered_df, col, title=config.get('title'))
                    else:
                        raise ValueError(f"Column {col} not found")
                
                elif chart_type in ['correlation', 'heatmap']:
                    cols = config.get('columns') or filtered_df.select_dtypes(include=['number']).columns.tolist()
                    fig = func(filtered_df, cols[:20], title=config.get('title'))
                
                elif chart_type in ['grouped_bar', 'box']:
                    x_col = config.get('x_column')
                    y_col = config.get('y_column') or config.get('group_column')
                    if x_col and y_col and x_col in filtered_df.columns and y_col in filtered_df.columns:
                        fig = func(filtered_df, x_col, y_col, title=config.get('title'))
                    else:
                        raise ValueError("Required columns not found for grouped chart")
                
                elif chart_type == 'one_hot':
                    prefix = config.get('x_column', '')
                    if prefix:
                        fig = func(filtered_df, prefix, title=config.get('title'))
                    else:
                        raise ValueError("Prefix required for one-hot chart")
                
                else:
                    raise ValueError(f"Unknown chart type: {chart_type}")
                
                # Save figure
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"{chart_type}_{timestamp}"
                saved = save_figure(fig, filename=filename, return_base64=True)
                
                return {
                    'type': chart_type,
                    'title': config.get('title'),
                    'image_path': saved['path'],
                    'base64': saved.get('base64'),
                    'config': config,
                    'timestamp': datetime.now().isoformat()
                }
                
            else:
                raise ValueError(f"Unsupported chart type: {chart_type}")
                
        except Exception as e:
            # Fallback to simple bar chart
            try:
                col = (df.select_dtypes(include=['object']).columns.tolist() + 
                      df.select_dtypes(include=['number']).columns.tolist())[0]
                fig = create_bar_chart(df, col, title="Fallback Chart")
                saved = save_figure(fig, filename="fallback_chart", return_base64=True)
                
                return {
                    'type': 'bar',
                    'title': 'Fallback Chart',
                    'image_path': saved['path'],
                    'base64': saved.get('base64'),
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                }
            except:
                return {'error': 'Could not generate any chart'}
    
    def _create_cache_key(self, query: str, df: pd.DataFrame) -> str:
        """Create cache key from query and data fingerprint"""
        
        # Create data fingerprint
        data_fingerprint = {
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict()
        }
        
        # Hash the combination
        content = f"{query}_{json.dumps(data_fingerprint, sort_keys=True, default=str)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_from_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve chart from cache if available and fresh"""
        
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        if not cache_file.exists():
            return None
        
        try:
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)
            
            # Check if cache is still fresh (e.g., less than 1 hour old)
            cache_time = datetime.fromisoformat(cached_data['timestamp'])
            if datetime.now() - cache_time > timedelta(hours=1):
                return None
            
            # Verify image file still exists
            if 'image_path' in cached_data and Path(cached_data['image_path']).exists():
                return cached_data
                
        except Exception:
            pass
        
        return None
    
    def _save_to_cache(self, cache_key: str, chart_result: Dict[str, Any]):
        """Save chart result to cache"""
        
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(chart_result, f)
        except Exception as e:
            print(f"Failed to cache chart: {e}")
    
    def clear_cache(self, older_than_hours: int = 24):
        """Clear old cache files"""
        
        cutoff = datetime.now() - timedelta(hours=older_than_hours)
        
        for cache_file in self.cache_dir.glob("*.pkl"):
            if cache_file.stat().st_mtime < cutoff.timestamp():
                cache_file.unlink()