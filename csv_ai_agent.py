"""CSV AI Data Analyst Agent (terminal version).

Ask questions about a CSV file in plain English. The LLM decides which Python
function to run, Python runs it, and the LLM explains the result.

Setup:
    pip install groq python-dotenv pandas matplotlib
    create a .env file containing:  GROQ_API_KEY=your_key_here

Run:
    python csv_ai_agent.py
"""

import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# Groq retires models regularly; override with GROQ_MODEL in .env if needed
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


# ----------------------------------------------------------------------
# Functions the AI can use
# ----------------------------------------------------------------------
df = None


def load_csv(filename: str) -> dict:
    #Load a CSV file into memory
    global df
    df = pd.read_csv(filename)
    return {"rows": len(df), "columns": list(df.columns)}


def dataset_summary() -> dict:
    #Row/column counts and missing value counts for the CSV file
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "missing": df.isnull().sum().to_dict(),
    }


def get_columns() -> dict:
    #List of column names in the CSV file
    return {"columns": list(df.columns)}


def statistics(column: str) -> dict:
    #Descriptive statistics for a column.
    if column not in df.columns:
        return {"error": f"Column '{column}' not found. Available: {list(df.columns)}"}
    return df[column].describe().to_dict()

def get_shape():
    return df.shape


def plot_bar(column: str) -> dict:
    #Bar chart of value counts for a column.
    if column not in df.columns:
        return {"error": f"Column '{column}' not found. Available: {list(df.columns)}"}
    import re, webbrowser
    from pathlib import Path

    plt.figure()
    df[column].value_counts().head(20).plot(kind="bar")
    plt.title(f"Value counts for {column}")
    plt.tight_layout()
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", column)
    path = Path(f"chart_{safe}.png").resolve()  # full path, so we know exactly where it is
    plt.savefig(path)
    plt.close()
    webbrowser.open(path.as_uri())  # open the chart in the default viewer
    return {"chart_saved_to": str(path), "note": "Chart saved and opened for the user. Tell the user the full path."}
#Could add more plots later



AVAILABLE_TOOLS = {
    "load_csv": load_csv,
    "dataset_summary": dataset_summary,
    "get_columns": get_columns,
    "statistics": statistics,
    "plot_bar": plot_bar,
    "get_shape": get_shape,
}


# ----------------------------------------------------------------------
# Tool schemas (tells the LLM which tools exist)
# ----------------------------------------------------------------------
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "load_csv",
            "description": "Load a CSV file from disk into memory so other tools can analyze it.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Path to the CSV file, e.g. 'data/advertising.csv'"}
                },
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "dataset_summary",
            "description": "Overview of the loaded dataset: row count, column count, missing values per column.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_columns",
            "description": "List the column names available in the loaded dataset.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "statistics",
            "description": "Compute descriptive statistics (count, mean, std, min, 25/50/75%, max) for a column.",
            "parameters": {
                "type": "object",
                "properties": {"column": {"type": "string", "description": "The column name to analyze."}},
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "plot_bar",
            "description": "Create and save a bar chart of value counts for a column (saved as chart.png).",
            "parameters": {
                "type": "object",
                "properties": {"column": {"type": "string", "description": "The column name to plot."}},
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_shape",
            "description": "Get the shape of the dataset as (number of rows, number of columns).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


# ----------------------------------------------------------------------
# System prompt
# ----------------------------------------------------------------------
SYSTEM_PROMPT = """You are a CSV Data Analyst AI Agent.

You have access to tools that let you load a CSV file and analyze it:
- load_csv: load a CSV file into memory
- dataset_summary: get row/column counts and missing values
- get_columns: list column names
- statistics: get descriptive statistics for a column
- get_shape: get the number of rows and columns
- plot_bar: create a bar chart of value counts for a column

Rules:
1. Never guess or make up numbers. If a question needs data, call the right tool and use its actual result.
2. After a tool returns a result, explain it in plain, friendly language. Don't just repeat the raw numbers.
3. If the user names a column that doesn't exist, call get_columns and suggest the closest matching column.
4. If a question needs several steps, call the tools one after another until you can answer.
5. When you create a chart, tell the user the full file path returned by the tool.
6. Keep answers concise and focused on the user's question.
"""


# ----------------------------------------------------------------------
# Agent loop
# ----------------------------------------------------------------------
from groq import BadRequestError

MAX_STEPS = 5
messages = [{"role": "system", "content": SYSTEM_PROMPT}]


def call_llm():
    # Groq sometimes rejects a malformed tool call (tool_use_failed). Retry a few times.
    for attempt in range(3):
        try:
            return client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
            )
        except BadRequestError as e:
            if "tool_use_failed" not in f"{e} {getattr(e, 'body', '')}" or attempt == 2:
                raise


def ask(user_message: str) -> str:
    messages.append({"role": "user", "content": user_message})

    # Loop: the LLM may call several tools in a row before it gives its final answer.
    for _ in range(MAX_STEPS):
        message = call_llm().choices[0].message

        if not message.tool_calls:  # no tool requested -> final answer
            messages.append({"role": "assistant", "content": message.content or ""})
            return message.content

        # Store the assistant message with only the fields the API accepts back.
        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": c.id,
                    "type": "function",
                    "function": {"name": c.function.name, "arguments": c.function.arguments or "{}"},
                }
                for c in message.tool_calls
            ],
        })

        # Run each requested tool for real in Python.
        for call in message.tool_calls:
            name = call.function.name
            try:
                args = json.loads(call.function.arguments or "{}")
                if not isinstance(args, dict):  # the model sometimes sends "null"
                    args = {}
                print(f"[tool call] {name}({args})")
                tool_fn = AVAILABLE_TOOLS.get(name)
                result = tool_fn(**args) if tool_fn else {"error": f"Unknown tool: {name}"}
            except Exception as e:
                result = {"error": str(e)}

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "name": name,
                "content": json.dumps(result, default=str),
            })

    return "I couldn't finish this in a few steps. Try asking a more specific question."


def main():
    print("CSV AI Data Analyst Agent. Type 'quit' to exit.")
    print('Start with e.g.: Load the CSV file industry.csv and tell me briefly what\'s in it.')
    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"quit", "exit", "q"}:
            break
        if not question:
            continue
        try:
            print("\nAgent:", ask(question))
        except Exception as e:
            print("\nSomething went wrong:", e)


if __name__ == "__main__":
    main()