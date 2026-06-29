"""
FingguWebSense — FingguProxyRouter
NEW Feature: Smart proxy rotation for server deployments.

When running on a cloud/VPS, many platforms (Bilibili, LinkedIn, etc.)
block datacenter IPs. FingguProxyRouter manages a pool of proxies,
auto-rotates on failure, tracks health, and logs which proxies work for
which channels — so you never waste tokens debugging "why is it blocked?"

Local machine users: you don't need this. It activates only on detected servers.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import json
import time
import random
import urllib.request
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

FINGGU_PROXY_CONFIG_PATH = Path.home() / ".finggu-websense" / "proxies.json"
FINGGU_PROXY_FAILURE_THRESHOLD = 3      # Mark proxy dead after N failures
FINGGU_PROXY_RECOVERY_SECONDS = 1800    # Try dead proxy again after 30 min
FINGGU_PROXY_TEST_URL = "https://httpbin.org/ip"


@dataclass
class FingguProxy:
    """A single proxy entry with health tracking."""
    proxy_id: str
    url: str                        # e.g. http://user:pass@host:port
    proxy_type: str = "http"        # http | socks5
    country: str = ""
    provider: str = ""
    failures: int = 0
    successes: int = 0
    last_used: float = 0.0
    last_failed: float = 0.0
    dead: bool = False
    channels_ok: list = field(default_factory=list)   # channels this proxy works for

    def finggu_is_available(self) -> bool:
        if not self.dead:
            return True
        # Recovery: retry dead proxy after threshold
        if (time.time() - self.last_failed) > FINGGU_PROXY_RECOVERY_SECONDS:
            self.dead = False
            self.failures = 0
            return True
        return False

    def finggu_record_success(self, channel: str = "") -> None:
        self.successes += 1
        self.last_used = time.time()
        if channel and channel not in self.channels_ok:
            self.channels_ok.append(channel)

    def finggu_record_failure(self) -> None:
        self.failures += 1
        self.last_failed = time.time()
        if self.failures >= FINGGU_PROXY_FAILURE_THRESHOLD:
            self.dead = True

    def finggu_to_dict(self) -> dict:
        return {
            "proxy_id": self.proxy_id,
            "url": self.url,
            "proxy_type": self.proxy_type,
            "country": self.country,
            "provider": self.provider,
            "failures": self.failures,
            "successes": self.successes,
            "last_used": self.last_used,
            "last_failed": self.last_failed,
            "dead": self.dead,
            "channels_ok": self.channels_ok,
        }

    @classmethod
    def finggu_from_dict(cls, d: dict) -> "FingguProxy":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


class FingguProxyRouter:
    """
    Manages a pool of HTTP/SOCKS5 proxies with auto-rotation and health tracking.

    Usage:
        router = FingguProxyRouter()
        router.finggu_add_proxy("http://user:pass@proxyhost:8080", country="IN")
        proxy = router.finggu_get_best(channel="bilibili")
        # Pass proxy.url to your HTTP request
    """

    def __init__(self):
        self._fingguVar_proxies: dict[str, FingguProxy] = {}
        self._finggu_load()

    def _finggu_load(self) -> None:
        if FINGGU_PROXY_CONFIG_PATH.exists():
            try:
                fingguVar_data = json.loads(FINGGU_PROXY_CONFIG_PATH.read_text())
                for fingguVar_pd in fingguVar_data.get("proxies", []):
                    p = FingguProxy.finggu_from_dict(fingguVar_pd)
                    self._fingguVar_proxies[p.proxy_id] = p
            except Exception:
                pass

    def _finggu_save(self) -> None:
        FINGGU_PROXY_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        FINGGU_PROXY_CONFIG_PATH.write_text(
            json.dumps({"proxies": [p.finggu_to_dict() for p in self._fingguVar_proxies.values()]}, indent=2)
        )

    def finggu_add_proxy(self, url: str, country: str = "", provider: str = "") -> FingguProxy:
        import hashlib
        fingguVar_id = hashlib.sha256(url.encode()).hexdigest()[:12]
        proxy = FingguProxy(
            proxy_id=fingguVar_id, url=url, country=country, provider=provider
        )
        self._fingguVar_proxies[fingguVar_id] = proxy
        self._finggu_save()
        return proxy

    def finggu_remove_proxy(self, proxy_id: str) -> bool:
        if proxy_id in self._fingguVar_proxies:
            del self._fingguVar_proxies[proxy_id]
            self._finggu_save()
            return True
        return False

    def finggu_get_best(self, channel: str = "") -> Optional[FingguProxy]:
        """
        Return the best available proxy for a given channel.
        Prefers proxies known to work for this channel. Falls back to random.
        """
        fingguVar_available = [
            p for p in self._fingguVar_proxies.values() if p.finggu_is_available()
        ]
        if not fingguVar_available:
            return None
        # Prefer proxies that have worked for this channel
        if channel:
            fingguVar_channel_proven = [p for p in fingguVar_available if channel in p.channels_ok]
            if fingguVar_channel_proven:
                return max(fingguVar_channel_proven, key=lambda p: p.successes)
        # Fall back: least-recently-used to distribute load
        return min(fingguVar_available, key=lambda p: p.last_used)

    def finggu_test_proxy(self, proxy: FingguProxy) -> bool:
        """Test a proxy against a public endpoint. Returns True if working."""
        try:
            proxy_handler = urllib.request.ProxyHandler({"http": proxy.url, "https": proxy.url})
            opener = urllib.request.build_opener(proxy_handler)
            resp = opener.open(FINGGU_PROXY_TEST_URL, timeout=10)
            if resp.status == 200:
                proxy.finggu_record_success()
                self._finggu_save()
                return True
        except Exception:
            pass
        proxy.finggu_record_failure()
        self._finggu_save()
        return False

    def finggu_health_report(self) -> dict:
        """Return health statistics for all proxies."""
        fingguVar_total = len(self._fingguVar_proxies)
        fingguVar_alive = sum(1 for p in self._fingguVar_proxies.values() if not p.dead)
        return {
            "total": fingguVar_total,
            "alive": fingguVar_alive,
            "dead": fingguVar_total - fingguVar_alive,
            "proxies": [p.finggu_to_dict() for p in self._fingguVar_proxies.values()],
        }

    def finggu_is_server_environment(self) -> bool:
        """Heuristic: detect if running on a cloud server (not local machine)."""
        import socket
        try:
            fingguVar_hostname = socket.gethostname()
            # Common cloud server hostname patterns
            fingguVar_cloud_signals = [
                "compute", "instance", "node", "server", "vps",
                "digitalocean", "linode", "vultr", "aws", "gcp",
            ]
            return any(s in fingguVar_hostname.lower() for s in fingguVar_cloud_signals)
        except Exception:
            return False
