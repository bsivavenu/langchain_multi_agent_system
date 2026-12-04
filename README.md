# LangChain Agents

Two LangChain projects that share one Python environment (`pyproject.toml`, `uv.lock`, `.python-version` and `.env` at the repo root).

| Folder | What it is | Status |
| --- | --- | --- |
| [`single_agent_langchain/`](single_agent_langchain) | A single tool-using agent, explored in a notebook | Working demo |
| [`langchain_multi_agent_research_system/`](langchain_multi_agent_research_system) | A multi-agent research system | Work in progress |

## Setup

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Create a `.env` file at the repo root:

```
OPENAI_API_KEY=your-openai-key
TAVILY_API_KEY=your-tavily-key
```

`.env` is git-ignored, so your keys are not committed.

## Single agent (`single_agent_langchain/`)

`agent_demo.ipynb` walks through building an agent with LangChain:

1. Load API keys from `.env`.
2. Run a Tavily web search (`TavilySearch`) directly.
3. Call an OpenAI chat model (`ChatOpenAI`) without any tools.
4. Build an agent with `create_agent`, give it the Tavily search tool and a system prompt, and ask it questions such as "which is best car, BMW or Audi" and "what is the current weather in Dearborn".
5. Build the same agent with no tools, to compare answers with and without live search.

Open the notebook with the repo's `.venv` as the kernel. `main.py` is only a placeholder.

## Multi-agent research system (`langchain_multi_agent_research_system/`)

Currently implemented:

- `tools.py` defines two LangChain tools:
  - `web_search(query)` searches the web with Tavily and returns titles, URLs and snippets.
  - `scrape_url(url)` fetches a page and returns its text, using `requests` and BeautifulSoup.
- `main.py` is a small script that runs the tools and prints the result with `rich`.

`agents.py`, `pipeline.py` and `app.py` are empty and will hold the agents, the orchestration between them and the app entry point.

Run the tool test from inside the folder:

```bash
cd langchain_multi_agent_research_system
uv run python main.py
```

## Tech stack

LangChain, `langchain-openai`, `langchain-tavily`, Tavily, BeautifulSoup, Rich.
