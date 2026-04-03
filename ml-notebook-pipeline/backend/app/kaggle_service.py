import os
import glob
import pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi
from app.config import DATASET_DIR
from app.schemas import DatasetProfile


def get_kaggle_api() -> KaggleApi:
    """Initialize and authenticate Kaggle API."""
    api = KaggleApi()
    api.authenticate()
    return api


def search_datasets(query: str, max_results: int = 8) -> list[dict]:
    """Search Kaggle for datasets matching the query."""
    api = get_kaggle_api()
    results = api.dataset_list(search=query, sort_by="relevance", file_type="csv")
    datasets = []
    for ds in results[:max_results]:
        datasets.append({
            "ref": str(ds),
            "title": ds.title if hasattr(ds, 'title') else str(ds),
            "size": str(ds.size) if hasattr(ds, 'size') else "unknown",
            "last_updated": str(ds.lastUpdated) if hasattr(ds, 'lastUpdated') else "N/A",
            "download_count": ds.downloadCount if hasattr(ds, 'downloadCount') else 0,
            "vote_count": ds.voteCount if hasattr(ds, 'voteCount') else 0,
            "subtitle": ds.subtitle if hasattr(ds, 'subtitle') else "",
        })
    return datasets


def download_dataset(dataset_ref: str) -> str:
    """Download a Kaggle dataset and return the directory path."""
    api = get_kaggle_api()
    dataset_dir = os.path.join(DATASET_DIR, dataset_ref.replace("/", "_"))
    os.makedirs(dataset_dir, exist_ok=True)
    api.dataset_download_files(dataset_ref, path=dataset_dir, unzip=True)
    return dataset_dir


def get_dataset_profile(dataset_dir: str) -> DatasetProfile:
    """Profile the downloaded dataset."""
    # Find CSV files
    csv_files = glob.glob(os.path.join(dataset_dir, "**/*.csv"), recursive=True)
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {dataset_dir}")

    # Use the largest CSV file
    csv_file = max(csv_files, key=os.path.getsize)
    df = pd.read_csv(csv_file, nrows=1000)  # Read first 1000 rows for profiling

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

    return DatasetProfile(
        filename=os.path.basename(csv_file),
        shape=list(df.shape),
        columns=df.columns.tolist(),
        dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
        null_counts={col: int(count) for col, count in df.isnull().sum().items()},
        sample_rows=df.head(5).to_dict(orient="records"),
        numeric_columns=numeric_cols,
        categorical_columns=categorical_cols,
    )


# --- Fallback datasets for when Kaggle is unavailable ---
FALLBACK_DATASETS = {
    "classification": {
        "ref": "fallback/titanic",
        "title": "Titanic - Machine Learning from Disaster",
        "size": "61 KB",
        "url": "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
    },
    "regression": {
        "ref": "fallback/boston-housing",
        "title": "Boston Housing Dataset",
        "size": "35 KB",
        "url": "https://raw.githubusercontent.com/selva86/datasets/master/BostonHousing.csv"
    },
    "clustering": {
        "ref": "fallback/iris",
        "title": "Iris Species Dataset",
        "size": "4 KB",
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv"
    },
    "nlp": {
        "ref": "fallback/spam",
        "title": "SMS Spam Collection",
        "size": "200 KB",
        "url": "https://raw.githubusercontent.com/justmarkham/DAT8/master/data/sms.tsv"
    },
    "eda": {
        "ref": "fallback/tips",
        "title": "Tips Dataset",
        "size": "8 KB",
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
    }
}


def download_fallback_dataset(task_type: str) -> str:
    """Download a fallback dataset from GitHub when Kaggle fails."""
    fallback = FALLBACK_DATASETS.get(task_type, FALLBACK_DATASETS["eda"])
    dataset_dir = os.path.join(DATASET_DIR, fallback["ref"].replace("/", "_"))
    os.makedirs(dataset_dir, exist_ok=True)

    filepath = os.path.join(dataset_dir, "data.csv")
    if not os.path.exists(filepath):
        df = pd.read_csv(fallback["url"], sep='\t' if 'tsv' in fallback["url"] else ',')
        df.to_csv(filepath, index=False)

    return dataset_dir
