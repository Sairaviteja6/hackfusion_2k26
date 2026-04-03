import os
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app.schemas import (
    IntentRequest, DatasetSearchRequest, CodeGenRequest,
    DatasetDownloadRequest, ParsedIntent, DatasetProfile
)
from app.claude_service import parse_intent, rank_datasets, generate_notebook_code
from app.kaggle_service import (
    search_datasets, download_dataset, get_dataset_profile,
    download_fallback_dataset, FALLBACK_DATASETS
)
from app.notebook_service import cells_to_notebook, generate_requirements_txt, bundle_notebook_zip

app = FastAPI(title="ML Notebook Builder", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "ok", "service": "ML Notebook Builder API"}


@app.post("/parse-intent")
def api_parse_intent(req: IntentRequest):
    """Parse user prompt into structured ML intent using Claude."""
    try:
        intent = parse_intent(req.prompt)
        return intent.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Intent parsing failed: {str(e)}")


@app.post("/search-datasets")
def api_search_datasets(req: DatasetSearchRequest):
    """Search Kaggle for relevant datasets and AI-rank them."""
    try:
        intent = req.parsed_intent
        query = " ".join(intent.keywords[:3]) if intent.keywords else intent.description
        
        # If user specified a preferred dataset, search for that first
        if intent.preferred_dataset:
            query = intent.preferred_dataset

        try:
            raw_results = search_datasets(query)
        except Exception:
            # Fallback: return a hardcoded dataset for the task type
            fb = FALLBACK_DATASETS.get(intent.task_type, FALLBACK_DATASETS["eda"])
            return {
                "datasets": [{
                    "ref": fb["ref"],
                    "title": fb["title"],
                    "size": fb["size"],
                    "last_updated": "N/A",
                    "download_count": 0,
                    "vote_count": 0,
                    "ai_reason": "Fallback dataset — Kaggle API unavailable",
                    "ai_rank": 1
                }],
                "fallback": True
            }

        if not raw_results:
            raise HTTPException(status_code=404, detail="No datasets found")

        # AI-rank the results
        try:
            ranked = rank_datasets(raw_results, intent)
            return {"datasets": [r.model_dump() for r in ranked], "fallback": False}
        except Exception:
            # If AI ranking fails, return raw results
            return {
                "datasets": [{
                    "ref": d["ref"],
                    "title": d["title"],
                    "size": d["size"],
                    "last_updated": d.get("last_updated", "N/A"),
                    "download_count": d.get("download_count", 0),
                    "vote_count": d.get("vote_count", 0),
                    "ai_reason": "Ranking unavailable",
                    "ai_rank": i + 1
                } for i, d in enumerate(raw_results[:5])],
                "fallback": False
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset search failed: {str(e)}")


@app.post("/download-dataset")
def api_download_dataset(req: DatasetDownloadRequest):
    """Download dataset and return its profile."""
    try:
        if req.dataset_ref.startswith("fallback/"):
            # Use fallback dataset
            task_type = req.dataset_ref.split("/")[1] if "/" in req.dataset_ref else "eda"
            dataset_dir = download_fallback_dataset(task_type)
        else:
            dataset_dir = download_dataset(req.dataset_ref)

        profile = get_dataset_profile(dataset_dir)
        return {
            "profile": profile.model_dump(),
            "dataset_dir": dataset_dir
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset download failed: {str(e)}")


@app.post("/generate-code")
def api_generate_code(req: CodeGenRequest):
    """Generate notebook code cells using Claude."""
    try:
        cells = generate_notebook_code(req.parsed_intent, req.dataset_profile.model_dump(), req.dataset_ref)

        # Build notebook and requirements
        notebook_path = cells_to_notebook(cells)
        requirements_path = generate_requirements_txt(cells)
        zip_path = bundle_notebook_zip(notebook_path, requirements_path)

        return {
            "cells": [c.model_dump() for c in cells],
            "notebook_path": notebook_path,
            "requirements_path": requirements_path,
            "zip_path": zip_path
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}")


@app.get("/download-notebook")
def api_download_notebook(filename: str = "generated_notebook"):
    """Download the generated .ipynb file."""
    from app.config import NOTEBOOK_DIR
    filepath = os.path.join(NOTEBOOK_DIR, f"{filename}.ipynb")
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Notebook not found")
    return FileResponse(filepath, filename=f"{filename}.ipynb", media_type="application/octet-stream")


@app.get("/download-zip")
def api_download_zip(filename: str = "generated_notebook"):
    """Download the bundled zip (notebook + requirements)."""
    from app.config import NOTEBOOK_DIR
    filepath = os.path.join(NOTEBOOK_DIR, f"{filename}.zip")
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Zip file not found")
    return FileResponse(filepath, filename=f"{filename}.zip", media_type="application/zip")
