from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import Any, Sequence, Type

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential

from connoisseur import config


class LLMClient:
    def __init__(self) -> None:
        self._chat = None
        self._vision = None

    def _build_chat_model(self):
        provider = config.LLM_PROVIDER
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=config.OPENAI_MODEL,
                api_key=config.OPENAI_API_KEY or None,
                temperature=0.3,
            )
        if provider == "anthropic":
            from langchain_anthropic import ChatAnthropic

            return ChatAnthropic(
                model=config.ANTHROPIC_MODEL,
                api_key=config.ANTHROPIC_API_KEY or None,
                temperature=0.3,
            )
        if provider == "watsonx":
            from langchain_ibm import ChatWatsonx

            return ChatWatsonx(
                model_id=config.WATSONX_MODEL,
                url=config.WATSONX_URL,
                project_id=config.WATSONX_PROJECT_ID,
                apikey=config.WATSONX_API_KEY or None,
                params={"temperature": 0.3},
            )
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")

    def _build_vision_model(self):
        provider = config.LLM_PROVIDER
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=config.OPENAI_VISION_MODEL,
                api_key=config.OPENAI_API_KEY or None,
                temperature=0,
            )
        if provider == "anthropic":
            from langchain_anthropic import ChatAnthropic

            return ChatAnthropic(
                model=config.ANTHROPIC_MODEL,
                api_key=config.ANTHROPIC_API_KEY or None,
                temperature=0,
            )
        if provider == "watsonx":
            from langchain_ibm import ChatWatsonx

            return ChatWatsonx(
                model_id=config.WATSONX_MODEL,
                url=config.WATSONX_URL,
                project_id=config.WATSONX_PROJECT_ID,
                apikey=config.WATSONX_API_KEY or None,
                params={"temperature": 0, "max_tokens": 400},
            )
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")

    @property
    def chat_model(self):
        if self._chat is None:
            self._chat = self._build_chat_model()
        return self._chat

    @property
    def vision_model(self):
        if self._vision is None:
            self._vision = self._build_vision_model()
        return self._vision

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def complete(self, messages: Sequence[dict[str, Any]]) -> str:
        lc = self._to_langchain_messages(messages)
        response = self.chat_model.invoke(lc)
        return self._content_str(response)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def complete_json(
        self, messages: Sequence[dict[str, Any]], expected_schema: Type[BaseModel]
    ) -> BaseModel:
        raw = self.complete(messages)
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        try:
            return expected_schema.model_validate_json(text)
        except ValidationError:
            repair = self.complete(
                [
                    {
                        "role": "system",
                        "content": "Return only valid JSON matching the requested schema.",
                    },
                    {
                        "role": "user",
                        "content": f"Fix this JSON:\n{text}",
                    },
                ]
            )
            fixed = repair.strip().removeprefix("```json").removesuffix("```").strip()
            return expected_schema.model_validate_json(fixed)

    def bind_tools(self, tools: list[BaseTool]):
        return self.chat_model.bind_tools(tools)

    def bind_tools_from_schema(self, openai_tools: list[dict[str, Any]]):
        return self.chat_model.bind_tools(openai_tools)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def caption_image(
        self, system: str, prompt: str, image_path: str | Path
    ) -> str:
        path = Path(image_path)
        mime, _ = mimetypes.guess_type(str(path))
        mime = mime or "image/png"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        url = f"data:{mime};base64,{data}"
        if config.LLM_PROVIDER == "anthropic":
            msg = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": url},
                    },
                ]
            )
        else:
            msg = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": url}},
                ]
            )
        response = self.vision_model.invoke([SystemMessage(content=system), msg])
        return self._content_str(response)

    @staticmethod
    def _content_str(response: Any) -> str:
        content = response.content
        if isinstance(content, list):
            return "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            )
        return str(content)

    @staticmethod
    def _to_langchain_messages(
        messages: Sequence[dict[str, Any]],
    ) -> list[BaseMessage]:
        out: list[BaseMessage] = []
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            if role == "system":
                out.append(SystemMessage(content=content))
            elif role == "assistant":
                out.append(AIMessage(content=content))
            elif role == "tool":
                out.append(
                    ToolMessage(
                        content=content,
                        tool_call_id=m.get("tool_call_id", ""),
                    )
                )
            else:
                out.append(HumanMessage(content=content))
        return out


_llm: LLMClient | None = None


def get_llm() -> LLMClient:
    global _llm
    if _llm is None:
        _llm = LLMClient()
    return _llm

