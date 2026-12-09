import os
import requests
import streamlit as st
from dashboard import show_dashboard
from assistant import interpret, calculate, DEFAULT_MODEL

st.set_page_config(page_title="Store KPI Dashboard + AI", layout="wide")
orders, today, region = show_dashboard()
st.divider()
st.subheader("AI Revenue Assistant")
st.caption("Ask about revenue for any period in the last 90 complete days, by category or region. "
           "The assistant uses the current dashboard region filter. Ask one complete question at a time.")
st.markdown("Examples: What was revenue in the last 30 days by category?  "
            "Show previous week's revenue by region.  What was yesterday's revenue?")

# Secrets are kept on the server, never in the code or chat.
try:
    key = st.secrets.get("GROQ_API_KEY", "")
    model = st.secrets.get("GROQ_MODEL", DEFAULT_MODEL)
except (FileNotFoundError, KeyError):
    key, model = "", DEFAULT_MODEL
key = key or os.getenv("GROQ_API_KEY", "")
model = os.getenv("GROQ_MODEL", model)
if not key:
    st.info("Configure GROQ_API_KEY in Streamlit secrets to activate the AI assistant.")

# Reset old answers when the dashboard scope changes.
scope = (str(today), region)
if st.session_state.get("chat_scope") != scope:
    st.session_state.chat_scope = scope
    st.session_state.messages = []
if st.button("Clear chat"):
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
question = st.chat_input("Ask about revenue", disabled=not bool(key), max_chars=500)
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Checking the sales data..."):
            try:
                query = interpret(question, today, sorted(orders["region"].unique()),
                                  sorted(orders["category"].unique()), key, model)
                answer = calculate(orders, query, today)
            except requests.RequestException:
                answer = "The AI service could not be reached. Check the API key, model access and service limits."
            except (ValueError, KeyError, TypeError, IndexError):
                answer = "I could not interpret that request. Try a complete question within the available date range and region."
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
