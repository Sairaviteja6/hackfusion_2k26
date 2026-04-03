from pydantic import BaseModel, Field
from typing import Optional


class ParsedIntent(BaseModel):
    task_type: str = Field(description="ML task type: classification, regression, clustering, nlp, time_series, eda")
    target_variable: Optional[str] = Field(default=None, description="Target column to predict")
    description: str = Field(description="Natural language summary of what the user wants")
    keywords: list[str] = Field(default_factory=list, description="Search keywords for dataset discovery")
    preferred_dataset: Optional[str] = Field(default=None, description="User-specified dataset name if any")
    evaluation_metrics: list[str] = Field(default_factory=list, description="Suggested evaluation metrics")


class DatasetResult(BaseModel):
    ref: str = Field(description="Kaggle dataset reference (owner/dataset-name)")
    title: str
    size: str
    last_updated: str = "N/A"
    download_count: int = 0
    vote_count: int = 0
    ai_reason: Optional[str] = Field(default=None, description="AI-generated relevance explanation")
    ai_rank: Optional[int] = Field(default=None, description="AI-assigned rank 1-5")


class GeneratedCode(BaseModel):
    cell_type: str = Field(description="'code' or 'markdown'")
    source: str = Field(description="Cell content")


class DatasetProfile(BaseModel):
    filename: str
    shape: list[int]
    columns: list[str]
    dtypes: dict[str, str]
    null_counts: dict[str, int]
    sample_rows: list[dict]
    numeric_columns: list[str]
    categorical_columns: list[str]


class PipelineRequest(BaseModel):
    prompt: str


class PipelineResponse(BaseModel):
    intent: Optional[ParsedIntent] = None
    datasets: list[DatasetResult] = []
    selected_dataset: Optional[DatasetResult] = None
    dataset_profile: Optional[DatasetProfile] = None
    cells: list[GeneratedCode] = []
    notebook_path: str = ""
    zip_path: str = ""
    status: str = "pending"
    current_step: str = ""
    error: Optional[str] = None
