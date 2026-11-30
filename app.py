"""Streamlit web app for the CSV AI Data Analyst Agent.

Run with:  streamlit run app.py
"""

import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from agent import DataAgent

load_dotenv()

st.set_page_config(page_title="CSV AI Data Analyst", page_icon="🤖", layout="centered")
st.title("🤖 CSV AI Data Analyst")
st.caption("Upload a CSV file and ask questions about it in plain English.")

# ---------------------------------------------------------------- sidebar

with st.sidebar:
    st.header("Setup")

    env_key = os.getenv("GROQ_API_KEY")
    if env_key:
        api_key = env_key
        st.success("Using the API key from your .env file.")
    else:
        api_key = st.text_input(
            "Groq API key",
            type="password",
            help="Get a free key at console.groq.com. It is only kept in this session.",
        )

    uploaded = st.file_uploader("Upload a CSV file", type="csv")

    st.markdown("**Try asking:**")
    st.markdown(
        "- Give me a summary of the dataset\n"
        "- Show me the first 5 rows\n"
        "- What are the statistics for *column name*?\n"
        "- Show me a bar chart of *column name*"
    )

# ---------------------------------------------------- load file and agent

if uploaded is None:
    st.info("Upload a CSV file in the sidebar to get started.")
    st.stop()
if not api_key:
    st.info("Enter your Groq API key in the sidebar to get started.")
    st.stop()

# Rebuild the agent (and reset the chat) when the file or the key changes.
signature = (uploaded.name, uploaded.size, api_key)
if st.session_state.get("signature") != signature:
    try:
        df = pd.read_csv(uploaded)
    except Exception as e:
        st.error(f"Could not read that file as a CSV: {e}")
        st.stop()
    st.session_state.agent = DataAgent(df, api_key=api_key)
    st.session_state.chat = []
    st.session_state.signature = signature

agent: DataAgent = st.session_state.agent

with st.expander(f"Preview of {uploaded.name} ({len(agent.df):,} rows, {len(agent.df.columns)} columns)"):
    st.dataframe(agent.df.head(10))

# ------------------------------------------------------------------- chat

for entry in st.session_state.chat:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])
        for fig in entry.get("figures", []):
            st.pyplot(fig)

if question := st.chat_input("Ask a question about your data"):
    st.session_state.chat.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            try:
                answer, figures = agent.ask(question)
            except Exception as e:
                answer, figures = f"Something went wrong talking to the AI model: {e}", []
        st.markdown(answer)
        for fig in figures:
            st.pyplot(fig)

    st.session_state.chat.append({"role": "assistant", "content": answer, "figures": figures})