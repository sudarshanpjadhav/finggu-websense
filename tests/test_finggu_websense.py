"""
FingguWebSense — Test Suite
Tests all channels, providers, and core utilities.
"""

import pytest
from finggu_websense.core.base import (
    FingguBaseChannel, FingguChannelStatus, FingguFetchResult,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL,
)
from finggu_websense.providers.finggu_cache import FingguCacheLayer, FingguCacheKey
from finggu_websense.providers.finggu_vault import FingguVault
from finggu_websense.providers.finggu_scheduler import FingguScheduler
from finggu_websense.providers.finggu_nexus import FingguNexus, FingguNexusQuery
import tempfile
from pathlib import Path


# ── Core ──────────────────────────────────────────────────────────────────────

def finggu_test_channel_status_ok():
    status = FingguChannelStatus(name="web", status=FINGGU_STATUS_OK, message="Ready")
    assert status.finggu_is_ready() is True


def finggu_test_channel_status_fail():
    status = FingguChannelStatus(name="twitter", status=FINGGU_STATUS_FAIL, message="Not installed")
    assert status.finggu_is_ready() is False


def finggu_test_fetch_result_dict():
    result = FingguFetchResult(success=True, channel="web", data="hello", duration_ms=42.5)
    d = result.finggu_to_dict()
    assert d["success"] is True
    assert d["channel"] == "web"
    assert d["duration_ms"] == 42.5


# ── Cache ─────────────────────────────────────────────────────────────────────

def finggu_test_cache_set_get():
    with tempfile.TemporaryDirectory() as tmpdir:
        cache = FingguCacheLayer(cache_dir=Path(tmpdir))
        key = FingguCacheKey.finggu_make("web", "https://example.com")
        cache.finggu_set(key, "test content", channel="web", ttl=3600)
        result = cache.finggu_get(key)
        assert result == "test content"


def finggu_test_cache_miss_returns_none():
    with tempfile.TemporaryDirectory() as tmpdir:
        cache = FingguCacheLayer(cache_dir=Path(tmpdir))
        result = cache.finggu_get("nonexistent_key_12345")
        assert result is None


def finggu_test_cache_clear():
    with tempfile.TemporaryDirectory() as tmpdir:
        cache = FingguCacheLayer(cache_dir=Path(tmpdir))
        key = FingguCacheKey.finggu_make("rss", "https://example.com/feed")
        cache.finggu_set(key, "feed data", channel="rss", ttl=3600)
        count = cache.finggu_clear(channel="rss")
        assert count == 1
        assert cache.finggu_get(key) is None


def finggu_test_cache_key_deterministic():
    key1 = FingguCacheKey.finggu_make("twitter", "India AI")
    key2 = FingguCacheKey.finggu_make("twitter", "India AI")
    assert key1 == key2


def finggu_test_cache_key_different_channels():
    key1 = FingguCacheKey.finggu_make("twitter", "same query")
    key2 = FingguCacheKey.finggu_make("reddit", "same query")
    assert key1 != key2


# ── Vault ─────────────────────────────────────────────────────────────────────

def finggu_test_vault_set_get():
    with tempfile.TemporaryDirectory() as tmpdir:
        vault_path = Path(tmpdir) / "vault.json"
        vault = FingguVault.__new__(FingguVault)
        vault._fingguVar_passphrase = "testpass123"
        vault._fingguVar_entries = {}
        vault._finggu_load = lambda: None
        vault._finggu_save = lambda: None

        from finggu_websense.providers.finggu_vault import FingguVaultEntry
        entry = FingguVaultEntry(channel="twitter", key="cookie", value="test_cookie_value")
        vault._fingguVar_entries["twitter:cookie"] = entry

        result = vault.finggu_get("twitter", "cookie")
        assert result == "test_cookie_value"


def finggu_test_vault_missing_key():
    vault = FingguVault.__new__(FingguVault)
    vault._fingguVar_passphrase = "testpass"
    vault._fingguVar_entries = {}
    result = vault.finggu_get("reddit", "nonexistent")
    assert result is None


# ── Scheduler ─────────────────────────────────────────────────────────────────

def finggu_test_scheduler_add_list():
    with tempfile.TemporaryDirectory() as tmpdir:
        import finggu_websense.providers.finggu_scheduler as sched_mod
        original = sched_mod.FINGGU_SCHEDULE_DB
        sched_mod.FINGGU_SCHEDULE_DB = Path(tmpdir) / "schedule.json"
        sched_mod.FINGGU_FEED_DIR = Path(tmpdir) / "feed"

        scheduler = FingguScheduler()
        job = scheduler.finggu_add_job(
            channel="rss",
            query="https://techcrunch.com/feed/",
            interval_seconds=3600,
            label="TechCrunch",
        )
        jobs = scheduler.finggu_list_jobs()
        assert len(jobs) == 1
        assert jobs[0].channel == "rss"
        assert jobs[0].label == "TechCrunch"

        sched_mod.FINGGU_SCHEDULE_DB = original


# ── Nexus ─────────────────────────────────────────────────────────────────────

def finggu_test_nexus_parallel():
    fingguVar_calls = []

    def fingguFn_mockFetch(channel: str, query: str):
        fingguVar_calls.append((channel, query))
        return f"mock content for {channel}: {query}"

    nexus = FingguNexus(fetch_fn=fingguFn_mockFetch, timeout=5)
    result = nexus.finggu_query(
        topic="test topic",
        queries=[
            FingguNexusQuery(channel="web", query="https://example.com"),
            FingguNexusQuery(channel="rss", query="https://feed.example.com"),
        ]
    )
    assert len(result.results) == 2
    assert result.total_duration_ms > 0


def finggu_test_nexus_quick():
    def fingguFn_mockFetch(channel, query):
        return f"result from {channel}"

    nexus = FingguNexus(fetch_fn=fingguFn_mockFetch)
    result = nexus.finggu_quick("India AI 2025", channels=["web", "rss"])
    assert len(result.results) == 2


def finggu_test_nexus_failed_channel():
    def fingguFn_failingFetch(channel, query):
        if channel == "twitter":
            raise Exception("twitter unavailable")
        return "ok"

    nexus = FingguNexus(fetch_fn=fingguFn_failingFetch)
    result = nexus.finggu_query(
        topic="test",
        queries=[
            FingguNexusQuery(channel="twitter", query="anything"),
            FingguNexusQuery(channel="web", query="anything"),
        ]
    )
    assert "twitter" in result.failed_channels
    assert len(result.results) == 1


# ── Channels ──────────────────────────────────────────────────────────────────

def finggu_test_all_channels_have_required_attrs():
    from finggu_websense.channels import FINGGU_ALL_CHANNELS
    for fingguVar_ChanClass in FINGGU_ALL_CHANNELS:
        assert hasattr(fingguVar_ChanClass, "FINGGU_CHANNEL_NAME")
        assert hasattr(fingguVar_ChanClass, "FINGGU_UPSTREAM_TOOL")
        assert hasattr(fingguVar_ChanClass, "FINGGU_REQUIRES_AUTH")
        ch = fingguVar_ChanClass()
        assert callable(ch.finggu_check)


def finggu_test_channel_check_returns_status():
    from finggu_websense.channels import FINGGU_ALL_CHANNELS
    for fingguVar_ChanClass in FINGGU_ALL_CHANNELS:
        ch = fingguVar_ChanClass()
        status = ch.finggu_check()
        assert isinstance(status, FingguChannelStatus)
        assert status.name == ch.FINGGU_CHANNEL_NAME
        assert status.status in ("ok", "warn", "fail", "skip")
