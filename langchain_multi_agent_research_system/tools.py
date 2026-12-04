from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
import requests
from bs4 import BeautifulSoup
from langchain.tools import tool

load_dotenv()


tavily_client = TavilyClient(os.getenv('TAVILY_API_KEY'))

@tool
def web_search(query: str) -> str:
    """Search the web for recent information. Returns titles, URLs and snippets."""
    response = tavily_client.search(query, max_results=5)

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

    return f"\n\n{'-' * 80}\n\n".join(output)


@tool
def scrape_url(url:str)-> str:
    "get the text content of a url"
    html = requests.get(url, timeout=10).text
    return BeautifulSoup(html,"html.parser").get_text(" ",strip=True)