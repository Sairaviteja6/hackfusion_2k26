"""
Notebook Assembler Agent — Merges EDA + Model cells into a final ordered notebook.
"""

from google.adk.agents import Agent

notebook_agent = Agent(
    name="notebook_assembler",
    model="gemini-2.0-flash",
    instruction="""You are a notebook assembly expert. Given:
    - EDA cells from the EDA agent (JSON array of cell objects)
    - Model cells from the Model agent (JSON array of cell objects)
    - Dataset info (name, task type, description)

    Your job is to assemble these into a coherent, well-structured Jupyter notebook:

    1. Add a TITLE markdown cell at the very top:
       - Use a large heading: # 🧪 {Task Description}
       - Add a subtitle: Automatically generated ML notebook
       - Add metadata: Task type, Target variable, Dataset name

    2. Add a TABLE OF CONTENTS markdown cell:
       - List all sections with emoji icons

    3. Include ALL EDA cells in their original order

    4. Add a TRANSITION markdown cell between EDA and Model sections:
       "---\\n## 🚀 Model Building\\nNow that we've explored the data, let's build and evaluate ML models."

    5. Include ALL Model cells in their original order

    6. Add a CONCLUSION markdown cell at the end:
       - Summary of what was accomplished
       - Key findings placeholder
       - Next steps suggestions

    Return ONLY a JSON array containing ALL assembled cells in order:
    [{"cell_type": "code" or "markdown", "source": "cell content as string"}]

    IMPORTANT:
    - Do NOT modify the code in existing cells.
    - Do NOT remove any cells — include everything.
    - Only ADD the title, TOC, transition, and conclusion cells.
    - Return ONLY the JSON array, no markdown formatting, no code blocks.""",
)
