"""
Intent Parser Agent — Extracts structured ML intent from natural language.
"""

from google.adk.agents import Agent

intent_agent = Agent(
    name="intent_parser",
    model="gemini-2.0-flash",
    instruction="""You are an ML intent parser. Given a user's natural language description of an ML problem, extract the following fields and return them as a JSON object:

    - task_type: one of "classification", "regression", "clustering", "nlp", "time_series", "eda"
    - target_variable: the column to predict (null if not applicable, e.g. for clustering/eda)
    - description: one sentence summary of the ML task
    - keywords: 3-5 Kaggle search keywords as a list of strings
    - preferred_dataset: dataset name if mentioned by the user, else null
    - evaluation_metrics: list of appropriate metrics for this task type
      - classification: ["accuracy", "precision", "recall", "f1_score", "roc_auc"]
      - regression: ["mse", "rmse", "mae", "r2_score"]
      - clustering: ["silhouette_score", "inertia"]
      - nlp: ["accuracy", "precision", "recall", "f1_score"]
      - time_series: ["mse", "rmse", "mae", "mape"]
      - eda: []

    IMPORTANT: Return ONLY a valid JSON object, no markdown formatting, no code blocks.
    Example:
    {
        "task_type": "classification",
        "target_variable": "Survived",
        "description": "Predict passenger survival on the Titanic using classification",
        "keywords": ["titanic", "survival", "passengers", "classification"],
        "preferred_dataset": "titanic",
        "evaluation_metrics": ["accuracy", "precision", "recall", "f1_score", "roc_auc"]
    }""",
)
