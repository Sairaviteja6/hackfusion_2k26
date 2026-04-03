import json
import re
from anthropic import Anthropic
from app.config import ANTHROPIC_API_KEY
from app.schemas import ParsedIntent, GeneratedCode, DatasetResult

client = Anthropic(api_key=ANTHROPIC_API_KEY)


def parse_intent(user_prompt: str) -> ParsedIntent:
    """Send user prompt to Claude and get structured ML intent."""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"""Analyze this ML/data science request and return a JSON object with these exact fields:
- task_type: one of "classification", "regression", "clustering", "nlp", "time_series", "eda"
- target_variable: the column to predict (null if not applicable)
- description: one-sentence summary of what the user wants
- keywords: list of 3-5 search keywords for finding a relevant dataset on Kaggle
- preferred_dataset: dataset name if user mentioned one, else null
- evaluation_metrics: list of appropriate metrics for this task type

User request: "{user_prompt}"

Return ONLY valid JSON, no markdown fences, no extra text."""
        }]
    )
    raw = response.content[0].text
    parsed = _safe_json_parse(raw)
    return ParsedIntent(**parsed)


def rank_datasets(datasets: list[dict], intent: ParsedIntent) -> list[DatasetResult]:
    """AI-rank datasets using Claude for relevance to the user's intent."""
    dataset_summaries = json.dumps([{
        "ref": d.get("ref", ""),
        "title": d.get("title", ""),
        "size": str(d.get("totalBytes", d.get("size", "unknown"))),
        "subtitle": d.get("subtitle", "")
    } for d in datasets[:8]], indent=2)

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[{
            "role": "user",
            "content": f"""You are a data science expert. Given these Kaggle datasets and the user's ML intent, rank the top 5 most relevant datasets.

User intent: {intent.description}
Task type: {intent.task_type}
Target variable: {intent.target_variable}

Available datasets:
{dataset_summaries}

Return a JSON array of the top 5, each with:
- ref: the dataset reference
- title: dataset title
- size: dataset size
- last_updated: "N/A"
- ai_reason: one sentence explaining why this dataset is good for the task
- ai_rank: rank from 1-5

Return ONLY valid JSON array, no markdown fences."""
        }]
    )
    raw = response.content[0].text
    parsed = _safe_json_parse(raw)
    if isinstance(parsed, list):
        return [DatasetResult(**d) for d in parsed]
    return []


def generate_notebook_code(intent: ParsedIntent, profile: dict, dataset_ref: str) -> list[GeneratedCode]:
    """Generate ML notebook cells using Claude."""
    prompt = build_code_gen_prompt(intent, profile, dataset_ref)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8192,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = response.content[0].text
    parsed = _safe_json_parse(raw)
    if isinstance(parsed, list):
        return [GeneratedCode(**cell) for cell in parsed]
    return []


def build_code_gen_prompt(intent: ParsedIntent, profile: dict, dataset_ref: str) -> str:
    """Build the code generation prompt with task-specific model logic."""
    task_guidance = _get_task_guidance(intent.task_type)

    return f"""You are an expert data scientist. Generate a complete Jupyter notebook as a JSON array of cells.

## User's Goal
{intent.description}

## Task Type
{intent.task_type}

## Dataset Info
- Dataset: {dataset_ref}
- Shape: {profile.get('shape', 'unknown')}
- Columns: {json.dumps(profile.get('columns', []))}
- Data Types: {json.dumps(profile.get('dtypes', {{}}))}
- Null Counts: {json.dumps(profile.get('null_counts', {{}}))}
- Numeric Columns: {json.dumps(profile.get('numeric_columns', []))}
- Categorical Columns: {json.dumps(profile.get('categorical_columns', []))}
- Sample Rows: {json.dumps(profile.get('sample_rows', [])[:3])}

## Task-Specific Guidance
{task_guidance}

## Target Variable
{intent.target_variable or 'Not specified — infer from context'}

## Evaluation Metrics
{json.dumps(intent.evaluation_metrics)}

## Requirements
1. First cell: markdown title and description
2. Import cell: all necessary libraries
3. Data loading cell: load the CSV from the dataset directory
4. EDA cells: at least 3 visualizations using matplotlib/seaborn
5. Data preprocessing: handle nulls, encode categoricals, scale features
6. Model training: use the appropriate model(s) for the task type
7. Evaluation: compute metrics and show results
8. Final markdown cell: summary of findings

Each cell must be a JSON object with:
- "cell_type": "code" or "markdown"
- "source": the cell content as a string

Return ONLY a valid JSON array of cells. No markdown fences."""


def _get_task_guidance(task_type: str) -> str:
    """Return task-specific ML model recommendations."""
    guidance = {
        "classification": """Use these models:
- RandomForestClassifier as baseline
- LogisticRegression for comparison
- XGBClassifier if dataset is large
- Show confusion matrix, classification report, ROC curve
- Use train_test_split with stratify parameter""",
        "regression": """Use these models:
- RandomForestRegressor as baseline
- LinearRegression for comparison
- GradientBoostingRegressor for better performance
- Show R2 score, MAE, RMSE, residual plots
- Use train_test_split""",
        "clustering": """Use these models:
- KMeans with elbow method to find optimal k
- DBSCAN as alternative
- PCA for dimensionality reduction and visualization
- Show silhouette scores, cluster plots
- Standardize features first""",
        "nlp": """Use these approaches:
- TF-IDF vectorization for text features
- Naive Bayes or LogisticRegression for text classification
- WordCloud for visualization
- NLTK for tokenization and stopwords
- Show accuracy, precision, recall""",
        "time_series": """Use these approaches:
- Plot time series trends and seasonality
- Use statsmodels for decomposition
- ARIMA or Prophet for forecasting
- Show ACF/PACF plots
- Evaluate with MAE, RMSE""",
        "eda": """Focus on:
- Comprehensive statistical summary
- Distribution plots for all numeric columns
- Correlation heatmap
- Box plots for outlier detection
- Pairplots for feature relationships
- Missing value analysis"""
    }
    return guidance.get(task_type, guidance["eda"])


def _safe_json_parse(text: str) -> dict | list:
    """Robust JSON parser with fallback strategies."""
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Try finding first { or [
    for i, char in enumerate(text):
        if char in '{[':
            # Find matching closing bracket
            bracket = '}' if char == '{' else ']'
            depth = 0
            for j in range(i, len(text)):
                if text[j] == char:
                    depth += 1
                elif text[j] == bracket:
                    depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[i:j + 1])
                    except json.JSONDecodeError:
                        break
            break

    # Last resort: try to fix common issues
    cleaned = text.strip()
    cleaned = re.sub(r',\s*([}\]])', r'\1', cleaned)  # Remove trailing commas
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        raise ValueError(f"Could not parse JSON from Claude response: {text[:200]}...")
