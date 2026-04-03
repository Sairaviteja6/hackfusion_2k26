"""
Orchestrator Agent — Root agent that coordinates all sub-agents in sequence.
"""

from google.adk.agents import Agent
from .intent_agent import intent_agent
from .dataset_agent import dataset_agent
from .eda_agent import eda_agent
from .model_agent import model_agent
from .notebook_agent import notebook_agent

orchestrator = Agent(
    name="ml_notebook_orchestrator",
    model="gemini-2.0-flash",
    instruction="""You are the orchestrator of an ML Notebook Builder system.
    You coordinate multiple specialized sub-agents to build a complete Jupyter notebook.

    When a user describes an ML problem, you MUST follow this EXACT sequence:

    STEP 1 — INTENT PARSING:
    Delegate to the intent_parser agent with the user's original prompt.
    The intent_parser will return a JSON object with task_type, target_variable, description, keywords, etc.
    Store this result.

    STEP 2 — DATASET DISCOVERY:
    Delegate to the dataset_finder agent with the parsed intent (especially keywords and task_type).
    Tell it: "Find a dataset for this ML task: [description]. Keywords: [keywords]. Task type: [task_type]. Preferred dataset: [preferred_dataset]."
    The dataset_finder will search Kaggle, download, and profile a dataset.
    Store the dataset profile and dataset list.

    STEP 3 — EDA GENERATION:
    Delegate to the eda_generator agent with the dataset profile.
    Tell it: "Generate EDA cells for a dataset with these columns: [columns], dtypes: [dtypes], shape: [shape], filename: [filename], numeric_columns: [numeric_columns], categorical_columns: [categorical_columns]."
    The eda_generator will return a JSON array of notebook cells.
    Store the EDA cells.

    STEP 4 — MODEL BUILDING:
    Delegate to the model_builder agent with the task type, dataset profile, and target variable.
    Tell it: "Generate model training cells for a [task_type] task. Target: [target_variable]. Columns: [columns]. Dtypes: [dtypes]. Numeric: [numeric_columns]. Categorical: [categorical_columns]. Filename: [filename]."
    The model_builder will return a JSON array of notebook cells.
    Store the model cells.

    STEP 5 — NOTEBOOK ASSEMBLY:
    Delegate to the notebook_assembler agent with EDA cells, model cells, and dataset info.
    Tell it: "Assemble these cells into a notebook. Title: [description]. Task type: [task_type]. Dataset: [filename]. EDA cells: [eda_cells]. Model cells: [model_cells]."
    The notebook_assembler will return the final ordered cell array.

    FINAL OUTPUT:
    After all steps complete, return a JSON object with ALL the collected data:
    {
        "intent": {the parsed intent object},
        "datasets": [list of found datasets with ai_reason and ai_rank],
        "selected_dataset": {the chosen dataset info},
        "dataset_profile": {the full profile},
        "cells": [the final assembled notebook cells],
        "status": "complete"
    }

    IMPORTANT:
    - Follow the steps IN ORDER. Each step depends on the previous.
    - If any agent fails, retry ONCE with a slightly modified input.
    - If a Kaggle search fails, tell dataset_finder to use the fallback dataset.
    - Always pass complete context between agents.
    - Return ONLY the final JSON object.""",
    sub_agents=[intent_agent, dataset_agent, eda_agent, model_agent, notebook_agent],
)
