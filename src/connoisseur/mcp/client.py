from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp.client import Client, PythonStdioTransport
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from connoisseur.llm import get_llm

SERVER_SCRIPT = str(Path(__file__).resolve().parent / "server.py")

SYSTEM_PROMPT = """You are a restaurant assistant for California dining.
        Use tools for facts. Do not invent restaurant data.
        Available tools cover lookup, vibe search, reviews, recipes, and semantic search."""


class MCPAskClient:
    async def ask(self, user_message: str, history: list[dict[str, str]]) -> str:
        """
        Answers one turn via the MCP server tools and a tool-calling LLM

        - starts the stdio MCP server
        - maps its tools to the LLM
        - replays history 
        - keeps looping with tool calls until the model returns plain text
        """
        transport = PythonStdioTransport(script_path=SERVER_SCRIPT)
        async with Client(transport) as client:
            mcp_tools = await client.list_tools()
            openai_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description or "",
                        "parameters": t.inputSchema,
                    },
                }
                for t in mcp_tools
            ]
            llm = get_llm().bind_tools_from_schema(openai_tools)

            messages: list[Any] = [SystemMessage(content=SYSTEM_PROMPT)]
            for msg in history:
                role = msg.get("role")
                content = msg.get("content", "")
                if role == "user":
                    messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    messages.append(AIMessage(content=content))

            messages.append(HumanMessage(content=user_message))

            for _ in range(8):
                response = await llm.ainvoke(messages)
                messages.append(response)
                if not getattr(response, "tool_calls", None):
                    return _text(response)
                for tool_call in response.tool_calls:
                    result = await client.call_tool(
                        tool_call["name"], tool_call["args"]
                    )
                    tool_output = " ".join(
                        item.text if hasattr(item, "text") else str(item)
                        for item in (result.content or [])
                    )
                    messages.append(
                        ToolMessage(
                            content=tool_output or "(empty)",
                            tool_call_id=tool_call["id"],
                        )
                    )
            return "Could not complete the request."


def _text(response: Any) -> str:
    content = response.content
    if isinstance(content, list):
        return " ".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in content
        )
    return str(content)