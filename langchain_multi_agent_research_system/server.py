"""FastAPI backend for the web UI (static/index.html).

Endpoints:
  GET  /                           serves the web page
  POST /api/research               runs the four stages and streams progress as it goes
  GET  /api/download/{id}/{kind}   downloads the generated PDF or Markdown file

Run from this folder with:  uv run uvicorn server:app --reload
"""
import json
import re
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain
from pdf_export import build_pdf

BASE = Path(__file__).parent
app = FastAPI(title="Multi-Agent Research System")

# Remembers the generated files for each run so /api/download can find them.
# Lives in memory only, so downloads stop working after the server restarts.
FILES: dict[str, dict[str, Path]] = {}  # run id -> {"pdf": path, "md": path}


# ---------- the four stages (same logic as pipeline.py) ----------
# Kept as separate functions so the server can report progress between stages.
# If you change a prompt or stage here, make the same change in pipeline.py.

def run_search(topic: str) -> str:
    result = build_search_agent().invoke(
        {"messages": [("user", f"find recent reliable and detailed information about: {topic}")]}
    )
    return result["messages"][-1].content


def run_reader(topic: str, search_results: str) -> str:
    result = build_reader_agent().invoke(
        {"messages": [("user",
                       f"Based on the following search results about {topic} "
                       f"pick the most relevant url and scrape it for deeper content. "
                       f"search results: {search_results[:5000]}")]}
    )
    return result["messages"][-1].content


def run_writer(topic: str, search_results: str, scraped: str) -> str:
    research = f"search results : {search_results}\n\ndetailed scrape content : {scraped}"
    return writer_chain.invoke({"topic": topic, "research": research})


def run_critic(report: str) -> str:
    return critic_chain.invoke({"report": report})


# ---------- API ----------

class Query(BaseModel):
    """Request body: {"topic": "..."}"""
    topic: str


def _event(**kw) -> str:
    """One progress message as a JSON line (NDJSON). The page reads these one by one."""
    return json.dumps(kw) + "\n"


@app.post("/api/research")
async def research(q: Query):
    """Run the pipeline and stream events: stage running/done, then a final result (or error)."""
    topic = q.topic.strip()
    if not topic:
        raise HTTPException(400, "Topic is empty")

    async def stream():
        # Each stage is blocking (network + LLM calls), so run_in_threadpool keeps the
        # server responsive. After each stage finishes we yield an event to the browser.
        try:
            yield _event(type="stage", name="search", status="running")
            search_results = await run_in_threadpool(run_search, topic)
            yield _event(type="stage", name="search", status="done")

            yield _event(type="stage", name="reader", status="running")
            scraped = await run_in_threadpool(run_reader, topic, search_results)
            yield _event(type="stage", name="reader", status="done")

            yield _event(type="stage", name="writer", status="running")
            report = await run_in_threadpool(run_writer, topic, search_results, scraped)
            yield _event(type="stage", name="writer", status="done")

            yield _event(type="stage", name="critic", status="running")
            feedback = await run_in_threadpool(run_critic, report)
            yield _event(type="stage", name="critic", status="done")

            # Save the report as Markdown and PDF in a temp folder and register the run id
            run_id = uuid.uuid4().hex
            out = Path(tempfile.mkdtemp(prefix="research_"))
            slug = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")[:50] or "report"
            md_path, pdf_path = out / f"{slug}.md", out / f"{slug}.pdf"
            md_path.write_text(f"# {topic}\n\n{report}\n\n---\n\n## Critic review\n\n{feedback}\n", encoding="utf-8")
            await run_in_threadpool(build_pdf, str(pdf_path), topic, report, feedback)
            FILES[run_id] = {"pdf": pdf_path, "md": md_path}

            yield _event(type="result", id=run_id, topic=topic, report=report, feedback=feedback,
                         search_results=search_results, scraped=scraped)
        except Exception as e:  # surfaced in the UI
            yield _event(type="error", message=str(e))

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.get("/api/download/{run_id}/{kind}")
def download(run_id: str, kind: str):
    """Send the PDF ("pdf") or Markdown ("md") file for a finished run."""
    path = FILES.get(run_id, {}).get(kind)
    if not path or not path.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(path, filename=path.name)


@app.get("/")
def index():
    """Serve the single-page web UI."""
    return FileResponse(BASE / "static" / "index.html")
