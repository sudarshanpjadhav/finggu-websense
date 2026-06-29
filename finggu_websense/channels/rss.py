"""
FingguWebSense — RSS / Atom Channel
Upstream: feedparser (Python standard, zero config)
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import importlib.util
from ..core.base import (
    FingguBaseChannel, FingguChannelStatus,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL,
)


class FingguRSSChannel(FingguBaseChannel):
    """
    Parse any RSS/Atom feed with zero config.

    Agent Usage (Python inline):
        import feedparser
        feed = feedparser.parse("https://example.com/rss.xml")
        for entry in feed.entries[:5]:
            print(entry.title, entry.link)
    """

    FINGGU_CHANNEL_NAME = "rss"
    FINGGU_UPSTREAM_TOOL = "feedparser"
    FINGGU_REQUIRES_AUTH = False

    def finggu_check(self) -> FingguChannelStatus:
        fingguVar_spec = importlib.util.find_spec("feedparser")
        if fingguVar_spec is not None:
            try:
                import feedparser  # type: ignore
                fingguVar_ver = getattr(feedparser, "__version__", "unknown")
                return FingguChannelStatus(
                    name=self.FINGGU_CHANNEL_NAME,
                    status=FINGGU_STATUS_OK,
                    message=f"feedparser v{fingguVar_ver} ready. Any RSS/Atom feed supported.",
                    tool=self.FINGGU_UPSTREAM_TOOL,
                    requires_auth=False,
                    auth_configured=True,
                )
            except Exception as fingguVar_err:
                pass
        return FingguChannelStatus(
            name=self.FINGGU_CHANNEL_NAME,
            status=FINGGU_STATUS_FAIL,
            message="feedparser not installed. Run: pip install feedparser",
            tool=self.FINGGU_UPSTREAM_TOOL,
        )
