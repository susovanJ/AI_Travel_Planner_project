import asyncio
import os
import sys

from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

# So that app.py can import the "tools" folder
ROOT = Path(__file__).resolve().parent.parent   # the project folder
sys.path.append(str(ROOT))

from agent.system_prompt import SYSTEM_PROMPT

load_dotenv()


async def ask_agent(messages):
    client = MultiServerMCPClient({
        "travel": {
            "command": sys.executable,
            "args": [str(ROOT / "mcp" / "mcp_server.py")],
            "transport": "stdio",
            "env": dict(os.environ)   # send the API keys to the MCP server
        }
    })

    # one MCP server process for the whole question
    async with client.session("travel") as session:
        tools = await load_mcp_tools(session)

        llm = ChatOpenAI(
            model="gpt-4.1-mini", 
            temperature=0
        )

        agent = create_agent(
            model=llm, 
            tools=tools, 
            system_prompt=SYSTEM_PROMPT + f"\nToday is {date.today()}."
        )

        response = await agent.ainvoke(
            {
                "messages": messages
            }
        )
    return response["messages"]


def run_agent(messages):
    """Used by the UI: give the chat history, get the updated history."""
    # on Windows this is a Proactor loop by default; it is not closed on purpose
    loop = asyncio.new_event_loop()
    return loop.run_until_complete(ask_agent(messages))