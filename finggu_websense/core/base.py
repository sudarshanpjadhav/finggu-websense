"""
FingguWebSense — Core Base Classes
Finggu Naming Convention: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional
import time

FINGGU_STATUS_OK = "ok"
FINGGU_STATUS_WARN = "warn"
FINGGU_STATUS_FAIL = "fail"
FINGGU_STATUS_SKIP = "skip"

FINGGU_DEFAULT_TIMEOUT = 30
FINGGU_MAX_RETRIES = 3
FINGGU_RETRY_DELAY = 2.0


@dataclass
class FingguChannelStatus:
    """Represents the health status of a single channel."""
    name: str
    status: str = FINGGU_STATUS_FAIL
    message: str = ""
    tool: str = ""
    requires_auth: bool = False
    auth_configured: bool = False
    extras: dict = field(default_factory=dict)

    def finggu_is_ready(self) -> bool:
        return self.status == FINGGU_STATUS_OK

    def finggu_to_dict(self) -> dict:
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "tool": self.tool,
            "requires_auth": self.requires_auth,
            "auth_configured": self.auth_configured,
            **self.extras,
        }


@dataclass
class FingguFetchResult:
    """Standard result object returned by all channel fetch operations."""
    success: bool
    channel: str
    data: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    error: Optional[str] = None
    duration_ms: float = 0.0
    cached: bool = False

    def finggu_to_dict(self) -> dict:
        return {
            "success": self.success,
            "channel": self.channel,
            "data": self.data,
            "metadata": self.metadata,
            "error": self.error,
            "duration_ms": self.duration_ms,
            "cached": self.cached,
        }


class FingguBaseChannel(ABC):
    """Abstract base for every FingguWebSense channel."""

    FINGGU_CHANNEL_NAME: str = "base"
    FINGGU_UPSTREAM_TOOL: str = ""
    FINGGU_REQUIRES_AUTH: bool = False

    def __init__(self):
        self._fingguVar_startTime: float = 0.0

    @abstractmethod
    def finggu_check(self) -> FingguChannelStatus:
        """Check if this channel's upstream tool is available and configured."""
        ...

    def finggu_get_name(self) -> str:
        return self.FINGGU_CHANNEL_NAME

    def fingguFn_startTimer(self) -> None:
        self._fingguVar_startTime = time.time()

    def fingguFn_stopTimer(self) -> float:
        return round((time.time() - self._fingguVar_startTime) * 1000, 2)
