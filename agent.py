"""CSV AI Data Analyst Agent - core logic.

The LLM decides which tool to call, Python runs it on the loaded DataFrame,
and the LLM explains the result. No Streamlit code lives here, so this module
can be used from the web app, a notebook, or a script.
"""

import json
import os

import pandas as pd
from groq import BadRequestError, Groq
from matplotlib.figure import Figure

# Groq retires models regularly, so the name can be overridden with GROQ_MODEL in .env
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_STEPS = 5  # max tool-calling rounds per question (prevents endless loops)
MAX_BARS = 20  # bar charts show at most this many categories
MAX_RETRIES = 3  # retries when Groq rejects a malformed tool call (tool_use_failed)

SYSTEM_PROMPT = """You are a CSV Data Analyst AI Agent.

The user has already uploaded a CSV file. You have tools that let you analyze it:
- dataset_summary: get row/column counts and missing values
- get_columns: list column names
- get_shape: get the number of rows and columns
- preview_rows: show the first rows of the dataset
- statistics: get descriptive statistics for a column
- plot_bar: create a bar chart of value counts for a column

Rules:
1. Never guess or make up numbers. If a question needs data, call the right tool and use its actual result.
2. After a tool returns a result, explain it in plain, friendly language. Don't just repeat the raw numbers.
3. If the user names a column that doesn't exist, call get_columns and suggest the closest matching column.
4. If a question needs several steps, call the tools one after another until you can answer.
5. If a question can't be answered with your tools, say so honestly instead of guessing.
6. Keep answers concise and focused on the user's question.
"""

TOOL_SCHEMAS = [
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
            "name": "get_shape",
            "description": "Get the shape of the dataset as (number of rows, number of columns).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "preview_rows",
            "description": "Show the first rows of the dataset (default 5, max 20).",
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer", "description": "Number of rows to show, between 1 and 20."}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "statistics",
            "description": "Compute descriptive statistics for a column. Numeric columns give count, mean, std, min, quartiles and max. Text columns give count, unique values, most common value and its frequency.",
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
            "description": "Create a bar chart of value counts for a column. Shows at most the 20 most common values.",
            "parameters": {
                "type": "object",
                "properties": {"column": {"type": "string", "description": "The column name to plot."}},
                "required": ["column"],
            },
        },
    },
]


def _json_default(obj):
    """Make numpy/pandas values JSON-serializable."""
    if hasattr(obj, "item"):
        return obj.item()
    return str(obj)


class DataAgent:
    """An AI agent that answers questions about one DataFrame."""

    def __init__(self, df: pd.DataFrame, api_key: str | None = None, client=None):
        self.df = df
        self.client = client or Groq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self._figures: list[Figure] = []
        self.tools = {
            "dataset_summary": self.dataset_summary,
            "get_columns": self.get_columns,
            "get_shape": self.get_shape,
            "preview_rows": self.preview_rows,
            "statistics": self.statistics,
            "plot_bar": self.plot_bar,
        }

    # ------------------------------------------------------------------ tools

    def dataset_summary(self) -> dict:
        """Row/column counts and missing value counts."""
        return {
            "rows": len(self.df),
            "columns": len(self.df.columns),
            "missing": self.df.isnull().sum().to_dict(),
        }

    def get_columns(self) -> dict:
        """List of column names."""
        return {"columns": list(self.df.columns)}

    def get_shape(self) -> dict:
        """Number of rows and columns."""
        rows, cols = self.df.shape
        return {"rows": rows, "columns": cols}

    def preview_rows(self, n: int = 5) -> dict:
        """The first n rows (1-20)."""
        n = max(1, min(int(n), 20))
        return {"rows": json.loads(self.df.head(n).to_json(orient="records"))}

    def statistics(self, column: str) -> dict:
        """Descriptive statistics for one column."""
        if column not in self.df.columns:
            return {"error": f"Column '{column}' not found. Available: {list(self.df.columns)}"}
        return self.df[column].describe().to_dict()

    def plot_bar(self, column: str) -> dict:
        """Bar chart of value counts. The figure is stored and shown by the UI."""
        if column not in self.df.columns:
            return {"error": f"Column '{column}' not found. Available: {list(self.df.columns)}"}

        counts = self.df[column].value_counts()
        total_categories = len(counts)
        counts = counts.head(MAX_BARS)

        fig = Figure(figsize=(8, 4.5))
        ax = fig.subplots()
        counts.plot(kind="bar", ax=ax)
        ax.set_title(f"Value counts for {column}")
        ax.set_xlabel(column)
        ax.set_ylabel("Count")
        fig.tight_layout()
        self._figures.append(fig)

        return {
            "chart_created": True,
            "column": column,
            "categories_in_column": total_categories,
            "categories_shown": len(counts),
        }

    # ------------------------------------------------------------- agent loop

    def _run_tool(self, call) -> dict:
        name = call.function.name
        try:
            args = json.loads(call.function.arguments or "{}")
            if not isinstance(args, dict):  # the model sometimes sends "null"
                args = {}
            tool_fn = self.tools.get(name)
            if tool_fn is None:
                return {"error": f"Unknown tool: {name}"}
            return tool_fn(**args)
        except Exception as e:  # never let a tool crash the whole agent
            return {"error": str(e)}

    @staticmethod
    def _assistant_message(message) -> dict:
        """Keep only the fields the API accepts back (drops e.g. 'reasoning')."""
        return {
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
        }

    def _create(self):
        """Call the LLM. The model sometimes writes a malformed tool call, which
        Groq rejects with 'tool_use_failed'. That is usually a one-off glitch,
        so we simply try again a few times."""
        for attempt in range(MAX_RETRIES):
            try:
                return self.client.chat.completions.create(
                    model=MODEL,
                    messages=self.messages,
                    tools=TOOL_SCHEMAS,
                    tool_choice="auto",
                )
            except BadRequestError as e:
                # The error code can sit in the message text or in the body.
                is_tool_glitch = "tool_use_failed" in f"{e} {getattr(e, 'body', '')}"
                if not is_tool_glitch or attempt == MAX_RETRIES - 1:
                    raise

    def ask(self, user_message: str) -> tuple[str, list[Figure]]:
        """Send a question to the agent. Returns (answer, new_figures)."""
        self._figures = []
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_STEPS):
            response = self._create()
            message = response.choices[0].message

            # No tool requested -> this is the final answer.
            if not message.tool_calls:
                answer = message.content or ""
                self.messages.append({"role": "assistant", "content": answer})
                return answer, self._figures

            # The LLM asked for tools -> run them for real, then loop again
            # so it can call more tools or explain the results.
            self.messages.append(self._assistant_message(message))
            for call in message.tool_calls:
                result = self._run_tool(call)
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "name": call.function.name,
                        "content": json.dumps(result, default=_json_default),
                    }
                )

        answer = "I couldn't finish this in a few steps. Try asking a more specific question."
        self.messages.append({"role": "assistant", "content": answer})
        return answer, self._figures