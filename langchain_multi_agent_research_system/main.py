"""Command-line entry point: runs the full research pipeline for one topic.

Run from this folder with:  uv run python main.py
Each stage prints its output as it finishes. To research something else, change `topic`.
"""
# Earlier manual test of the two tools on their own (kept for reference):
# from rich.console import Console

# from tools import web_search, scrape_url

# console = Console()

# # result = web_search.invoke("what is the latest news on nvidia")
# # console.print(result, markup=False)

# result = scrape_url.invoke({"url":"https://docs.tavily.com/sdk/python/quick-start"})
# console.print(result, markup=False)

from pipeline import research_pipeline

# The topic to research
topic = "The impact of AI on the job market in 2026 and 2027"

research_pipeline(topic)
