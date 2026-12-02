"""LIVE GENERATIVE AI FRAMEWORK (starter): provider-agnostic LLM calls with cost and safety controls.

Disabled by default. Nothing here sends data anywhere unless TALENTIQ_LLM_PROVIDER is set AND TALENTIQ_LLM_ENABLED=1.
Providers:
  * "anthropic"  - Claude via the official SDK (ANTHROPIC_API_KEY). Paid: needs team approval before use.
  * "openai_compat" - any OpenAI-compatible endpoint, e.g. a free local Ollama server (TALENTIQ_LLM_BASE_URL=http://localhost:11434/v1).
  * "mock"       - deterministic offline provider for tests and demos.
Controls: per-process call budget (TALENTIQ_LLM_MAX_CALLS, default 20), max output tokens, prompt logging without data values,
dry-run mode (TALENTIQ_LLM_DRY_RUN=1 prints the request instead of sending it), aggregate-only payload guard.
Status: framework + mock provider are tested; real providers are implemented but NOT executed in this build (no key/approval).
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

from .log import get_logger

log = get_logger("llm")
EMPLOYEE_ID_PATTERN = re.compile(r"\b(employee_number|employee_key|EmployeeNumber)\b", re.I)


class LLMDisabled(RuntimeError):
    pass


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class LLMConfig:
    provider: str = field(default_factory=lambda: os.environ.get("TALENTIQ_LLM_PROVIDER", "none"))
    enabled: bool = field(default_factory=lambda: os.environ.get("TALENTIQ_LLM_ENABLED") == "1")
    model: str = field(default_factory=lambda: os.environ.get("TALENTIQ_LLM_MODEL", ""))
    base_url: str = field(default_factory=lambda: os.environ.get("TALENTIQ_LLM_BASE_URL", ""))
    max_calls: int = field(default_factory=lambda: int(os.environ.get("TALENTIQ_LLM_MAX_CALLS", "20")))
    max_tokens: int = field(default_factory=lambda: int(os.environ.get("TALENTIQ_LLM_MAX_TOKENS", "600")))
    dry_run: bool = field(default_factory=lambda: os.environ.get("TALENTIQ_LLM_DRY_RUN") == "1")


class LLMClient:
    def __init__(self, cfg: LLMConfig | None = None, transport=None):
        self.cfg = cfg or LLMConfig()
        self.calls = 0
        self._transport = transport  # injectable for tests

    def _guard(self, system: str, messages: list[dict]):
        if not self.cfg.enabled or self.cfg.provider in ("", "none"):
            raise LLMDisabled("LLM disabled: set TALENTIQ_LLM_PROVIDER and TALENTIQ_LLM_ENABLED=1 (approval required for paid providers)")
        if self.calls >= self.cfg.max_calls:
            raise BudgetExceeded(f"call budget of {self.cfg.max_calls} reached")
        payload = system + json.dumps(messages)
        if EMPLOYEE_ID_PATTERN.search(payload):
            raise ValueError("payload appears to contain employee identifiers; only aggregate data may be sent to an LLM")

    def complete(self, system: str, messages: list[dict]) -> str:
        self._guard(system, messages)
        self.calls += 1
        log.info("llm call %s/%s provider=%s model=%s chars=%s", self.calls, self.cfg.max_calls, self.cfg.provider, self.cfg.model,
                 len(system) + sum(len(str(m.get("content", ""))) for m in messages))
        if self.cfg.dry_run:
            return json.dumps({"dry_run": True, "provider": self.cfg.provider, "system": system[:200], "messages": messages})[:2000]
        if self._transport:
            return self._transport(system, messages, self.cfg)
        if self.cfg.provider == "mock":
            return "MOCK: " + str(messages[-1].get("content", ""))[:200]
        if self.cfg.provider == "anthropic":
            import anthropic  # optional dependency
            client = anthropic.Anthropic()
            r = client.messages.create(model=self.cfg.model or "claude-haiku-4-5", max_tokens=self.cfg.max_tokens, system=system, messages=messages)
            return "".join(getattr(b, "text", "") for b in r.content)
        if self.cfg.provider == "openai_compat":
            import urllib.request
            body = {"model": self.cfg.model, "max_tokens": self.cfg.max_tokens, "messages": [{"role": "system", "content": system}] + messages}
            req = urllib.request.Request(self.cfg.base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("TALENTIQ_LLM_API_KEY", "none")})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read())["choices"][0]["message"]["content"]
        raise ValueError(f"unknown provider {self.cfg.provider}")


GROUNDED_SYSTEM = ("You are TalentIQ's workforce analytics assistant. Use ONLY the numbered context passages and tool results provided. "
                   "Cite passages as [n]. Never invent numbers. State associations, not causes. Never discuss individual employees or "
                   "recommend adverse employment actions. If the context is insufficient, say so.")


def grounded_answer(question: str, passages: list[str], client: LLMClient | None = None) -> dict:
    """RAG synthesis helper (starter). Rejects answers with numbers absent from the passages or citations out of range."""
    client = client or LLMClient()
    ctx = "\n\n".join(f"[{i + 1}] {p}" for i, p in enumerate(passages))
    text = client.complete(GROUNDED_SYSTEM, [{"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"}])
    nums_ctx = set(re.findall(r"\d+(?:\.\d+)?", ctx + question))
    bad = [n for n in re.findall(r"(?<![\[\w])\d+(?:\.\d+)?(?!\])", text) if n not in nums_ctx]
    cites = [int(c) for c in re.findall(r"\[(\d+)\]", text)]
    if bad or any(c < 1 or c > len(passages) for c in cites):
        return {"status": "rejected", "reason": {"untraceable_numbers": bad, "bad_citations": [c for c in cites if c < 1 or c > len(passages)]}}
    return {"status": "answered", "answer": text, "citations": sorted(set(cites))}
