"""
Shared tools for ADK agents — Kaggle search, download, dataset profiling.
These are plain Python functions that agents can invoke via FunctionTool.
"""

import os
import glob
import pandas
from google.adk.tools import FunctionTool


def kaggle_search(query: str, max_results: int = 8) -> list[dict]:
    """Search Kaggle for datasets matching the query.
    Returns list of dicts with keys: ref, title, size, last_updated, download_count, vote_count, subtitle.
    """
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        results = api.dataset_list(search=query, sort_by="relevance", file_type="csv")
        datasets = []
        for ds in results[:max_results]:
            datasets.append({
                "ref": str(ds),
                "title": ds.title if hasattr(ds, "title") else str(ds),
                "size": str(ds.size) if hasattr(ds, "size") else "unknown",
                "last_updated": str(ds.lastUpdated) if hasattr(ds, "lastUpdated") else "N/A",
                "download_count": ds.downloadCount if hasattr(ds, "downloadCount") else 0,
                "vote_count": ds.voteCount if hasattr(ds, "voteCount") else 0,
                "subtitle": ds.subtitle if hasattr(ds, "subtitle") else "",
            })
        return datasets
    except Exception as e:
        return [{"error": str(e), "message": "Kaggle search failed. Try a different query or use a fallback dataset."}]


def kaggle_download(dataset_ref: str) -> dict:
    """Download a Kaggle dataset by its reference (e.g. 'owner/dataset-name').
    Returns dict with dataset_dir path and list of files.
    """
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        dataset_dir = os.path.join(os.path.dirname(__file__), "..", "..", "datasets", dataset_ref.replace("/", "_"))
        os.makedirs(dataset_dir, exist_ok=True)
        api.dataset_download_files(dataset_ref, path=dataset_dir, unzip=True)
        files = os.listdir(dataset_dir)
        return {"dataset_dir": dataset_dir, "files": files, "status": "success"}
    except Exception as e:
        return {"error": str(e), "status": "failed"}


def profile_dataset(dataset_dir: str) -> dict:
    """Profile a downloaded dataset CSV.
    Returns dict with filename, shape, columns, dtypes, null_counts, sample_rows,
    numeric_columns, and categorical_columns.
    """
    try:
        csv_files = glob.glob(os.path.join(dataset_dir, "**/*.csv"), recursive=True)
        if not csv_files:
            return {"error": f"No CSV files found in {dataset_dir}"}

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
    except Exception as e:
        return {"error": str(e)}


def download_fallback_dataset(task_type: str) -> dict:
    """Download a fallback dataset from GitHub when Kaggle is unavailable.
    Supported task_types: classification, regression, clustering, nlp, eda.
    Returns dict with dataset_dir and files.
    """
    FALLBACK_DATASETS = {
        "classification": {
            "ref": "fallback/titanic",
            "title": "Titanic - Machine Learning from Disaster",
            "url": "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
        },
        "regression": {
            "ref": "fallback/boston-housing",
            "title": "Boston Housing Dataset",
            "url": "https://raw.githubusercontent.com/selva86/datasets/master/BostonHousing.csv"
        },
        "clustering": {
            "ref": "fallback/iris",
            "title": "Iris Species Dataset",
            "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv"
        },
        "nlp": {
            "ref": "fallback/spam",
            "title": "SMS Spam Collection",
            "url": "https://raw.githubusercontent.com/justmarkham/DAT8/master/data/sms.tsv"
        },
        "eda": {
            "ref": "fallback/tips",
            "title": "Tips Dataset",
            "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
        },
        "time_series": {
            "ref": "fallback/airline",
            "title": "Airline Passengers",
            "url": "https://raw.githubusercontent.com/jbrownlee/Datasets/master/airline-passengers.csv"
        }
    }
    try:
        fallback = FALLBACK_DATASETS.get(task_type, FALLBACK_DATASETS["eda"])
        dataset_dir = os.path.join(os.path.dirname(__file__), "..", "..", "datasets", fallback["ref"].replace("/", "_"))
        os.makedirs(dataset_dir, exist_ok=True)

        filepath = os.path.join(dataset_dir, "data.csv")
        if not os.path.exists(filepath):
            sep = "\t" if "tsv" in fallback["url"] else ","
            df = pandas.read_csv(fallback["url"], sep=sep)
            df.to_csv(filepath, index=False)

        files = os.listdir(dataset_dir)
        return {"dataset_dir": dataset_dir, "files": files, "status": "success", "title": fallback["title"]}
    except Exception as e:
        return {"error": str(e), "status": "failed"}


# Register as ADK FunctionTools
search_tool = FunctionTool(kaggle_search)
download_tool = FunctionTool(kaggle_download)
profile_tool = FunctionTool(profile_dataset)
fallback_download_tool = FunctionTool(download_fallback_dataset)
