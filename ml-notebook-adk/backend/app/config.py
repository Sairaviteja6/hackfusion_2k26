import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME")
KAGGLE_KEY = os.getenv("KAGGLE_KEY")

# Set Kaggle credentials as env vars (Kaggle API reads from env)
os.environ["KAGGLE_USERNAME"] = KAGGLE_USERNAME or ""
os.environ["KAGGLE_KEY"] = KAGGLE_KEY or ""

# Set Google API key for ADK
if GOOGLE_API_KEY:
    os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

DATASET_DIR = os.path.join(os.path.dirname(__file__), "..", "datasets")
NOTEBOOK_DIR = os.path.join(os.path.dirname(__file__), "..", "notebooks")

os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(NOTEBOOK_DIR, exist_ok=True)
