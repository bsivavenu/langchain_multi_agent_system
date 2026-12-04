"""Runs the four stages in order: search -> read -> write -> critique.

Used by main.py (command line) and app.py (Streamlit). server.py runs the same
stages step by step so it can report progress to the web page.
"""
from agents import build_search_agent, build_reader_agent, writer_chain,critic_chain

def research_pipeline(topic:str) -> dict:
    """Research `topic` and return a dict with search_results, scraped_content, report and feedback."""
    # Each stage stores its output here so later stages (and the caller) can use it
    state = {}

    # Stage 1: the search agent calls web_search and summarises what it found
    search_agent = build_search_agent()
    search_results = search_agent.invoke(
        {
            "messages": [("user", f"find recent reliable and detailed information about: {topic} ")]
        }
    )

    # The agent's last message is its final answer
    state["search_results"] = search_results['messages'][-1].content

    print("search results",state["search_results"])

    # Stage 2: the reader agent picks the best URL and scrapes it with scrape_url.
    # A message must be a (role, content) pair, so these f-strings are joined into ONE string.
    # The [:5000] slice keeps the prompt small but must be long enough to include the URLs.
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke(
        {
            "messages": [("user", f"Based on the following search results about {topic} "
                          f"pick the most relevant url and scrape it for deeper content "
                          f" search results: {state['search_results'][:5000]}")]
        }
    )

    state['scraped_content'] = reader_result['messages'][-1].content

    print("scraped content:", state['scraped_content'])

    # Combine both sources into a single block of research for the writer
    research_combined = (
        f"search results : {state['search_results']}"
        f"detailed scrape content : {state['scraped_content']}"
    )

    # Stage 3: the writer drafts the report from the combined research
    state['report'] = writer_chain.invoke(
        {
            "topic" : topic,
            "research" : research_combined
        }
    )

    print("final report :", state["report"])


    # Stage 4: the critic reviews the report (score, strengths, weaknesses, verdict)
    state['feedback'] = critic_chain.invoke(
        {
            "report": state["report"]
        }
    )

    print("critic report :", state["feedback"])

    return state
