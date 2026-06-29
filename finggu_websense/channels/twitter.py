"""
FingguWebSense — Twitter / X Channel
Upstream: twitter-cli (cookie auth, zero API fees)
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import shutil
import subprocess
from ..core.base import (
    FingguBaseChannel, FingguChannelStatus,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL, FINGGU_STATUS_WARN,
)


class FingguTwitterChannel(FingguBaseChannel):
    """
    Read tweets, search Twitter, browse timelines — all free via cookie auth.

    Agent Usage:
        twitter search "query"
        twitter tweet https://x.com/user/status/ID
        twitter timeline @username
        twitter thread https://x.com/user/status/ID
    """

    FINGGU_CHANNEL_NAME = "twitter"
    FINGGU_UPSTREAM_TOOL = "twitter-cli"
    FINGGU_REQUIRES_AUTH = True

    def finggu_check(self) -> FingguChannelStatus:
        twitter_path = shutil.which("twitter")
        if not twitter_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message=(
                    "twitter-cli not found. Install: pipx install twitter-cli\n"
                    "Then tell your agent: 'help me configure Twitter'"
                ),
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
            )

        # Check if auth cookie is configured
        try:
            result = subprocess.run(
                ["twitter", "whoami"],
                capture_output=True, text=True, timeout=10,
            )
            fingguVar_authed = result.returncode == 0
            if fingguVar_authed:
                fingguVar_user = result.stdout.strip()
                return FingguChannelStatus(
                    name=self.FINGGU_CHANNEL_NAME,
                    status=FINGGU_STATUS_OK,
                    message=f"twitter-cli ready. Authenticated as: {fingguVar_user}",
                    tool=self.FINGGU_UPSTREAM_TOOL,
                    requires_auth=True,
                    auth_configured=True,
                )
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=(
                    "twitter-cli installed but NOT authenticated.\n"
                    "Run: twitter login  (auto-extracts cookie from browser)\n"
                    "Or use Cookie-Editor extension and run: finggu-websense configure twitter"
                ),
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
                auth_configured=False,
            )
        except Exception as fingguVar_err:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=f"twitter-cli found but auth check failed: {fingguVar_err}",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
            )
