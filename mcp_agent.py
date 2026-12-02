"""An MCP client: a model picks tools that it learns about from the weather server."""

import asyncio
import sys
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import llm

SERVER = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).resolve().parent / "mcp_weather.py")],
)


@asynccontextmanager
async def connect():
    """Start the server and open a session with it."""
    # A notebook replaces sys.stderr with an object a child program cannot write to.
    async with stdio_client(SERVER, errlog=sys.__stderr__) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def list_tools() -> list:
    async with connect() as session:
        return (await session.list_tools()).tools


def as_llm_tool(tool) -> dict:
    """Turn a tool from the server into the shape the model expects."""
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        },
    }


async def ask(question: str, max_rounds: int = 5) -> str:
    system = (
        f"You are a travel helper. Today is {date.today():%A %d %B %Y}. "
        "Use the tools for weather facts, and say that they are sample data."
    )
    async with connect() as session:
        tools = [as_llm_tool(tool) for tool in (await session.list_tools()).tools]
        messages = [{"role": "user", "content": question}]
        print(f"Question: {question}")
        for _ in range(max_rounds):
            reply = llm.chat(messages=messages, system=system, tools=tools)
            messages.append(reply.message)
            if not reply.tool_calls:
                print(f"Answer: {reply.text}")
                return reply.text
            for call in reply.tool_calls:
                result = await session.call_tool(call.name, call.args)
                text = "\n".join(part.text for part in result.content if part.type == "text")
                print(f"Called {call.name} with {call.args}")
                print(f"The server sent: {text}")
                messages.append(llm.tool_result(call, text))
    print("Stopped: too many rounds.")
    return ""


if __name__ == "__main__":
    asyncio.run(ask("What is the weather in Berlin today?"))
