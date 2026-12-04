# LangChain Agents

Two LangChain projects that share one Python environment (`pyproject.toml`, `uv.lock`, `.python-version` and `.env` at the repo root).

| Folder | What it is | Status |
| --- | --- | --- |
| [`single_agent_langchain/`](single_agent_langchain) | A single tool-using agent, explored in a notebook | Working demo |
| [`langchain_multi_agent_research_system/`](langchain_multi_agent_research_system) | A multi-agent research system with a web UI and PDF/Markdown export | Working |

![Multi-agent research system architecture](docs/architecture.svg)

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

## Multi-agent research system (`langchain_multi_agent_research_system/`)

Give it a topic and four stages run in sequence:

| Stage | What it does | Built with |
| --- | --- | --- |
| **Search Agent** | Finds recent sources on the topic | `create_agent` + the `web_search` tool (Tavily) |
| **Reader Agent** | Picks the most relevant URL from the search results and scrapes it | `create_agent` + the `scrape_url` tool (requests + BeautifulSoup) |
| **Writer** | Drafts a structured report (introduction, key findings, conclusion, sources) from the research | prompt \| LLM \| output parser |
| **Critic** | Scores the report 1-10 and returns strengths, weaknesses, suggestions and an APPROVE / REVISE verdict | prompt \| LLM \| output parser |

All stages use `gpt-5-nano` (set in `agents.py`).

### Web UI (FastAPI + `index.html`)

![Home screen with starter topics](docs/ui-home.png)

From inside the folder:

```bash
cd langchain_multi_agent_research_system
uv run uvicorn server:app --reload
```

Open <http://localhost:8000>. The page offers:

- **Starter topics** you can click to try it straight away, or type your own.
- **Live progress** for each of the four stages while they run.
- **A rendered report** with the critic's score and verdict, plus tabs for the critic review, the raw search results and the scraped page.
- **Downloads** as a formatted **PDF** or **Markdown**, and a copy button.

![Result view](docs/ui-result.png)

> The result screenshot above uses sample placeholder content to show the layout, not real research output.

The page loads `marked` and `DOMPurify` from a CDN to render markdown, so it needs an internet connection. Generated files are kept in temporary folders and downloads stop working after the server restarts.

### Streamlit UI (alternative)

```bash
cd langchain_multi_agent_research_system
uv run streamlit run app.py
```

A simpler interface with the same four stages shown as tabs, plus a Markdown download.

### Command line

```bash
cd langchain_multi_agent_research_system
uv run python main.py
```

Runs the pipeline for the topic set in `main.py` and prints each stage's output.

### Files

| File | Purpose |
| --- | --- |
| `tools.py` | The `web_search` and `scrape_url` LangChain tools |
| `agents.py` | The search and reader agents, and the writer and critic chains |
| `pipeline.py` | Runs the four stages in order and returns the results (used by `main.py` and the Streamlit app) |
| `server.py` | FastAPI app: streams stage progress and serves the PDF/Markdown downloads |
| `static/index.html` | The web UI |
| `pdf_export.py` | Builds the formatted PDF with ReportLab |
| `app.py` | The Streamlit UI |
| `main.py` | Command-line entry point |

`server.py` runs the same four stages as `pipeline.py` step by step so it can report progress to the page. If you change a prompt or stage in one, update the other.

## Single agent (`single_agent_langchain/`)

`agent_demo.ipynb` walks through building an agent with LangChain:

1. Load API keys from `.env`.
2. Run a Tavily web search (`TavilySearch`) directly.
3. Call an OpenAI chat model (`ChatOpenAI`) without any tools.
4. Build an agent with `create_agent`, give it the Tavily search tool and a system prompt, and ask it questions such as "which is best car, BMW or Audi" and "what is the current weather in Dearborn".
5. Build the same agent with no tools, to compare answers with and without live search.

Open the notebook with the repo's `.venv` as the kernel. `main.py` is only a placeholder.

## Tech stack

LangChain, `langchain-openai`, `langchain-tavily`, Tavily, BeautifulSoup, FastAPI, Uvicorn, Streamlit, ReportLab, Rich.
