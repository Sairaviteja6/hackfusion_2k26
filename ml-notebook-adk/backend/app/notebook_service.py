"""
Notebook service — Converts cell dicts to .ipynb, generates requirements.txt, bundles zip.
"""

import os
import zipfile
import nbformat
from app.config import NOTEBOOK_DIR


def cells_to_notebook(cells: list[dict], filename: str = "generated_notebook") -> str:
    """Assemble cell dicts into a real .ipynb file."""
    nb = nbformat.v4.new_notebook()
    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.10.0"
        }
    }

    for cell in cells:
        cell_type = cell.get("cell_type", "code")
        source = cell.get("source", "")
        if cell_type == "markdown":
            nb.cells.append(nbformat.v4.new_markdown_cell(source))
        else:
            nb.cells.append(nbformat.v4.new_code_cell(source))

    filepath = os.path.join(NOTEBOOK_DIR, f"{filename}.ipynb")
    with open(filepath, 'w', encoding='utf-8') as f:
        nbformat.write(nb, f)

    return filepath


def generate_requirements_txt(cells: list[dict]) -> str:
    """Analyze code cells and generate a requirements.txt."""
    common_packages = {
        "pandas": "pandas>=2.0.0",
        "numpy": "numpy>=1.24.0",
        "matplotlib": "matplotlib>=3.7.0",
        "seaborn": "seaborn>=0.12.0",
        "sklearn": "scikit-learn>=1.3.0",
        "xgboost": "xgboost>=2.0.0",
        "nltk": "nltk>=3.8.0",
        "wordcloud": "wordcloud>=1.9.0",
        "scipy": "scipy>=1.11.0",
        "statsmodels": "statsmodels>=0.14.0",
        "plotly": "plotly>=5.18.0",
        "tensorflow": "tensorflow>=2.14.0",
        "torch": "torch>=2.1.0",
        "prophet": "prophet>=1.1.0",
    }

    found = set()
    for cell in cells:
        if cell.get("cell_type") == "code":
            source = cell.get("source", "")
            for pkg, req in common_packages.items():
                if f"import {pkg}" in source or f"from {pkg}" in source:
                    found.add(req)

    # Always include basics
    found.add("pandas>=2.0.0")
    found.add("numpy>=1.24.0")

    req_path = os.path.join(NOTEBOOK_DIR, "requirements.txt")
    with open(req_path, 'w') as f:
        f.write('\n'.join(sorted(found)))

    return req_path


def bundle_notebook_zip(notebook_path: str, requirements_path: str) -> str:
    """Bundle notebook and requirements into a downloadable zip."""
    zip_name = os.path.splitext(os.path.basename(notebook_path))[0]
    zip_path = os.path.join(NOTEBOOK_DIR, f"{zip_name}.zip")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(notebook_path, os.path.basename(notebook_path))
        zf.write(requirements_path, "requirements.txt")

    return zip_path
