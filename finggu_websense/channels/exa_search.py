"""
FingguWebSense — Exa Semantic Search Channel
Upstream: Exa AI via mcporter MCP — free, no paid API key
Finggu Naming: Classes=Finggu*, Functions=finggu_*

NEW in FingguWebSense: Direct Exa integration with result caching
"""

import shutil
import subprocess
from ..core.base import (
    FingguBaseChannel, FingguChannelStatus,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL, FINGGU_STATUS_WARN,
)

FINGGU_EXA_MCP_ALIAS = "exa"


class FingguExaSearchChannel(FingguBaseChannel):
    """
    AI-powered semantic search across the entire internet via Exa.
    Far superior to keyword search — understands meaning and context.

    Agent Usage:
        mcporter call 'exa.search(query: "best open source LLM 2025")'
        mcporter call 'exa.findSimilar(url: "https://example.com/article")'
        mcporter call 'exa.getContents(ids: ["id1","id2"])'
    """

    FINGGU_CHANNEL_NAME = "exa_search"
    FINGGU_UPSTREAM_TOOL = "Exa via mcporter"
    FINGGU_REQUIRES_AUTH = False  # Free tier, auto-configured

    def finggu_check(self) -> FingguChannelStatus:
        mcporter_path = shutil.which("mcporter")
        if not mcporter_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message=(
                    "mcporter not found. Install: npm install -g mcporter\n"
                    "Then: finggu-websense install --channel exa"
                ),
                tool=self.FINGGU_UPSTREAM_TOOL,
            )
        try:
            result = subprocess.run(
                ["mcporter", "list"],
                capture_output=True, text=True, timeout=10,
            )
            fingguVar_exa_ready = FINGGU_EXA_MCP_ALIAS in result.stdout
            if fingguVar_exa_ready:
                return FingguChannelStatus(
                    name=self.FINGGU_CHANNEL_NAME,
                    status=FINGGU_STATUS_OK,
                    message="Exa semantic search ready via mcporter.",
                    tool=self.FINGGU_UPSTREAM_TOOL,
                    requires_auth=False,
                    auth_configured=True,
                )
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=(
                    "mcporter installed but Exa not configured.\n"
                    "Run: finggu-websense install --channel exa"
                ),
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=False,
                auth_configured=False,
            )
        except Exception as fingguVar_err:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=f"mcporter check error: {fingguVar_err}",
                tool=self.FINGGU_UPSTREAM_TOOL,
            )
