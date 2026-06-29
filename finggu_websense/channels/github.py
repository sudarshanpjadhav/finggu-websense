"""
FingguWebSense — GitHub Channel
Upstream: gh CLI (official GitHub CLI)
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import shutil
import subprocess
from ..core.base import (
    FingguBaseChannel, FingguChannelStatus,
    FINGGU_STATUS_OK, FINGGU_STATUS_FAIL, FINGGU_STATUS_WARN,
)


class FingguGitHubChannel(FingguBaseChannel):
    """
    Browse repos, search code, read issues/PRs, fork — all via gh CLI.
    Public repos work without auth. Private repos need gh auth login.

    Agent Usage:
        gh repo view owner/repo
        gh search repos "query" --limit 10
        gh issue list --repo owner/repo
        gh pr list --repo owner/repo
        gh api /repos/owner/repo/contents/PATH
    """

    FINGGU_CHANNEL_NAME = "github"
    FINGGU_UPSTREAM_TOOL = "gh CLI"
    FINGGU_REQUIRES_AUTH = False  # Public repos work without auth

    def finggu_check(self) -> FingguChannelStatus:
        gh_path = shutil.which("gh")
        if not gh_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message=(
                    "gh CLI not found.\n"
                    "Install: https://cli.github.com\n"
                    "macOS: brew install gh | Ubuntu: sudo apt install gh"
                ),
                tool=self.FINGGU_UPSTREAM_TOOL,
            )
        try:
            result = subprocess.run(
                ["gh", "auth", "status"],
                capture_output=True, text=True, timeout=10,
            )
            fingguVar_authed = result.returncode == 0
            fingguVar_msg = (
                "gh CLI ready + authenticated. Private repos & full API available."
                if fingguVar_authed
                else "gh CLI installed. Not authenticated — public repos only. Run: gh auth login"
            )
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_OK,
                message=fingguVar_msg,
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=False,
                auth_configured=fingguVar_authed,
            )
        except Exception as fingguVar_err:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_WARN,
                message=f"gh CLI found but check failed: {fingguVar_err}",
                tool=self.FINGGU_UPSTREAM_TOOL,
            )
