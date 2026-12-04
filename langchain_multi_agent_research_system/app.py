"""Streamlit UI for the research pipeline.

Run from this folder with:  uv run streamlit run app.py
Shows a topic box, runs research_pipeline, and displays the result in tabs.
(The FastAPI + index.html version in server.py has live per-stage progress and PDF export.)
"""
import streamlit as st

from pipeline import research_pipeline

st.set_page_config(page_title="Multi-Agent Research System", page_icon="🔎", layout="wide")

st.title("🔎 Multi-Agent Research System")
st.caption("Search agent → Reader agent → Writer → Critic")

# Sidebar: a short explanation of the four stages
with st.sidebar:
    st.header("How it works")
    st.markdown(
        "1. **Search agent** finds recent sources\n"
        "2. **Reader agent** scrapes the best URL\n"
        "3. **Writer** drafts a structured report\n"
        "4. **Critic** scores and reviews it"
    )

topic = st.text_input(
    "Research topic",
    placeholder="e.g. The impact of AI on the job market in 2026 and 2027",
)

# The button stays disabled until some text is entered
run = st.button("Run research", type="primary", disabled=not topic.strip())

if run:
    try:
        with st.spinner("Running all four agents... this can take a minute or two."):
            # Save the result in session_state: Streamlit reruns this script on every
            # interaction, so without this the results would vanish on the next click.
            st.session_state["result"] = research_pipeline(topic.strip())
            st.session_state["topic"] = topic.strip()
    except Exception as e:
        # Clear any old result and show the error instead of a stack trace
        st.session_state.pop("result", None)
        st.error(f"Pipeline failed: {e}")

result = st.session_state.get("result")

# Show results from the most recent successful run
if result:
    st.subheader(f"Results: {st.session_state['topic']}")

    tab_report, tab_critic, tab_search, tab_scrape = st.tabs(
        ["📄 Report", "🧐 Critic feedback", "🔍 Search results", "🌐 Scraped content"]
    )

    with tab_report:
        st.markdown(result["report"])
        st.download_button(
            "Download report (.md)",
            data=result["report"],
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_critic:
        st.markdown(result["feedback"])

    with tab_search:
        st.text(result["search_results"])

    with tab_scrape:
        st.text(result["scraped_content"])
