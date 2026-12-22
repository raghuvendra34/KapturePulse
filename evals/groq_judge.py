"""Custom DeepEval LLM-as-a-judge wrapper backed by the official Groq SDK."""

from __future__ import annotations

import json
import os
import re
import time
from typing import Optional, Type, Union

from deepeval.models import DeepEvalBaseLLM
from groq import AsyncGroq, Groq
from pydantic import BaseModel

DEFAULT_GROQ_JUDGE_MODEL = os.environ.get("GROQ_EVAL_MODEL", "openai/gpt-oss-120b")
FALLBACK_GROQ_MODELS = (
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
)


def _extract_json_block(text: str) -> str:
    """Strip markdown fences or surrounding prose to isolate a JSON object."""
    stripped = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", stripped)
    if fence:
        return fence.group(1).strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end != -1 and end > start:
        return stripped[start : end + 1]
    return stripped


class GroqJudge(DeepEvalBaseLLM):
    """DeepEvalBaseLLM adapter for Groq chat completions with JSON schema & RPD rotation."""

    def __init__(
        self,
        model_name: str = DEFAULT_GROQ_JUDGE_MODEL,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
        max_retries: int = 4,
        allow_model_rotation: bool = True,
    ):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY is not set. Add GROQ_API_KEY=\"gsk_...\" to KapturePulse/.env or export it."
            )
        self.temperature = temperature
        self.max_retries = max_retries
        self.allow_model_rotation = allow_model_rotation
        self.models_used: set[str] = {model_name}
        self._client = Groq(api_key=self.api_key)
        self._async_client = AsyncGroq(api_key=self.api_key)
        super().__init__(model=model_name)

    def load_model(self):
        return self._client

    def _build_messages(self, prompt: str, schema: Optional[Type[BaseModel]] = None) -> list[dict]:
        if schema is None:
            return [{"role": "user", "content": prompt}]
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        sys_msg = (
            "You are a strict evaluation judge. Respond ONLY with a single valid JSON object "
            "that conforms exactly to the provided JSON schema. No markdown fences, no extra text.\n"
            f"JSON Schema:\n{schema_json}"
        )
        return [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ]

    def _parse_response(self, content: str, schema: Optional[Type[BaseModel]] = None) -> Union[str, BaseModel]:
        if schema is None:
            return content
        raw = _extract_json_block(content)
        return schema.model_validate_json(raw)

    def _rotate_model(self) -> bool:
        if not self.allow_model_rotation:
            return False
        for candidate in FALLBACK_GROQ_MODELS:
            if candidate not in self.models_used:
                print(f"   [GroqJudge] Daily RPD hit on {self.model_name}; rotating to {candidate}")
                self.model_name = candidate
                self.models_used.add(candidate)
                return True
        return False

    def generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ) -> Union[str, BaseModel]:
        messages = self._build_messages(prompt, schema)
        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries + len(FALLBACK_GROQ_MODELS)):
            kwargs: dict = {
                "model": self.model_name,
                "messages": messages,
                "temperature": self.temperature,
            }
            if schema is not None:
                kwargs["response_format"] = {"type": "json_object"}
            try:
                resp = self._client.chat.completions.create(**kwargs)
                content = resp.choices[0].message.content or ""
                return self._parse_response(content, schema)
            except Exception as exc:
                last_err = exc
                msg = str(exc).lower()
                is_rpd = "requests per day" in msg or "(rpd)" in msg
                if is_rpd and self._rotate_model():
                    continue
                is_rate_limit = "429" in msg or "rate" in msg or "limit" in msg
                wait = (2.0 ** min(attempt, 3)) * (2.0 if is_rate_limit else 0.5)
                if attempt < self.max_retries - 1:
                    time.sleep(wait)
                    continue
                raise last_err
        raise RuntimeError(f"GroqJudge failed: {last_err}")

    async def a_generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ) -> Union[str, BaseModel]:
        return self.generate(prompt, schema=schema)

    def get_model_name(self) -> str:
        used = ", ".join(sorted(self.models_used))
        return f"Groq ({used})"
