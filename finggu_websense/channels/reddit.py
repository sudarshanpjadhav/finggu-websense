"""
FingguWebSense — Reddit Channel
Upstream: rdt-cli (cookie auth, bypasses 403 blocks)
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import shutil
import subprocess
from ..core.base import (
    FingguBaseChannel, FingguChannelStatus,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL, FINGGU_STATUS_WARN,
)


class FingguRedditChannel(FingguBaseChannel):
    """
    Search Reddit, read posts + full comment trees — bypasses 403 blocks.

    Agent Usage:
        rdt search "query"
        rdt read POST_ID
        rdt subreddit MachineLearning --limit 10
        rdt comments POST_ID
    """

    FINGGU_CHANNEL_NAME = "reddit"
    FINGGU_UPSTREAM_TOOL = "rdt-cli"
    FINGGU_REQUIRES_AUTH = True

    def finggu_check(self) -> FingguChannelStatus:
        rdt_path = shutil.which("rdt")
        if not rdt_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message="rdt-cli not found. Install: pipx install rdt-cli",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
            )
        try:
            result = subprocess.run(
                ["rdt", "whoami"],
                capture_output=True, text=True, timeout=10,
            )
            if result.returncode == 0:
                return FingguChannelStatus(
                    name=self.FINGGU_CHANNEL_NAME,
                    status=FINGGU_STATUS_OK,
                    message="rdt-cli ready + authenticated.",
                    tool=self.FINGGU_UPSTREAM_TOOL,
                    requires_auth=True,
                    auth_configured=True,
                )
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message="rdt-cli installed but not logged in. Run: rdt login",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
                auth_configured=False,
            )
        except Exception as fingguVar_err:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=f"rdt-cli check failed: {fingguVar_err}",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=True,
            )
