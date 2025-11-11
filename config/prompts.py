"""
LLM Prompt Templates
"""

QUERY_UNDERSTANDING_PROMPT = """You are analyzing a user's question about survey data.

User query: {query}
Available columns: {columns}
Dataset shape: {shape}
Previous context: {context}

Determine:
1. Analysis type needed (descriptive/crosstab/correlation/comparison/insight)
2. Which columns are involved
3. Whether questionnaire context is needed (for understanding column meanings)
4. Any filters or grouping to apply
5. If the query is unclear and needs clarification

Return your analysis as JSON:
{{
    "intent": "descriptive|crosstab|correlation|comparison|insight",
    "columns": ["col1", "col2"],
    "needs_context": true|false,
    "filters": {{}},
    "groupby": null,
    "clarification_needed": false,
    "clarification_question": null
}}

Only ask for clarification if the query is genuinely ambiguous. Try to infer intent first."""

COLUMN_MAPPING_PROMPT = """Map this dataset column to the most relevant questionnaire question.

Column information:
- Name: {column_name}
- Data type: {data_type}
- Sample values: {sample_values}
- Unique value count: {unique_count}
- Value distribution: {value_distribution}

Retrieved question contexts from questionnaire:
{question_contexts}

Analyze the column and select the best matching question. Consider:
1. Column name similarity to question text
2. Data type compatibility (numeric for Likert scales, categorical for multiple choice)
3. Value patterns (e.g., 1-5 scale suggests Likert scale question)
4. Semantic meaning

Return JSON:
{{
    "matched_question_id": "Q1" or null,
    "matched_question_text": "Full question text" or null,
    "confidence": 0-100,
    "reasoning": "Brief explanation",
    "question_type": "likert|multiple_choice|yes_no|open_ended|demographic"
}}

If no good match exists (confidence < 30), return null for matched fields."""

INSIGHT_GENERATION_PROMPT = """Generate insights from this statistical analysis.

Analysis type: {analysis_type}
Results: {analysis_results}
Question context: {question_context}

Generate 2-4 key insights that:
1. **Include specific numbers**: percentages, counts, means, correlations, etc.
2. **Highlight patterns**: differences between groups, trends, correlations
3. **Reference actual survey questions**: use real question text when available
4. **Indicate statistical significance**: mention p-values when relevant
5. **Are actionable**: connect findings to implications
6. **Are written for non-technical stakeholders**: clear, simple language

Format each insight as JSON:
{{
    "title": "One-sentence key finding with number",
    "details": "2-3 sentences with specific statistics and context",
    "statistics": {{"key_metric": "value"}},
    "implication": "What this means practically",
    "confidence": "high|medium|low",
    "chart_type": "bar|line|scatter|heatmap"
}}

Return array of insights. Prioritize surprising or actionable findings."""

RECOMMENDATION_PROMPT = """Based on the analysis findings, generate actionable recommendations.

Key findings: {findings}
Data quality issues: {data_quality}
Statistical patterns: {patterns}

Generate 3-5 recommendations that are:
1. **Specific and actionable**: clear next steps
2. **Data-driven**: backed by analysis results
3. **Prioritized**: most impactful first
4. **Realistic**: can be implemented

Format as JSON array:
{{
    "recommendation": "Specific action to take",
    "priority": "high|medium|low",
    "rationale": "Why this matters (with data)",
    "expected_impact": "What will likely improve",
    "category": "action|further_analysis|survey_design|data_quality"
}}

Focus on business/research actions, not just statistical observations."""

RESPONSE_FORMATTING_PROMPT = """Format this analysis response for the user.

Query: {query}
Analysis results: {results}
Insights: {insights}
Charts generated: {charts}

Create a clear, structured response that:
1. Directly answers the user's question
2. Presents key numbers and findings
3. References relevant charts
4. Suggests follow-up questions or analysis

Use markdown formatting:
- **Bold** for key metrics
- Bullet points for lists
- Clear section headers

Keep it concise but informative. End with 2-3 suggested follow-up questions."""