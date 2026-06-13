"""Thin wrapper around the Groq Chat Completions API used by all reasoning nodes."""

from __future__ import annotations

import json
import time
from typing import Any, Optional

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.utils.logger import get_logger

log = get_logger(__name__)


class GroqService:
    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 0.2,
        max_retries: int = 3,
    ) -> None:
        self.model = model or settings.MODEL_NAME
        self.temperature = temperature
        self.max_retries = max_retries
        self._client = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=self.model,
            temperature=self.temperature,
            max_retries=0,  # we handle retries ourselves
        )

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    def invoke(self, prompt: str, system: Optional[str] = None) -> str:
        """Invoke the LLM and return the textual content."""
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))

        start = time.time()
        response = self._client.invoke(messages)
        duration = time.time() - start
        log.info(
            "groq.invoke model=%s duration=%.2fs tokens~%s",
            self.model,
            duration,
            len(response.content or ""),
        )
        return response.content or ""

    def invoke_json(self, prompt: str, system: Optional[str] = None) -> Any:
        """Invoke the LLM and parse the result as JSON."""
        from app.utils.helpers import extract_json

        content = self.invoke(prompt, system=system)
        return extract_json(content)


groq_service = GroqService()
