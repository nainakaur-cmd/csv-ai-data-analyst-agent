# 🤖 CSV AI Data Analyst Agent

An AI agent built with Python and the Groq API that lets you explore any CSV file using natural language. Instead of writing code, you ask questions such as "Give me a summary of the dataset" or "Show me a bar chart of `<column>`", and the LLM automatically chooses which Python function to run. Python executes it for real, and the LLM explains the result in plain language.

This project was built to learn the fundamentals of AI agents, tool calling, and integrating Large Language Models (LLMs) with Python.

---

## 🚀 Features

- Works with any CSV file you upload or point it to
- Ask questions in natural language
- Automatic tool selection using a Groq LLM (function calling)
- Multi-step questions: the agent can call several tools in a row
- Dataset overview with row/column counts and missing values
- List columns and show the first rows
- Descriptive statistics for any column
- Bar charts of value counts
- Conversation memory throughout the session
- Wrong column name? The agent gets the list of real columns and suggests the closest one
- Three ways to use it: a web app, a terminal chat, and a step-by-step notebook

---

## 🧠 How it works

1. You send a question to the LLM together with a description of the available tools.
2. The LLM decides which tool to call (if any) and with which arguments.
3. Python runs the chosen function on your data.
4. The result is sent back to the LLM. It can call more tools or explain the result in plain language.
5. Steps 2-4 repeat in a loop (up to a step limit) until the LLM has a final answer.

The LLM never calculates numbers itself. All figures come from real Pandas output.

---

## 🛠️ Tech Stack

- Python
- Groq API (`openai/gpt-oss-120b`)
- Pandas
- Matplotlib
- Streamlit
- Jupyter Notebook
- python-dotenv

---

## 📂 Project Structure

```
csv-ai-data-analyst-agent/
│
├── app.py                 # Streamlit web app
├── agent.py               # Agent logic used by the web app
├── csv_ai_agent.py        # Terminal chat version
├── csv_ai_agent.ipynb     # Step-by-step walkthrough of how it was built
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/nainakaur-cmd/csv-ai-data-analyst-agent.git
cd csv-ai-data-analyst-agent
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Get an API key from [Groq](https://console.groq.com) and create a `.env` file in the project folder:

```text
GROQ_API_KEY=your_api_key_here
```

The `.env` file is listed in `.gitignore`, so your key is never uploaded.

---

## ▶️ Usage

### Web app

```bash
python -m streamlit run app.py
```

Open the link shown in the terminal (usually http://localhost:8501), upload a CSV file in the sidebar, and start asking questions. Charts are shown directly in the chat.

### Terminal version

Place your CSV file in the project folder and run:

```bash
python csv_ai_agent.py
```

Then start with, for example, `Load the CSV file your_file.csv and tell me briefly what's in it.` Charts are saved as `chart_<column>.png` and opened automatically.

### Walkthrough notebook

`csv_ai_agent.ipynb` explains how the agent was built, step by step: the tools, the tool schemas, the system prompt, and the agent loop, including the problems I ran into and how I fixed them.

---

## 💬 Example questions

Replace the column names with columns from your own file.

- "Give me a summary of the dataset."
- "Show me the first 5 rows."
- "What are the statistics for `<column>`?"
- "Show me a bar chart of `<column>`."
- "Make a bar chart of `<column>` and tell me which value is most common."

---

## 💡 What I Learned

Through this project I learned how to:

- Build an AI agent that uses external tools
- Connect a Python application to a Large Language Model
- Implement function/tool calling with JSON tool schemas
- Build an agent loop with step limits, retries, and error handling
- Maintain conversation history
- Write a system prompt that keeps the model from guessing numbers
- Combine LLM reasoning with traditional Python code
- Turn a notebook prototype into a Streamlit web app
- Handle API changes, such as models being retired, and keep API keys out of version control

---

## ⚠️ Limitations

- Each session works with one CSV file at a time.
- The LLM can still choose the wrong tool or misread a question, so important numbers should be double-checked.
- The agent only has the tools listed above, so it cannot do everything (for example, no filtering or grouping yet).
- Groq retires models from time to time. If you get a `model_not_found` error, set `GROQ_MODEL` in your `.env` to a current model.

---

## 🔮 Future Improvements

- More tools: filtering, grouping, correlations, and more chart types
- Support Excel files and multiple datasets in one session
- Export analysis reports
- Deploy a public demo

---

## 📫 Contact

**Naina Kaur**

LinkedIn: https://linkedin.com/in/nainakaur01/

Email: 2001nainakaur@gmail.com
