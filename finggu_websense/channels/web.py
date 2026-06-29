"""
FingguWebSense — Web Channel
Upstream: Jina Reader (r.jina.ai) — free, no API key required
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import shutil
import subprocess
from ..core.base import FingguBaseChannel, FingguChannelStatus, FINGGU_STATUS_OK, FINGGU_STATUS_FAIL


class FingguWebChannel(FingguBaseChannel):
    """
    Reads any public webpage and returns clean Markdown via Jina Reader.
    Zero config — works out of the box if curl is available.

    Agent Usage:
        curl https://r.jina.ai/https://example.com
    """

    FINGGU_CHANNEL_NAME = "web"
    FINGGU_UPSTREAM_TOOL = "curl (Jina Reader proxy)"
    FINGGU_REQUIRES_AUTH = False

    def finggu_check(self) -> FingguChannelStatus:
        """Check if curl is available (required by Jina Reader)."""
        curl_path = shutil.which("curl")
        if curl_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_OK,
                message=f"curl found at {curl_path}. Jina Reader ready.",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=self.FINGGU_REQUIRES_AUTH,
                auth_configured=True,
                extras={"curl_path": curl_path},
            )
        return FingguChannelStatus(
            name=self.FINGGU_CHANNEL_NAME,
            status=FINGGU_STATUS_FAIL,
            message="curl not found. Install curl to enable web reading.",
            tool=self.FINGGU_UPSTREAM_TOOL,
            requires_auth=self.FINGGU_REQUIRES_AUTH,
        )

    def finggu_agent_hint(self) -> str:
        return (
            "To read any URL: curl https://r.jina.ai/<URL>\n"
            "Example: curl https://r.jina.ai/https://finggu.com"
        )
