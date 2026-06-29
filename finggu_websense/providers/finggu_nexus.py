"""
FingguWebSense — FingguNexus
NEW Feature: Multi-channel parallel intelligence aggregator.

Fire queries at multiple channels simultaneously and get a unified
merged result. Perfect for: "Research X using Twitter + Reddit + Web + GitHub at once"
without writing a loop.

Uses Python threading for true parallelism within the same process.
Each channel runs in isolation — one failure never blocks the others.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import time
import threading
from dataclasses import dataclass, field
from typing import Callable, Optional

FINGGU_NEXUS_DEFAULT_TIMEOUT = 45
FINGGU_NEXUS_MAX_PARALLEL = 8


@dataclass
class FingguNexusQuery:
    """A single query targeting one channel."""
    channel: str
    query: str
    weight: float = 1.0     # How much this channel's result matters (for ranking)
    label: str = ""


@dataclass
class FingguNexusResult:
    """Aggregated result from a multi-channel Nexus query."""
    topic: str
    results: list = field(default_factory=list)
    failed_channels: list = field(default_factory=list)
    total_duration_ms: float = 0.0
    channel_durations: dict = field(default_factory=dict)

    def finggu_to_markdown(self) -> str:
        fingguVar_lines = [
            f"# FingguNexus Report: {self.topic}",
            f"*{len(self.results)} sources · {self.total_duration_ms:.0f}ms total*",
            "",
        ]
        for idx, fingguVar_r in enumerate(self.results, 1):
            fingguVar_lines += [
                f"## [{fingguVar_r['channel'].upper()}] {fingguVar_r.get('label', fingguVar_r['query'])}",
                fingguVar_r.get("content", "*(no content)*")[:1000],
                "",
            ]
        if self.failed_channels:
            fingguVar_lines.append(f"*Failed channels: {', '.join(self.failed_channels)}*")
        return "\n".join(fingguVar_lines)

    def finggu_to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "results": self.results,
            "failed_channels": self.failed_channels,
            "total_duration_ms": self.total_duration_ms,
            "channel_durations": self.channel_durations,
        }


class FingguNexus:
    """
    Fires queries at multiple channels in parallel and returns a unified result.

    Usage:
        nexus = FingguNexus(fetch_fn=my_fetch_function)
        result = nexus.finggu_query(
            topic="India AI startup scene 2025",
            queries=[
                FingguNexusQuery(channel="twitter", query="India AI startup 2025"),
                FingguNexusQuery(channel="reddit", query="India AI startup"),
                FingguNexusQuery(channel="web", query="https://techcrunch.com/tag/india/"),
                FingguNexusQuery(channel="github", query="india AI 2025"),
            ]
        )
        print(result.finggu_to_markdown())
    """

    def __init__(
        self,
        fetch_fn: Callable[[str, str], Optional[str]],
        timeout: int = FINGGU_NEXUS_DEFAULT_TIMEOUT,
    ):
        self._fingguVar_fetch_fn = fetch_fn
        self._fingguVar_timeout = timeout

    def finggu_query(
        self,
        topic: str,
        queries: list[FingguNexusQuery],
    ) -> FingguNexusResult:
        """Execute all queries in parallel and aggregate results."""
        fingguVar_result = FingguNexusResult(topic=topic)
        fingguVar_start = time.time()
        fingguVar_lock = threading.Lock()

        def fingguFn_fetch_one(q: FingguNexusQuery):
            fingguVar_t0 = time.time()
            try:
                fingguVar_content = self._fingguVar_fetch_fn(q.channel, q.query)
                fingguVar_duration = round((time.time() - fingguVar_t0) * 1000, 1)
                if fingguVar_content:
                    with fingguVar_lock:
                        fingguVar_result.results.append({
                            "channel": q.channel,
                            "query": q.query,
                            "label": q.label or q.query[:50],
                            "content": fingguVar_content,
                            "weight": q.weight,
                            "duration_ms": fingguVar_duration,
                        })
                        fingguVar_result.channel_durations[q.channel] = fingguVar_duration
                else:
                    with fingguVar_lock:
                        fingguVar_result.failed_channels.append(q.channel)
            except Exception:
                with fingguVar_lock:
                    fingguVar_result.failed_channels.append(q.channel)

        fingguVar_threads = []
        for fingguVar_q in queries[:FINGGU_NEXUS_MAX_PARALLEL]:
            t = threading.Thread(target=fingguFn_fetch_one, args=(fingguVar_q,), daemon=True)
            fingguVar_threads.append(t)
            t.start()

        for t in fingguVar_threads:
            t.join(timeout=self._fingguVar_timeout)

        # Sort by weight desc, then duration asc
        fingguVar_result.results.sort(key=lambda r: (-r.get("weight", 1), r.get("duration_ms", 9999)))
        fingguVar_result.total_duration_ms = round((time.time() - fingguVar_start) * 1000, 1)
        return fingguVar_result

    def finggu_quick(self, topic: str, channels: list[str]) -> FingguNexusResult:
        """Shorthand: search same topic across multiple channels at once."""
        fingguVar_queries = [FingguNexusQuery(channel=ch, query=topic) for ch in channels]
        return self.finggu_query(topic=topic, queries=fingguVar_queries)
