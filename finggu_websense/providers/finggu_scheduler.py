"""
FingguWebSense — FingguScheduler
NEW Feature: Background feed watcher + scheduled intelligence jobs.

Monitors RSS feeds, Twitter searches, Reddit threads, and GitHub repos
for updates. Writes structured diffs to ~/.finggu-websense/feed/ so your
agent can pick up "what changed since last check" without re-fetching everything.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import json
import time
import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import Callable, Optional

FINGGU_FEED_DIR = Path.home() / ".finggu-websense" / "feed"
FINGGU_SCHEDULE_DB = Path.home() / ".finggu-websense" / "schedule.json"
FINGGU_MIN_INTERVAL_SECONDS = 300   # Never poll faster than every 5 minutes


@dataclass
class FingguWatchJob:
    """A single scheduled watch job."""
    job_id: str
    channel: str
    query: str
    interval_seconds: int
    label: str = ""
    last_run: float = 0.0
    last_hash: str = ""
    run_count: int = 0
    enabled: bool = True

    def finggu_is_due(self) -> bool:
        return self.enabled and (time.time() - self.last_run) >= self.interval_seconds

    def finggu_to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "channel": self.channel,
            "query": self.query,
            "interval_seconds": self.interval_seconds,
            "label": self.label,
            "last_run": self.last_run,
            "last_hash": self.last_hash,
            "run_count": self.run_count,
            "enabled": self.enabled,
        }

    @classmethod
    def finggu_from_dict(cls, d: dict) -> "FingguWatchJob":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class FingguFeedUpdate:
    """An update detected by a watch job."""
    job_id: str
    channel: str
    query: str
    label: str
    detected_at: float = field(default_factory=time.time)
    content: str = ""
    previous_hash: str = ""
    new_hash: str = ""
    is_new: bool = True

    def finggu_to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "channel": self.channel,
            "query": self.query,
            "label": self.label,
            "detected_at": self.detected_at,
            "content": self.content,
            "previous_hash": self.previous_hash,
            "new_hash": self.new_hash,
            "is_new": self.is_new,
        }


class FingguScheduler:
    """
    Lightweight job scheduler for periodic content monitoring.

    Usage:
        scheduler = FingguScheduler()
        scheduler.finggu_add_job(
            channel="rss",
            query="https://feeds.feedburner.com/TechCrunch",
            interval_seconds=1800,
            label="TechCrunch feed"
        )
        # Run from cron or a background loop:
        updates = scheduler.finggu_run_due_jobs(fetch_fn=my_fetch_function)
    """

    def __init__(self):
        FINGGU_FEED_DIR.mkdir(parents=True, exist_ok=True)
        self._fingguVar_jobs: dict[str, FingguWatchJob] = {}
        self._finggu_load_jobs()

    def _finggu_load_jobs(self) -> None:
        if FINGGU_SCHEDULE_DB.exists():
            try:
                fingguVar_raw = json.loads(FINGGU_SCHEDULE_DB.read_text())
                for fingguVar_jd in fingguVar_raw.get("jobs", []):
                    job = FingguWatchJob.finggu_from_dict(fingguVar_jd)
                    self._fingguVar_jobs[job.job_id] = job
            except Exception:
                pass

    def _finggu_save_jobs(self) -> None:
        FINGGU_SCHEDULE_DB.write_text(
            json.dumps(
                {"jobs": [j.finggu_to_dict() for j in self._fingguVar_jobs.values()]},
                indent=2,
            )
        )

    def finggu_add_job(
        self,
        channel: str,
        query: str,
        interval_seconds: int = 3600,
        label: str = "",
    ) -> FingguWatchJob:
        """Add a new watch job. Returns the created job."""
        interval_seconds = max(interval_seconds, FINGGU_MIN_INTERVAL_SECONDS)
        fingguVar_id = hashlib.sha256(f"{channel}:{query}".encode()).hexdigest()[:12]
        job = FingguWatchJob(
            job_id=fingguVar_id,
            channel=channel,
            query=query,
            interval_seconds=interval_seconds,
            label=label or f"{channel}: {query[:40]}",
        )
        self._fingguVar_jobs[fingguVar_id] = job
        self._finggu_save_jobs()
        return job

    def finggu_remove_job(self, job_id: str) -> bool:
        if job_id in self._fingguVar_jobs:
            del self._fingguVar_jobs[job_id]
            self._finggu_save_jobs()
            return True
        return False

    def finggu_list_jobs(self) -> list[FingguWatchJob]:
        return list(self._fingguVar_jobs.values())

    def finggu_run_due_jobs(
        self,
        fetch_fn: Callable[[str, str], Optional[str]],
    ) -> list[FingguFeedUpdate]:
        """
        Check all due jobs, call fetch_fn(channel, query) for each,
        detect content changes, save updates to feed dir.
        Returns list of FingguFeedUpdate for new/changed content.
        """
        fingguVar_updates: list[FingguFeedUpdate] = []
        for job in self._fingguVar_jobs.values():
            if not job.finggu_is_due():
                continue
            try:
                fingguVar_content = fetch_fn(job.channel, job.query)
                if fingguVar_content is None:
                    continue
                fingguVar_new_hash = hashlib.sha256(fingguVar_content.encode()).hexdigest()[:16]
                fingguVar_changed = fingguVar_new_hash != job.last_hash
                if fingguVar_changed:
                    update = FingguFeedUpdate(
                        job_id=job.job_id,
                        channel=job.channel,
                        query=job.query,
                        label=job.label,
                        content=fingguVar_content,
                        previous_hash=job.last_hash,
                        new_hash=fingguVar_new_hash,
                        is_new=job.last_hash == "",
                    )
                    fingguVar_updates.append(update)
                    fingguVar_out_path = FINGGU_FEED_DIR / f"{job.job_id}_latest.json"
                    fingguVar_out_path.write_text(json.dumps(update.finggu_to_dict(), indent=2))
                job.last_run = time.time()
                job.last_hash = fingguVar_new_hash
                job.run_count += 1
            except Exception:
                pass
        self._finggu_save_jobs()
        return fingguVar_updates
