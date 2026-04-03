"""
Dataset Finder Agent — Searches Kaggle, ranks datasets, downloads, and profiles.
"""

from google.adk.agents import Agent
from .tools import search_tool, download_tool, profile_tool, fallback_download_tool

dataset_agent = Agent(
    name="dataset_finder",
    model="gemini-2.0-flash",
    instruction="""You are a dataset expert for ML projects. Given the parsed ML intent (task_type, keywords, preferred_dataset), your job is to find the best dataset.

    Follow these steps:
    1. Use the kaggle_search tool with relevant keywords to find datasets.
       - If a preferred_dataset is specified, search for that first.
       - Otherwise, combine 2-3 of the most relevant keywords for the search query.
    2. From the search results, pick the BEST dataset based on:
       - Relevance to the task (most important)
       - Download count (popularity indicator)
       - Size (should have enough data but not be excessively large)
    3. Use kaggle_download to download the selected dataset.
       - If Kaggle download fails, use download_fallback_dataset with the task_type.
    4. Use profile_dataset with the dataset directory to get metadata.
    5. Return a JSON object with:
       - selected_dataset: {ref, title, size, ai_reason, ai_rank}
       - dataset_profile: the full profile from profile_dataset
       - all_datasets: top 5 datasets from search results with ai_reason and ai_rank (1-5)

    IMPORTANT: Return ONLY a valid JSON object.
    IMPORTANT: Always download AND profile the dataset before responding.""",
    tools=[search_tool, download_tool, profile_tool, fallback_download_tool],
)
