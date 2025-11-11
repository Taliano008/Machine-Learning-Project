"""
Statistical Analysis Node
"""
from typing import Dict, Any
import pandas as pd
from utils.logger import get_logger
from tools.statistics.descriptive import calculate_descriptive_stats
from tools.statistics.crosstab import perform_crosstab
from tools.statistics.correlation import calculate_correlations
from tools.statistics.comparison import perform_group_comparison
from tools.visualization.charts import (
    create_distribution_plot,
    create_box_plot,
    create_bar_chart,
    create_grouped_bar_chart,
    create_likert_chart,
    create_one_hot_mean_chart,
    save_figure,
)
from tools.document_processing.pdf_parser import PDFParser

logger = get_logger(__name__)


async def process(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Perform statistical analysis based on intent
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with analysis results
    """
    logger.info("Performing statistical analysis")
    
    # Load dataset
    dataset_path = state.get("dataset_path")
    if not dataset_path:
        logger.error("No dataset path provided")
        state["current_analysis"]["results"] = {}
        return state
    
    try:
        df = pd.read_csv(dataset_path)
    except:
        try:
            df = pd.read_excel(dataset_path)
        except Exception as e:
            logger.error(f"Could not load dataset: {e}")
            state["current_analysis"]["results"] = {}
            return state
    
    # Get analysis parameters
    intent = state.get("current_analysis", {}).get("intent", "descriptive")
    columns = state.get("current_analysis", {}).get("columns", [])
    filters = state.get("current_analysis", {}).get("filters", {})
    groupby = state.get("current_analysis", {}).get("groupby")
    
    # Apply filters
    if filters:
        for col, condition in filters.items():
            if col in df.columns:
                try:
                    df = df.query(condition)
                except:
                    pass
    
    results = {}
    
    try:
        if intent == "descriptive":
            # Descriptive statistics
            if columns:
                results = calculate_descriptive_stats(df, columns)
            else:
                # All numeric columns
                results = calculate_descriptive_stats(df)
        
        elif intent == "crosstab":
            # Crosstabulation
            if len(columns) >= 2:
                results = perform_crosstab(df, columns[0], columns[1])
            else:
                logger.warning("Crosstab requires at least 2 columns")
                results = {}
        
        elif intent == "correlation":
            # Correlation analysis
            results = calculate_correlations(df, columns if columns else None)
        
        elif intent == "comparison":
            # Group comparison
            if len(columns) >= 2:
                results = perform_group_comparison(df, columns[0], columns[1])
            else:
                logger.warning("Comparison requires at least 2 columns")
                results = {}
        
        elif intent == "insight":
            # General insight generation - descriptive stats as base
            results = calculate_descriptive_stats(df, columns if columns else None)
        
        else:
            # Default to descriptive
            results = calculate_descriptive_stats(df)
        
        state["current_analysis"]["results"] = results
        state["current_analysis"]["row_count"] = len(df)

        # Generate charts for columns (numeric + categorical)
        charts = []

        # Load questionnaire context if provided
        questionnaire = None
        pdf_path = state.get("questionnaire_pdf")
        if pdf_path:
            try:
                parser = PDFParser()
                text = parser.extract_text(pdf_path)
                questionnaire = parser.parse_structure(text)
            except Exception:
                questionnaire = None

        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

        # If user specified columns, restrict
        selected_cols = columns or (numeric_cols + cat_cols)

        for col in selected_cols:
            if col not in df.columns:
                continue

            try:
                if col in numeric_cols:
                    # Distribution and boxplot
                    fig1 = create_distribution_plot(df, col, title=f"Distribution of {col}")
                    res1 = save_figure(fig1, filename=f"dist_{col}", return_base64=True)
                    charts.append({"column": col, "type": "distribution", "title": f"Distribution of {col}", "image_path": res1["path"], "base64": res1.get("base64")})

                    fig2 = create_box_plot(df, col, title=f"Box plot of {col}")
                    res2 = save_figure(fig2, filename=f"box_{col}", return_base64=True)
                    charts.append({"column": col, "type": "boxplot", "title": f"Box plot of {col}", "image_path": res2["path"], "base64": res2.get("base64")})

                else:
                    # Check for one-hot columns matching prefix
                    prefix = f"{col}_"
                    oh_cols = [c for c in df.columns if str(c).startswith(prefix)]
                    if oh_cols:
                        try:
                            fig = create_one_hot_mean_chart(df, prefix, title=f"Selections for {col}")
                            r = save_figure(fig, filename=f"onehot_{col}", return_base64=True)
                            charts.append({"column": col, "type": "one_hot_means", "title": f"Selections for {col}", "image_path": r["path"], "base64": r.get("base64")})
                            continue
                        except Exception:
                            pass

                    # Try detect Likert (from questionnaire or numeric 1-7 patterns)
                    is_likert = False
                    if questionnaire:
                        for q in questionnaire.get("questions", []):
                            if q.get("text") and col.lower() in q.get("text", "").lower():
                                if q.get("type") == "likert_scale":
                                    is_likert = True
                                    break

                    # Also infer from values
                    try:
                        ser = pd.to_numeric(df[col], errors='coerce')
                        unique_vals = ser.dropna().unique()
                        if len(unique_vals) > 1 and set(unique_vals).issubset(set(range(1, 8))):
                            is_likert = True
                    except Exception:
                        pass

                    if is_likert:
                        try:
                            fig = create_likert_chart(df, col, title=f"Likert: {col}")
                            r = save_figure(fig, filename=f"likert_{col}", return_base64=True)
                            charts.append({"column": col, "type": "likert", "title": f"Likert: {col}", "image_path": r["path"], "base64": r.get("base64")})
                        except Exception:
                            # fallback to bar
                            fig = create_bar_chart(df, col, title=col)
                            r = save_figure(fig, filename=f"bar_{col}", return_base64=True)
                            charts.append({"column": col, "type": "bar", "title": f"{col}", "image_path": r["path"], "base64": r.get("base64")})
                    else:
                        fig = create_bar_chart(df, col, title=col)
                        r = save_figure(fig, filename=f"bar_{col}", return_base64=True)
                        charts.append({"column": col, "type": "bar", "title": f"{col}", "image_path": r["path"], "base64": r.get("base64")})

            except Exception as e:
                logger.debug(f"Failed to generate chart for {col}: {e}")

        results["charts"] = charts

        # Merge charts into top-level state for UI rendering
        if "charts" not in state:
            state["charts"] = []
        state["charts"].extend(charts)

        logger.info(f"Analysis complete: {intent}")
        
    except Exception as e:
        logger.error(f"Error in analysis: {e}", exc_info=True)
        state["current_analysis"]["results"] = {}
    
    return state
