"""
FastAPI backend for the ADK Multi-Agent ML Notebook Builder.
Exposes /run-pipeline (single-call orchestrated flow) plus download endpoints.
"""

import os
import json
import re
import traceback
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

# Load config first (sets env vars)
from app.config import NOTEBOOK_DIR, GOOGLE_API_KEY

from app.schemas import PipelineRequest, PipelineResponse
from app.notebook_service import cells_to_notebook, generate_requirements_txt, bundle_notebook_zip

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agents.orchestrator import orchestrator

app = FastAPI(title="ML Notebook Builder — ADK", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ADK Session & Runner
session_service = InMemorySessionService()
runner = Runner(
    agent=orchestrator,
    app_name="ml_notebook_builder",
    session_service=session_service,
)


def extract_json_from_text(text: str) -> dict | list | None:
    """Extract JSON from text that may contain markdown code blocks or other formatting."""
    # Try direct parse first
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass

    # Try to extract from markdown code blocks
    code_block_patterns = [
        r'```json\s*\n?(.*?)\n?\s*```',
        r'```\s*\n?(.*?)\n?\s*```',
    ]
    for pattern in code_block_patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            try:
                return json.loads(match.strip())
            except json.JSONDecodeError:
                continue

    # Try to find JSON object or array in the text
    # Look for outermost { } or [ ]
    for start_char, end_char in [('{', '}'), ('[', ']')]:
        start = text.find(start_char)
        if start == -1:
            continue
        depth = 0
        for i in range(start, len(text)):
            if text[i] == start_char:
                depth += 1
            elif text[i] == end_char:
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        break

    return None


@app.get("/")
def health():
    return {"status": "ok", "service": "ML Notebook Builder — ADK Multi-Agent", "version": "2.0.0"}


@app.post("/run-pipeline")
async def run_pipeline(req: PipelineRequest):
    """Run the complete ML notebook pipeline via ADK multi-agent orchestration."""
    try:
        # Create a new session for this pipeline run
        session = await session_service.create_session(
            app_name="ml_notebook_builder",
            user_id="user",
        )

        # Send the user's prompt to the orchestrator
        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=req.prompt)]
        )

        final_response_text = None
        all_events = []

        # Run the agent pipeline
        async for event in runner.run_async(
            user_id="user",
            session_id=session.id,
            new_message=content,
        ):
            all_events.append(event)
            if event.is_final_response():
                if event.content and event.content.parts:
                    final_response_text = event.content.parts[0].text

        if not final_response_text:
            raise HTTPException(
                status_code=500,
                detail="No response from the ML pipeline agents."
            )

        # Parse the orchestrator's response
        parsed_result = extract_json_from_text(final_response_text)

        if parsed_result is None:
            # If we can't parse JSON, return the raw text with an error indicator
            return JSONResponse(content={
                "status": "partial",
                "raw_response": final_response_text[:5000],
                "error": "Could not parse structured response from agents. The raw response is included.",
                "cells": [],
                "intent": None,
                "datasets": [],
                "selected_dataset": None,
                "dataset_profile": None,
                "notebook_path": "",
                "zip_path": "",
            })

        # Extract data from the parsed result
        cells = []
        intent = None
        datasets = []
        selected_dataset = None
        dataset_profile = None

        if isinstance(parsed_result, dict):
            cells = parsed_result.get("cells", [])
            intent = parsed_result.get("intent")
            datasets = parsed_result.get("datasets", [])
            selected_dataset = parsed_result.get("selected_dataset")
            dataset_profile = parsed_result.get("dataset_profile")
        elif isinstance(parsed_result, list):
            # If the result is just an array of cells
            cells = parsed_result

        # Build the notebook if we have cells
        notebook_path = ""
        zip_path = ""
        if cells:
            notebook_path = cells_to_notebook(cells)
            req_path = generate_requirements_txt(cells)
            zip_path = bundle_notebook_zip(notebook_path, req_path)

        return JSONResponse(content={
            "status": "complete",
            "intent": intent,
            "datasets": datasets,
            "selected_dataset": selected_dataset,
            "dataset_profile": dataset_profile,
            "cells": cells,
            "notebook_path": notebook_path,
            "zip_path": zip_path,
        })

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")


@app.get("/download-notebook")
def download_notebook(filename: str = "generated_notebook"):
    """Download the generated .ipynb file."""
    filepath = os.path.join(NOTEBOOK_DIR, f"{filename}.ipynb")
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Notebook not found")
    return FileResponse(filepath, filename=f"{filename}.ipynb", media_type="application/octet-stream")


@app.get("/download-zip")
def download_zip(filename: str = "generated_notebook"):
    """Download the bundled zip (notebook + requirements)."""
    filepath = os.path.join(NOTEBOOK_DIR, f"{filename}.zip")
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Zip file not found")
    return FileResponse(filepath, filename=f"{filename}.zip", media_type="application/zip")
