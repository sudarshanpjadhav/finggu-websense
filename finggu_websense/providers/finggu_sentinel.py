"""
FingguWebSense — FingguSentinel
NEW Feature: AI-powered content analysis layer.

After any fetch, FingguSentinel can:
  - Extract key facts, people, dates, and entities
  - Score content relevance to a user-defined topic
  - Detect sentiment (positive/neutral/negative)
  - Flag misinformation signals (lacks citations, extreme claims)
  - Summarize in bullet points

Uses a multi-provider AI fallback chain: Gemini → Groq → OpenRouter → Mistral
No single point of failure. Free tiers for all providers.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import os
import json
from typing import Optional

FINGGU_SENTINEL_PROVIDERS = [
    "gemini",
    "groq",
    "openrouter",
    "mistral",
]

FINGGU_SENTINEL_MAX_TOKENS = 2048
FINGGU_SENTINEL_PROMPT_VERSION = "v1"


class FingguSentinelResult:
    """Structured analysis output from FingguSentinel."""

    def __init__(self):
        self.summary: str = ""
        self.entities: list[str] = []
        self.key_facts: list[str] = []
        self.sentiment: str = "neutral"      # positive | neutral | negative
        self.relevance_score: float = 0.0    # 0.0 - 1.0
        self.credibility_flags: list[str] = []
        self.provider_used: str = ""
        self.analysis_error: Optional[str] = None

    def finggu_to_dict(self) -> dict:
        return {
            "summary": self.summary,
            "entities": self.entities,
            "key_facts": self.key_facts,
            "sentiment": self.sentiment,
            "relevance_score": self.relevance_score,
            "credibility_flags": self.credibility_flags,
            "provider_used": self.provider_used,
            "analysis_error": self.analysis_error,
        }

    def finggu_to_markdown(self) -> str:
        fingguVar_lines = [
            f"### FingguSentinel Analysis",
            f"**Summary:** {self.summary}",
            f"**Sentiment:** {self.sentiment}",
            f"**Relevance:** {self.relevance_score:.0%}",
        ]
        if self.key_facts:
            fingguVar_lines.append("\n**Key Facts:**")
            fingguVar_lines += [f"- {f}" for f in self.key_facts]
        if self.entities:
            fingguVar_lines.append(f"\n**Entities:** {', '.join(self.entities)}")
        if self.credibility_flags:
            fingguVar_lines.append("\n⚠️ **Credibility Flags:**")
            fingguVar_lines += [f"- {f}" for f in self.credibility_flags]
        return "\n".join(fingguVar_lines)


class FingguSentinel:
    """
    Plugs into any FingguWebSense fetch result and analyzes its content.

    Usage:
        sentinel = FingguSentinel(topic="AI regulation in India")
        result = sentinel.finggu_analyze(content="...fetched text...")
        print(result.finggu_to_markdown())
    """

    def __init__(self, topic: str = "", providers: list = None):
        self._fingguVar_topic = topic
        self._fingguVar_providers = providers or FINGGU_SENTINEL_PROVIDERS

    def finggu_analyze(self, content: str) -> FingguSentinelResult:
        """
        Analyze content using the first available AI provider.
        Falls back through the provider chain automatically.
        """
        result = FingguSentinelResult()
        fingguVar_prompt = self._finggu_build_prompt(content)

        for fingguVar_provider in self._fingguVar_providers:
            fingguVar_fn = getattr(self, f"_finggu_call_{fingguVar_provider}", None)
            if fingguVar_fn is None:
                continue
            try:
                fingguVar_raw = fingguVar_fn(fingguVar_prompt)
                if fingguVar_raw:
                    self._finggu_parse_response(fingguVar_raw, result)
                    result.provider_used = fingguVar_provider
                    return result
            except Exception:
                continue

        result.analysis_error = "All AI providers failed or unavailable."
        return result

    def _finggu_build_prompt(self, content: str) -> str:
        fingguVar_topic_hint = (
            f"The user is researching: '{self._fingguVar_topic}'.\n" if self._fingguVar_topic else ""
        )
        return (
            f"{fingguVar_topic_hint}"
            f"Analyze the following content and return ONLY valid JSON with these fields:\n"
            f"- summary (string, 2-3 sentences)\n"
            f"- entities (array of named people, orgs, places)\n"
            f"- key_facts (array of up to 5 factual claims)\n"
            f"- sentiment (one of: positive, neutral, negative)\n"
            f"- relevance_score (float 0.0-1.0 relative to topic)\n"
            f"- credibility_flags (array of concern strings, or empty array)\n\n"
            f"Content:\n{content[:3000]}"
        )

    def _finggu_parse_response(self, raw: str, result: FingguSentinelResult) -> None:
        try:
            fingguVar_cleaned = raw.strip().lstrip("```json").rstrip("```").strip()
            fingguVar_data = json.loads(fingguVar_cleaned)
            result.summary = fingguVar_data.get("summary", "")
            result.entities = fingguVar_data.get("entities", [])
            result.key_facts = fingguVar_data.get("key_facts", [])
            result.sentiment = fingguVar_data.get("sentiment", "neutral")
            result.relevance_score = float(fingguVar_data.get("relevance_score", 0.0))
            result.credibility_flags = fingguVar_data.get("credibility_flags", [])
        except Exception:
            result.summary = raw[:500]

    # ── Provider Stubs (wire up your API keys via env vars) ──────────────────

    def _finggu_call_gemini(self, prompt: str) -> Optional[str]:
        """Call Google Gemini via free REST API."""
        fingguVar_key = os.environ.get("FINGGU_GEMINI_KEY") or os.environ.get("GEMINI_API_KEY")
        if not fingguVar_key:
            return None
        import urllib.request
        fingguVar_url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-1.5-flash:generateContent?key={fingguVar_key}"
        )
        fingguVar_body = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}]
        }).encode()
        req = urllib.request.Request(
            fingguVar_url, data=fingguVar_body, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            fingguVar_resp = json.loads(resp.read())
        return fingguVar_resp["candidates"][0]["content"]["parts"][0]["text"]

    def _finggu_call_groq(self, prompt: str) -> Optional[str]:
        """Call Groq LLaMA via free tier."""
        fingguVar_key = os.environ.get("FINGGU_GROQ_KEY") or os.environ.get("GROQ_API_KEY")
        if not fingguVar_key:
            return None
        import urllib.request
        fingguVar_body = json.dumps({
            "model": "llama3-8b-8192",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": FINGGU_SENTINEL_MAX_TOKENS,
        }).encode()
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=fingguVar_body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {fingguVar_key}"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            fingguVar_resp = json.loads(resp.read())
        return fingguVar_resp["choices"][0]["message"]["content"]

    def _finggu_call_openrouter(self, prompt: str) -> Optional[str]:
        """Call OpenRouter free tier (mistral-7b-instruct)."""
        fingguVar_key = os.environ.get("FINGGU_OPENROUTER_KEY") or os.environ.get("OPENROUTER_API_KEY")
        if not fingguVar_key:
            return None
        import urllib.request
        fingguVar_body = json.dumps({
            "model": "mistralai/mistral-7b-instruct:free",
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=fingguVar_body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {fingguVar_key}",
                "HTTP-Referer": "https://finggu.com",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            fingguVar_resp = json.loads(resp.read())
        return fingguVar_resp["choices"][0]["message"]["content"]

    def _finggu_call_mistral(self, prompt: str) -> Optional[str]:
        """Call Mistral AI API."""
        fingguVar_key = os.environ.get("FINGGU_MISTRAL_KEY") or os.environ.get("MISTRAL_API_KEY")
        if not fingguVar_key:
            return None
        import urllib.request
        fingguVar_body = json.dumps({
            "model": "mistral-small-latest",
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(
            "https://api.mistral.ai/v1/chat/completions",
            data=fingguVar_body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {fingguVar_key}",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            fingguVar_resp = json.loads(resp.read())
        return fingguVar_resp["choices"][0]["message"]["content"]
