"""
FingguWebSense — FingguPipeline
NEW Feature: Multi-step fetch → filter → analyze → export automation chains.

Instead of running one command at a time, define a pipeline:
  1. Fetch from N channels
  2. Filter by keyword / score / date
  3. Analyze with FingguSentinel
  4. Export to Markdown / JSON / clipboard

Example use-case: "Every morning, fetch AI news from 5 RSS feeds,
filter articles mentioning India, score relevance, save digest.md"

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import json
import time
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Callable

FINGGU_PIPELINE_OUTPUT_DIR = Path.home() / ".finggu-websense" / "pipelines"
FINGGU_PIPELINE_EXPORT_FORMATS = ["markdown", "json", "text"]


@dataclass
class FingguPipelineStep:
    """A single step in a FingguPipeline."""
    step_type: str      # "fetch" | "filter" | "analyze" | "export"
    config: dict = field(default_factory=dict)


@dataclass
class FingguPipelineResult:
    """Result of running a complete pipeline."""
    pipeline_name: str
    steps_completed: int
    steps_failed: int
    items_in: int
    items_out: int
    output_path: Optional[str] = None
    duration_seconds: float = 0.0
    errors: list = field(default_factory=list)

    def finggu_to_dict(self) -> dict:
        return {
            "pipeline_name": self.pipeline_name,
            "steps_completed": self.steps_completed,
            "steps_failed": self.steps_failed,
            "items_in": self.items_in,
            "items_out": self.items_out,
            "output_path": self.output_path,
            "duration_seconds": self.duration_seconds,
            "errors": self.errors,
        }


class FingguPipeline:
    """
    Declarative multi-step data pipeline for web intelligence workflows.

    Usage:
        pipeline = FingguPipeline("morning-digest")
        pipeline.finggu_add_fetch(channel="rss", queries=[
            "https://techcrunch.com/feed/",
            "https://feeds.feedburner.com/venturebeat/SZYF",
        ])
        pipeline.finggu_add_filter(keywords=["India", "AI", "startup"], min_score=0.4)
        pipeline.finggu_add_analyze(topic="Indian AI ecosystem")
        pipeline.finggu_add_export(format="markdown", filename="digest.md")
        result = pipeline.finggu_run(fetch_fn=my_fetch_fn, analyze_fn=my_analyze_fn)
    """

    def __init__(self, name: str):
        self._fingguVar_name = name
        self._fingguVar_steps: list[FingguPipelineStep] = []
        FINGGU_PIPELINE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    def finggu_add_fetch(self, channel: str, queries: list[str]) -> "FingguPipeline":
        self._fingguVar_steps.append(FingguPipelineStep(
            step_type="fetch",
            config={"channel": channel, "queries": queries},
        ))
        return self

    def finggu_add_filter(
        self,
        keywords: list[str] = None,
        min_score: float = 0.0,
        max_items: int = 50,
    ) -> "FingguPipeline":
        self._fingguVar_steps.append(FingguPipelineStep(
            step_type="filter",
            config={"keywords": keywords or [], "min_score": min_score, "max_items": max_items},
        ))
        return self

    def finggu_add_analyze(self, topic: str = "") -> "FingguPipeline":
        self._fingguVar_steps.append(FingguPipelineStep(
            step_type="analyze",
            config={"topic": topic},
        ))
        return self

    def finggu_add_export(
        self,
        format: str = "markdown",
        filename: str = "",
    ) -> "FingguPipeline":
        self._fingguVar_steps.append(FingguPipelineStep(
            step_type="export",
            config={
                "format": format,
                "filename": filename or f"{self._fingguVar_name}_{int(time.time())}.md",
            },
        ))
        return self

    def finggu_run(
        self,
        fetch_fn: Callable[[str, str], Optional[str]],
        analyze_fn: Optional[Callable[[str, str], dict]] = None,
    ) -> FingguPipelineResult:
        """Execute the pipeline. fetch_fn(channel, query) -> str | None."""
        fingguVar_start = time.time()
        result = FingguPipelineResult(pipeline_name=self._fingguVar_name, steps_completed=0, steps_failed=0, items_in=0, items_out=0)
        fingguVar_items: list[dict] = []

        for step in self._fingguVar_steps:
            try:
                if step.step_type == "fetch":
                    fingguVar_items = self._finggu_step_fetch(step.config, fetch_fn)
                    result.items_in = len(fingguVar_items)

                elif step.step_type == "filter":
                    fingguVar_items = self._finggu_step_filter(fingguVar_items, step.config)

                elif step.step_type == "analyze" and analyze_fn:
                    fingguVar_items = self._finggu_step_analyze(fingguVar_items, step.config, analyze_fn)

                elif step.step_type == "export":
                    result.output_path = self._finggu_step_export(fingguVar_items, step.config)

                result.steps_completed += 1
            except Exception as fingguVar_err:
                result.steps_failed += 1
                result.errors.append(f"{step.step_type}: {fingguVar_err}")

        result.items_out = len(fingguVar_items)
        result.duration_seconds = round(time.time() - fingguVar_start, 2)
        return result

    def _finggu_step_fetch(self, config: dict, fetch_fn: Callable) -> list[dict]:
        fingguVar_results = []
        for fingguVar_q in config.get("queries", []):
            fingguVar_content = fetch_fn(config.get("channel", "web"), fingguVar_q)
            if fingguVar_content:
                fingguVar_results.append({
                    "channel": config.get("channel"),
                    "query": fingguVar_q,
                    "content": fingguVar_content,
                    "score": 1.0,
                    "analysis": {},
                })
        return fingguVar_results

    def _finggu_step_filter(self, items: list[dict], config: dict) -> list[dict]:
        fingguVar_keywords = [k.lower() for k in config.get("keywords", [])]
        fingguVar_min_score = config.get("min_score", 0.0)
        fingguVar_max_items = config.get("max_items", 50)
        fingguVar_out = []
        for fingguVar_item in items:
            if fingguVar_item.get("score", 0) < fingguVar_min_score:
                continue
            if fingguVar_keywords:
                fingguVar_text = (fingguVar_item.get("content") or "").lower()
                if not any(kw in fingguVar_text for kw in fingguVar_keywords):
                    continue
            fingguVar_out.append(fingguVar_item)
        return fingguVar_out[:fingguVar_max_items]

    def _finggu_step_analyze(self, items: list[dict], config: dict, analyze_fn: Callable) -> list[dict]:
        for fingguVar_item in items:
            try:
                fingguVar_item["analysis"] = analyze_fn(
                    fingguVar_item.get("content", ""),
                    config.get("topic", ""),
                )
            except Exception:
                pass
        return items

    def _finggu_step_export(self, items: list[dict], config: dict) -> str:
        fingguVar_fmt = config.get("format", "markdown")
        fingguVar_path = FINGGU_PIPELINE_OUTPUT_DIR / config.get("filename", "output.md")
        if fingguVar_fmt == "json":
            fingguVar_path.write_text(json.dumps([i for i in items], indent=2, default=str))
        else:
            fingguVar_lines = [f"# FingguWebSense Pipeline: {self._fingguVar_name}\n"]
            for idx, fingguVar_item in enumerate(items, 1):
                fingguVar_lines.append(f"## {idx}. {fingguVar_item.get('query', 'Item')}")
                if fingguVar_item.get("analysis", {}).get("summary"):
                    fingguVar_lines.append(f"**AI Summary:** {fingguVar_item['analysis']['summary']}")
                fingguVar_lines.append(f"\n{fingguVar_item.get('content', '')[:800]}\n\n---\n")
            fingguVar_path.write_text("\n".join(fingguVar_lines))
        return str(fingguVar_path)
