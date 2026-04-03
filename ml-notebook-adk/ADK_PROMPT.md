# 🤖 Multi-Agent ML Notebook Builder — Google ADK Implementation Prompt

> **Copy this entire prompt into a new conversation to build the ADK multi-agent version.**

---

## 🎯 Project Goal

Build an **AI-powered ML Notebook Builder** using **Google's Agent Development Kit (ADK)** with a **multi-agent architecture**. Each agent specializes in one part of the ML workflow. The system takes a natural language description of an ML problem and produces a complete, runnable Jupyter notebook.

## 📁 Project Structure

Create everything inside `c:\Users\sindh\OneDrive\Desktop\hackfusion_2k26\ml-notebook-adk\`:

```
ml-notebook-adk/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app exposing /run-pipeline endpoint
│   │   ├── config.py            # Load GOOGLE_API_KEY, KAGGLE_USERNAME, KAGGLE_KEY from .env
│   │   ├── schemas.py           # Pydantic models (same as pipeline version)
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py  # Root agent — routes to sub-agents
│   │   │   ├── intent_agent.py  # Parses user prompt → structured ML intent
│   │   │   ├── dataset_agent.py # Searches Kaggle, ranks datasets, downloads, profiles
│   │   │   ├── eda_agent.py     # Generates EDA cells (visualizations, stats)
│   │   │   ├── model_agent.py   # Generates model training + evaluation cells
│   │   │   ├── notebook_agent.py# Assembles cells → .ipynb, generates requirements.txt
│   │   │   └── tools.py         # Shared tools: kaggle_search, kaggle_download, run_python, etc.
│   │   └── notebook_service.py  # cells_to_notebook(), generate_requirements(), bundle_zip()
│   ├── .env.example
│   ├── requirements.txt
│   └── Procfile
├── frontend/                    # React+Vite (same UI as pipeline version — copy from ml-notebook-pipeline/frontend)
└── README.md
```

## 🏗️ Agent Architecture

```
User Prompt
    │
    ▼
┌──────────────────────────────────────────────────┐
│            ORCHESTRATOR AGENT (Root)              │
│  - Receives user prompt                           │
│  - Routes to sub-agents in sequence               │
│  - Manages state between agents                   │
│  - Handles retries and fallbacks                  │
└─────┬──────┬──────┬──────┬──────┬────────────────┘
      │      │      │      │      │
      ▼      │      │      │      │
┌───────────┐│      │      │      │
│  INTENT   ││      │      │      │
│  AGENT    ││      │      │      │
│           ││      │      │      │
│ Parse NL  ││      │      │      │
│ prompt →  ││      │      │      │
│ structured││      │      │      │
│ intent    ││      │      │      │
└───────────┘│      │      │      │
             ▼      │      │      │
      ┌───────────┐ │      │      │
      │  DATASET  │ │      │      │
      │  AGENT    │ │      │      │
      │           │ │      │      │
      │ Search    │ │      │      │
      │ Kaggle,   │ │      │      │
      │ rank,     │ │      │      │
      │ download, │ │      │      │
      │ profile   │ │      │      │
      └───────────┘ │      │      │
                    ▼      │      │
             ┌───────────┐ │      │
             │  EDA      │ │      │
             │  AGENT    │ │      │
             │           │ │      │
             │ Generate  │ │      │
             │ EDA cells:│ │      │
             │ stats,    │ │      │
             │ plots,    │ │      │
             │ corr      │ │      │
             └───────────┘ │      │
                           ▼      │
                    ┌───────────┐  │
                    │  MODEL    │  │
                    │  AGENT    │  │
                    │           │  │
                    │ Task-     │  │
                    │ specific: │  │
                    │ RF, KMeans│  │
                    │ TF-IDF...│  │
                    └───────────┘  │
                                  ▼
                           ┌───────────┐
                           │ NOTEBOOK  │
                           │ AGENT     │
                           │           │
                           │ Assemble  │
                           │ .ipynb +  │
                           │ req.txt + │
                           │ zip       │
                           └───────────┘
```

## 📦 Step-by-Step Implementation

### Step 1: Install Dependencies

```bash
pip install google-adk fastapi uvicorn python-dotenv kaggle pandas nbformat pydantic aiofiles
```

`requirements.txt`:
```
google-adk>=0.3.0
google-genai>=1.0.0
fastapi==0.115.0
uvicorn==0.30.6
python-dotenv==1.0.1
kaggle==1.6.17
pandas==2.2.3
nbformat==5.10.4
python-multipart==0.0.12
pydantic==2.9.2
aiofiles==24.1.0
```

### Step 2: Set Up `.env`

```env
GOOGLE_API_KEY=your_google_api_key
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
```

### Step 3: Define Shared Tools (`agents/tools.py`)

Create Python functions that agents can call as tools:

```python
from google.adk.tools import FunctionTool
import kaggle, pandas, os, glob

def kaggle_search(query: str, max_results: int = 8) -> list[dict]:
    """Search Kaggle for datasets. Returns list of {ref, title, size, subtitle}."""
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    results = api.dataset_list(search=query, sort_by="relevance", file_type="csv")
    return [{"ref": str(ds), "title": ds.title, "size": str(ds.size)} for ds in results[:max_results]]

def kaggle_download(dataset_ref: str) -> str:
    """Download a Kaggle dataset. Returns the directory path."""
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    dir = os.path.join("datasets", dataset_ref.replace("/", "_"))
    os.makedirs(dir, exist_ok=True)
    api.dataset_download_files(dataset_ref, path=dir, unzip=True)
    return dir

def profile_dataset(dataset_dir: str) -> dict:
    """Profile a downloaded dataset CSV. Returns {filename, shape, columns, dtypes, null_counts, sample_rows}."""
    csv_files = glob.glob(os.path.join(dataset_dir, "**/*.csv"), recursive=True)
    csv = max(csv_files, key=os.path.getsize)
    df = pandas.read_csv(csv, nrows=1000)
    return {
        "filename": os.path.basename(csv),
        "shape": list(df.shape),
        "columns": df.columns.tolist(),
        "dtypes": {c: str(d) for c, d in df.dtypes.items()},
        "null_counts": {c: int(n) for c, n in df.isnull().sum().items()},
        "sample_rows": df.head(5).to_dict("records"),
        "numeric_columns": df.select_dtypes(include=["number"]).columns.tolist(),
        "categorical_columns": df.select_dtypes(include=["object"]).columns.tolist(),
    }

# Register as ADK tools
search_tool = FunctionTool(kaggle_search)
download_tool = FunctionTool(kaggle_download)
profile_tool = FunctionTool(profile_dataset)
```

### Step 4: Build Each Agent (`agents/*.py`)

Each agent is defined using `google.adk.agents.Agent`. Example:

#### `intent_agent.py`
```python
from google.adk.agents import Agent

intent_agent = Agent(
    name="intent_parser",
    model="gemini-2.0-flash",
    instruction="""You are an ML intent parser. Given a user's natural language description of an ML problem, extract:
    - task_type: one of classification, regression, clustering, nlp, time_series, eda
    - target_variable: the column to predict (null if N/A)
    - description: one sentence summary
    - keywords: 3-5 Kaggle search keywords
    - preferred_dataset: name if mentioned, else null
    - evaluation_metrics: appropriate metrics list
    
    Return as structured JSON.""",
)
```

#### `dataset_agent.py`
```python
from google.adk.agents import Agent
from .tools import search_tool, download_tool, profile_tool

dataset_agent = Agent(
    name="dataset_finder",
    model="gemini-2.0-flash",
    instruction="""You are a dataset expert. Given the parsed ML intent:
    1. Use the kaggle_search tool to find relevant datasets
    2. Rank the top 5 results by relevance to the task
    3. When the user selects one, use kaggle_download to get it
    4. Use profile_dataset to extract metadata
    Return the dataset profile.""",
    tools=[search_tool, download_tool, profile_tool],
)
```

#### `eda_agent.py`
```python
from google.adk.agents import Agent

eda_agent = Agent(
    name="eda_generator",
    model="gemini-2.0-flash",
    instruction="""You are an EDA expert. Given a dataset profile (columns, dtypes, sample rows):
    Generate notebook cells for Exploratory Data Analysis:
    1. Import cell (pandas, matplotlib, seaborn, numpy)
    2. Data loading cell
    3. df.info() and df.describe()
    4. Distribution plots for numeric columns
    5. Correlation heatmap
    6. Missing value analysis
    7. Box plots for outlier detection
    
    Return cells as JSON array: [{"cell_type": "code"|"markdown", "source": "..."}]""",
)
```

#### `model_agent.py`
```python
from google.adk.agents import Agent

model_agent = Agent(
    name="model_builder",
    model="gemini-2.0-flash",
    instruction="""You are an ML model building expert. Given:
    - Task type (classification/regression/clustering/nlp/time_series)
    - Dataset profile
    - Target variable
    
    Generate notebook cells for:
    1. Data preprocessing (nulls, encoding, scaling)
    2. Train/test split
    3. Model training with appropriate algorithms:
       - Classification: RandomForest, LogisticRegression, XGBoost
       - Regression: RandomForest, LinearRegression, GradientBoosting
       - Clustering: KMeans (with elbow method), DBSCAN, PCA
       - NLP: TF-IDF + NaiveBayes/LogisticRegression, WordCloud
       - Time Series: ARIMA, decomposition, ACF/PACF
    4. Evaluation with appropriate metrics
    5. Visualizations (confusion matrix, ROC, residuals, etc.)
    6. Summary markdown cell
    
    Return cells as JSON array: [{"cell_type": "code"|"markdown", "source": "..."}]""",
)
```

#### `notebook_agent.py`
```python
from google.adk.agents import Agent

notebook_agent = Agent(
    name="notebook_assembler",
    model="gemini-2.0-flash",
    instruction="""You are a notebook assembly expert. Given:
    - EDA cells from the EDA agent
    - Model cells from the Model agent
    - Dataset info
    
    1. Add a title markdown cell at the top
    2. Merge EDA cells and Model cells in logical order
    3. Add a conclusion markdown cell at the end
    4. Return the final ordered cell array
    
    Return cells as JSON array: [{"cell_type": "code"|"markdown", "source": "..."}]""",
)
```

#### `orchestrator.py` (Root Agent)
```python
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
    
    When a user describes an ML problem:
    1. Delegate to intent_parser to understand the request
    2. Delegate to dataset_finder to find and download the best dataset
    3. Delegate to eda_generator to create EDA cells
    4. Delegate to model_builder to create model training cells
    5. Delegate to notebook_assembler to merge everything into a final notebook
    
    Pass relevant context between agents. If any agent fails, retry once.
    Return the final assembled notebook cells.""",
    sub_agents=[intent_agent, dataset_agent, eda_agent, model_agent, notebook_agent],
)
```

### Step 5: FastAPI Integration (`main.py`)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from app.agents.orchestrator import orchestrator
from app.notebook_service import cells_to_notebook, generate_requirements_txt, bundle_notebook_zip

app = FastAPI(title="ML Notebook Builder — ADK")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

session_service = InMemorySessionService()
runner = Runner(agent=orchestrator, app_name="ml_notebook_builder", session_service=session_service)

@app.post("/run-pipeline")
async def run_pipeline(prompt: str):
    session = await session_service.create_session(app_name="ml_notebook_builder", user_id="user")
    content = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    
    final_response = None
    async for event in runner.run_async(user_id="user", session_id=session.id, new_message=content):
        if event.is_final_response():
            final_response = event.content.parts[0].text
    
    # Parse cells from final response, build notebook
    import json
    cells = json.loads(final_response)
    notebook_path = cells_to_notebook(cells)
    req_path = generate_requirements_txt(cells)
    zip_path = bundle_notebook_zip(notebook_path, req_path)
    
    return {"cells": cells, "zip_path": zip_path}
```

### Step 6: Frontend

**Copy the frontend from `ml-notebook-pipeline/frontend/`** — it's the same React UI. Just update the API calls in `store.js` to hit the ADK backend's `/run-pipeline` endpoint instead of the individual pipeline endpoints. The ADK version runs the entire flow in one API call instead of step-by-step.

### Step 7: Run Locally

```bash
# Terminal 1 — Backend
cd ml-notebook-adk/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001

# Terminal 2 — Frontend
cd ml-notebook-adk/frontend
npm install && npm run dev
```

## 🔑 Key Differences from Pipeline Version

| Aspect | Pipeline | ADK Multi-Agent |
|--------|----------|-----------------|
| Architecture | Linear API chain | Agent delegation tree |
| LLM | Claude (Anthropic) | Gemini (Google) |
| Flow | 5 separate API calls | 1 orchestrated pipeline |
| Error handling | Per-endpoint | Agent-level retry |
| Extensibility | Add endpoint | Add sub-agent |
| State | Zustand (frontend) | ADK SessionService + Zustand |

## ⚡ ADK-Specific Features to Leverage

1. **`sub_agents`** — Natural agent composition, orchestrator delegates automatically
2. **`FunctionTool`** — Wrap Python functions as agent-callable tools (Kaggle search, download, etc.)
3. **`InMemorySessionService`** — Maintains conversation state across agent hops
4. **`Runner.run_async`** — Streaming execution with intermediate events
5. **`before_agent_callback` / `after_agent_callback`** — Add logging, progress tracking between agents

## 🏁 End Goal

A user types: *"Predict Titanic survival using classification"*

The orchestrator:
1. **Intent Agent** → `{task_type: "classification", target: "Survived", keywords: ["titanic", "survival"]}`
2. **Dataset Agent** → Downloads Titanic CSV, profiles it (891 rows × 12 columns)
3. **EDA Agent** → 6 cells: imports, load, describe, distributions, correlation, missing values
4. **Model Agent** → 8 cells: preprocessing, split, RandomForest, LogisticRegression, confusion matrix, ROC, metrics
5. **Notebook Agent** → Merges into 16-cell notebook with title + conclusion

Output: A downloadable `.ipynb` + `requirements.txt` zip.
