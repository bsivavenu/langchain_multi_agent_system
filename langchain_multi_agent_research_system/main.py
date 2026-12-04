from rich.console import Console

from tools import web_search, scrape_url

console = Console()

# result = web_search.invoke("what is the latest news on nvidia")
# console.print(result, markup=False)

result = scrape_url.invoke({"url":"https://docs.tavily.com/sdk/python/quick-start"})
console.print(result, markup=False)