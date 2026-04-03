# 🤖 ML Notebook Builder — ADK Multi-Agent

An AI-powered ML Notebook Builder using **Google's Agent Development Kit (ADK)** with a **multi-agent architecture**. Each agent specializes in one part of the ML workflow. The system takes a natural language description of an ML problem and produces a complete, runnable Jupyter notebook.

## 🏗️ Architecture

```
User Prompt → Orchestrator Agent
                  ├─ Intent Parser Agent    → Structured ML intent
                  ├─ Dataset Finder Agent   → Kaggle search + download + profile
                  ├─ EDA Generator Agent    → EDA notebook cells
                  ├─ Model Builder Agent    → Model training cells
                  └─ Notebook Assembler     → Final .ipynb + requirements.txt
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

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Google API Key (Gemini)
- Kaggle API credentials

### 1. Setup Backend

```bash
cd backend
cp .env.example .env
# Edit .env with your API keys
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### 2. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. Open in Browser
Navigate to `http://localhost:5173`

## 📁 Project Structure

```
ml-notebook-adk/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app with /run-pipeline endpoint
│   │   ├── config.py            # Environment config
│   │   ├── schemas.py           # Pydantic models
│   │   ├── notebook_service.py  # .ipynb assembly & zip bundling
│   │   └── agents/
│   │       ├── __init__.py
│   │       ├── orchestrator.py  # Root agent — routes to sub-agents
│   │       ├── intent_agent.py  # Parses prompt → structured intent
│   │       ├── dataset_agent.py # Kaggle search, download, profile
│   │       ├── eda_agent.py     # EDA cell generation
│   │       ├── model_agent.py   # Model training cells
│   │       ├── notebook_agent.py# Final notebook assembly
│   │       └── tools.py         # Shared ADK tools
│   ├── .env.example
│   ├── requirements.txt
│   └── Procfile
├── frontend/                    # React + Vite UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── store.js             # Zustand (single pipeline call)
│   │   ├── index.css
│   │   └── components/
│   │       ├── PromptInput.jsx
│   │       ├── ProcessingView.jsx
│   │       ├── ResultsView.jsx
│   │       ├── IntentCard.jsx
│   │       ├── DatasetCards.jsx
│   │       ├── DataPreview.jsx
│   │       ├── CodeViewer.jsx
│   │       └── ErrorBanner.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 🎯 Example Usage

Type: *"Predict Titanic survival using classification"*

The orchestrator will:
1. **Intent Agent** → `{task_type: "classification", target: "Survived", keywords: ["titanic", "survival"]}`
2. **Dataset Agent** → Downloads Titanic CSV, profiles it (891 rows × 12 columns)
3. **EDA Agent** → 6+ cells: imports, load, describe, distributions, correlation, missing values
4. **Model Agent** → 8+ cells: preprocessing, split, RandomForest, LogisticRegression, confusion matrix, ROC
5. **Notebook Agent** → Merges into 16+ cell notebook with title + conclusion

Output: A downloadable `.ipynb` + `requirements.txt` zip.
