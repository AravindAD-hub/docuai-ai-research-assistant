import streamlit as st

st.set_page_config(page_title="DocuAI Deployment Test")

st.title("DocuAI Deployment Test")

st.success("Streamlit Cloud is working!")

st.write(
    "If you can see this page, Streamlit Cloud can successfully launch a Python app."
)

st.write("Python version:", __import__("sys").version)
