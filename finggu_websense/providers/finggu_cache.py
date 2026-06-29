"""
FingguWebSense — FingguCacheLayer
NEW Feature: Intelligent result caching to avoid redundant fetches.

Stores fetch results locally with TTL. Dramatically reduces API calls
when agent re-requests the same URL/query within a session or across runs.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import json
import hashlib
import time
from pathlib import Path
from typing import Optional

FINGGU_CACHE_DIR = Path.home() / ".finggu-websense" / "cache"
FINGGU_CACHE_DEFAULT_TTL = 3600       # 1 hour default
FINGGU_CACHE_MAX_SIZE_MB = 100        # Max cache size before pruning
FINGGU_CACHE_VERSION = "1"


class FingguCacheKey:
    """Generates deterministic cache keys from channel + query parameters."""

    @staticmethod
    def finggu_make(channel: str, query: str, params: dict = None) -> str:
        fingguVar_raw = f"{channel}:{query}:{json.dumps(params or {}, sort_keys=True)}"
        return hashlib.sha256(fingguVar_raw.encode()).hexdigest()[:32]


class FingguCacheEntry:
    """A single cached result with metadata."""

    def __init__(self, key: str, data: str, channel: str, ttl: int = FINGGU_CACHE_DEFAULT_TTL):
        self.key = key
        self.data = data
        self.channel = channel
        self.ttl = ttl
        self.created_at = time.time()
        self.accessed_at = time.time()
        self.hit_count = 0

    def finggu_is_expired(self) -> bool:
        return (time.time() - self.created_at) > self.ttl

    def finggu_touch(self) -> None:
        self.accessed_at = time.time()
        self.hit_count += 1

    def finggu_to_dict(self) -> dict:
        return {
            "key": self.key,
            "data": self.data,
            "channel": self.channel,
            "ttl": self.ttl,
            "created_at": self.created_at,
            "accessed_at": self.accessed_at,
            "hit_count": self.hit_count,
        }

    @classmethod
    def finggu_from_dict(cls, d: dict) -> "FingguCacheEntry":
        entry = cls.__new__(cls)
        entry.key = d["key"]
        entry.data = d["data"]
        entry.channel = d["channel"]
        entry.ttl = d.get("ttl", FINGGU_CACHE_DEFAULT_TTL)
        entry.created_at = d.get("created_at", time.time())
        entry.accessed_at = d.get("accessed_at", time.time())
        entry.hit_count = d.get("hit_count", 0)
        return entry


class FingguCacheLayer:
    """
    Disk-backed LRU cache for FingguWebSense fetch results.

    Usage:
        cache = FingguCacheLayer()
        key = FingguCacheKey.finggu_make("web", "https://example.com")
        result = cache.finggu_get(key)
        if result is None:
            data = fetch_the_data()
            cache.finggu_set(key, data, channel="web")
    """

    def __init__(self, cache_dir: Path = FINGGU_CACHE_DIR):
        self._fingguVar_dir = cache_dir
        self._fingguVar_dir.mkdir(parents=True, exist_ok=True)
        self._fingguVar_index_path = self._fingguVar_dir / "finggu_index.json"
        self._fingguVar_index: dict = self._finggu_load_index()

    def _finggu_load_index(self) -> dict:
        if self._fingguVar_index_path.exists():
            try:
                return json.loads(self._fingguVar_index_path.read_text())
            except Exception:
                return {}
        return {}

    def _finggu_save_index(self) -> None:
        self._fingguVar_index_path.write_text(
            json.dumps(self._fingguVar_index, indent=2)
        )

    def finggu_get(self, key: str) -> Optional[str]:
        """Return cached data string or None if missing/expired."""
        if key not in self._fingguVar_index:
            return None
        fingguVar_path = self._fingguVar_dir / f"{key}.json"
        if not fingguVar_path.exists():
            del self._fingguVar_index[key]
            return None
        try:
            entry = FingguCacheEntry.finggu_from_dict(
                json.loads(fingguVar_path.read_text())
            )
            if entry.finggu_is_expired():
                fingguVar_path.unlink(missing_ok=True)
                del self._fingguVar_index[key]
                self._finggu_save_index()
                return None
            entry.finggu_touch()
            fingguVar_path.write_text(json.dumps(entry.finggu_to_dict(), indent=2))
            return entry.data
        except Exception:
            return None

    def finggu_set(self, key: str, data: str, channel: str, ttl: int = FINGGU_CACHE_DEFAULT_TTL) -> None:
        """Store data in cache."""
        entry = FingguCacheEntry(key=key, data=data, channel=channel, ttl=ttl)
        fingguVar_path = self._fingguVar_dir / f"{key}.json"
        fingguVar_path.write_text(json.dumps(entry.finggu_to_dict(), indent=2))
        self._fingguVar_index[key] = {
            "channel": channel,
            "created_at": entry.created_at,
            "ttl": ttl,
        }
        self._finggu_save_index()

    def finggu_clear(self, channel: Optional[str] = None) -> int:
        """Clear cache. If channel given, only clear that channel. Returns count deleted."""
        fingguVar_deleted = 0
        fingguVar_keys_to_delete = []
        for fingguVar_key, fingguVar_meta in self._fingguVar_index.items():
            if channel is None or fingguVar_meta.get("channel") == channel:
                fingguVar_path = self._fingguVar_dir / f"{fingguVar_key}.json"
                fingguVar_path.unlink(missing_ok=True)
                fingguVar_keys_to_delete.append(fingguVar_key)
                fingguVar_deleted += 1
        for fingguVar_k in fingguVar_keys_to_delete:
            del self._fingguVar_index[fingguVar_k]
        self._finggu_save_index()
        return fingguVar_deleted

    def finggu_stats(self) -> dict:
        """Return cache statistics."""
        fingguVar_channels: dict = {}
        fingguVar_expired = 0
        for fingguVar_key, fingguVar_meta in self._fingguVar_index.items():
            fingguVar_ch = fingguVar_meta.get("channel", "unknown")
            fingguVar_channels[fingguVar_ch] = fingguVar_channels.get(fingguVar_ch, 0) + 1
            if time.time() - fingguVar_meta.get("created_at", 0) > fingguVar_meta.get("ttl", FINGGU_CACHE_DEFAULT_TTL):
                fingguVar_expired += 1
        return {
            "total_entries": len(self._fingguVar_index),
            "expired_entries": fingguVar_expired,
            "channels": fingguVar_channels,
            "cache_dir": str(self._fingguVar_dir),
        }
