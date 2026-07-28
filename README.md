# 🤖 CSV AI Data Analyst Agent

A simple AI agent built with Python and the Groq API that allows users to interact with CSV datasets using natural language. Instead of writing Python code, users can ask questions such as "Show me the first five rows", "Summarize the dataset", or "Create a bar chart", and the agent automatically selects the appropriate Python function to complete the task.

This project was built to learn the fundamentals of AI agents, tool calling, and integrating Large Language Models (LLMs) with Python.

---

## 🚀 Features

- Load any CSV dataset
- Ask questions in natural language
- Automatic tool selection using a Groq LLM
- Dataset overview and summary
- View dataset columns
- Generate descriptive statistics
- Create bar charts
- Conversation memory throughout the session

---
## Dataset

The original Chicago Crime dataset used during development is not included in this repository because of its size.

You can use any CSV dataset by placing it in the project folder and running:

```python
ask("Load the CSV file your_dataset.csv")
```

## 🛠️ Tech Stack

- Python
- Groq API
- Llama 3.3 70B Versatile
- Pandas
- Matplotlib
- Jupyter Notebook
- python-dotenv

---

## 📂 Project Structure

```
csv-ai-agent/
│
├── csv_ai_agent.ipynb
├── requirements.txt
├── .env
├── sample_dataset.csv
└── README.md
```

---

## ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/csv-ai-agent.git
cd csv-ai-agent
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` file

```text
GROQ_API_KEY=your_api_key_here
```

---

## ▶️ Example Usage

```python
ask("Load the CSV file advertising.csv")
```

```python
ask("Summarize the dataset")
```

```python
ask("Show descriptive statistics")
```

```python
ask("Create a bar chart for Sales")
```

---

## 💡 What I Learned

Through this project I learned how to:

- Build an AI agent that uses external tools
- Connect Python applications to a Large Language Model
- Implement function/tool calling
- Maintain conversation history
- Combine LLM reasoning with traditional Python code
- Work with CSV datasets using Pandas

---

## 🔮 Future Improvements

- Support Excel files
- Add more visualization types
- Enable multiple datasets in one session
- Export analysis reports
- Add a Streamlit web interface

---

## 📫 Contact

**Naina Kaur**

LinkedIn: https://linkedin.com/in/naina-kaur-2a5138364/

Email: 2001nainakaur@gmail.com
