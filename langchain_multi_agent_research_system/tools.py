"""LangChain tools used by the agents.

- web_search: queries the web through Tavily (used by the Search Agent).
- scrape_url: downloads a page and returns its readable text (used by the Reader Agent).

The @tool decorator turns each function into a tool an agent can call. The docstring
becomes the tool description the LLM reads when deciding whether to use it.
"""
from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup

# Load TAVILY_API_KEY (and other keys) from the .env file
load_dotenv()


# One shared Tavily client for all searches
tavily_client = TavilyClient(os.getenv('TAVILY_API_KEY'))

@tool
def web_search(query: str) -> str:
    """Search the web for recent information. Returns titles, URLs and snippets."""
    # Ask Tavily for the top 5 results
    response = tavily_client.search(query, max_results=5)

    # Format each result as a numbered block: title, URL, snippet
    output = []
    for i, r in enumerate(response["results"], start=1):
        snippet = " ".join(r["content"].split())  # collapse newlines, trim
        output.append(
            f"[{i}] {r['title']}\n"
            f"URL: {r['url']}\n"
            f"Snippet: {snippet}..."
        )

    if not output:
        return "No results found."

    # Separate the blocks with a divider line so the LLM can tell them apart
    return f"\n\n{'-' * 80}\n\n".join(output)


@tool
def scrape_url(url:str)-> str:
    "get the text content of a url"
    html = requests.get(url, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")
    # Remove page chrome (scripts, styles, navigation) so only readable text remains
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    # Cap at 8000 characters: an unbounded page can exceed the model's token limit
    return soup.get_text(" ", strip=True)[:8000]
