"""The four AI components of the research pipeline.

- Search agent: uses the web_search tool to find recent sources.
- Reader agent: uses the scrape_url tool to read the most relevant page.
- Writer chain: turns the gathered research into a structured report.
- Critic chain: reviews the report and returns a score and verdict.

The agents can call tools, so they are built with create_agent. The writer and critic
only transform text, so they are plain prompt | LLM | parser chains.
"""
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url

from dotenv import load_dotenv

# Load OPENAI_API_KEY from the .env file
load_dotenv()

# One shared model for every stage. temperature=0 keeps output as consistent as possible.
llm = ChatOpenAI(model='gpt-5-nano', temperature=0)

# 1st agent: searches the web
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
    )

#2nd agent: scrapes a page chosen from the search results
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )

# write chain: {topic, research} -> markdown report

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human",
     "Write a detailed research report on the topic below.\n\n"
     "Topic: {topic}\n\n"
     "Research gathered:\n{research}\n\n"
     "Structure the report with: an introduction, key findings (in sections), "
     "a conclusion, and a list of source URLs. Use only the research above; "
     "if it does not cover something, say so instead of guessing.")
])

# StrOutputParser turns the model's message into a plain string
writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain: {report} -> score, strengths, weaknesses, suggestions, verdict
# The fixed output format lets the UI pull out "Score:" and "Verdict:" with a regex.

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict research critic. Review reports honestly and constructively."),
    ("human",
     "Review the research report below.\n\n"
     "Report:\n{report}\n\n"
     "Respond in this format:\n"
     "Score: <1-10>\n"
     "Strengths: <bullet list>\n"
     "Weaknesses: <bullet list: unsupported claims, gaps, unclear writing, missing sources>\n"
     "Suggestions: <specific changes that would improve the report>\n"
     "Verdict: <APPROVE or REVISE>")
])

critic_chain = critic_prompt | llm | StrOutputParser()
