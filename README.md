# 🤖 CSV AI Data Analyst Agent

A simple AI agent built with Python and the Groq API that lets you explore CSV datasets using natural language. Instead of writing Python code, you ask questions such as "Give me a summary of the dataset" or "Show me a bar chart of Primary Type", and the LLM automatically chooses which Python function to run. Python executes it for real, and the LLM explains the result in plain language.

This project was built to learn the fundamentals of AI agents, tool calling, and integrating Large Language Models (LLMs) with Python.

---

## 🚀 Features

- Load any CSV dataset
- Ask questions in natural language
- Automatic tool selection using a Groq LLM (function calling)
- Dataset overview with row/column counts and missing values
- List dataset columns
- Descriptive statistics for any column
- Bar charts of value counts
- Conversation memory throughout the session
- Handles unknown column names by returning the available ones

---

## 🧠 How it works

1. You send a question to the LLM together with a description of the available tools.
2. The LLM decides which tool to call (if any) and with which arguments.
3. Python runs the chosen function on the loaded data.
4. The result is sent back to the LLM, which explains it in plain language.

The LLM never calculates numbers itself. All figures come from real Pandas output.

---

## 🛠️ Tech Stack

- Python
- Groq API (Llama 3.3 70B Versatile)
- Pandas
- Matplotlib
- Jupyter Notebook
- python-dotenv

---

## 📂 Project Structure

```
csv-ai-data-analyst-agent/
│
├── csv_ai_agent.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📊 Dataset

The Chicago Crime dataset I used during development is not included because of its size. You can download it from the [Chicago Data Portal](https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2) (export as CSV), or use any other CSV file.

Place the CSV file in the same folder as the notebook.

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

Get a free API key from [Groq](https://console.groq.com) and create a `.env` file in the project folder:

```text
GROQ_API_KEY=your_api_key_here
```

The `.env` file is listed in `.gitignore`, so your key is never uploaded.

Then open `csv_ai_agent.ipynb` in Jupyter and run the cells from top to bottom.

---

## ▶️ Example Usage

```python
ask("Load the CSV file chicago_crime.csv and tell me briefly what's in it.")
```

```python
ask("Show me the dataset summary.")
```

```python
ask("What are the statistics for the Primary Type column?")
```

```python
ask("Show me a bar chart of Primary Type.")
```

---

## 💡 What I Learned

Through this project I learned how to:

- Build an AI agent that uses external tools
- Connect a Python application to a Large Language Model
- Implement function/tool calling with JSON tool schemas
- Maintain conversation history
- Write a system prompt that keeps the model from guessing numbers
- Combine LLM reasoning with traditional Python code
- Handle errors and keep API keys out of version control

---

## 🔮 Future Improvements

- Support multi-step tool calls in a single question (agent loop)
- Add more visualization types
- Support Excel files and multiple datasets in one session
- Export analysis reports
- Add a Streamlit web interface

---

## 📫 Contact

**Pavandeep Kaur**

LinkedIn: https://linkedin.com/in/naina-kaur-2a5138364/

Email: 2001nainakaur@gmail.com
