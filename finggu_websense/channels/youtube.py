"""
FingguWebSense — YouTube Channel
Upstream: yt-dlp — free, no API key, 1800+ sites supported
Finggu Naming: Classes=Finggu*, Functions=finggu_*
"""

import shutil
import subprocess
from ..core.base import FingguBaseChannel, FingguChannelStatus, FINGGU_STATUS_OK, FINGGU_STATUS_FAIL


class FingguYouTubeChannel(FingguBaseChannel):
    """
    Extract transcripts, metadata, and search YouTube via yt-dlp.
    Supports 1800+ video platforms including Bilibili.

    Agent Usage:
        yt-dlp --dump-json "https://youtube.com/watch?v=VIDEO_ID"
        yt-dlp --write-sub --skip-download "URL"
        yt-dlp --list-subs "URL"
    """

    FINGGU_CHANNEL_NAME = "youtube"
    FINGGU_UPSTREAM_TOOL = "yt-dlp"
    FINGGU_REQUIRES_AUTH = False

    def finggu_check(self) -> FingguChannelStatus:
        ytdlp_path = shutil.which("yt-dlp")
        if not ytdlp_path:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message="yt-dlp not found. Install: pip install yt-dlp",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=False,
            )
        try:
            result = subprocess.run(
                ["yt-dlp", "--version"],
                capture_output=True, text=True, timeout=10
            )
            version = result.stdout.strip()
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_OK,
                message=f"yt-dlp v{version} ready. Transcripts + metadata available.",
                tool=self.FINGGU_UPSTREAM_TOOL,
                requires_auth=False,
                auth_configured=True,
                extras={"version": version},
            )
        except Exception as fingguVar_err:
            return FingguChannelStatus(
                name=self.FINGGU_CHANNEL_NAME,
                status=FINGGU_STATUS_FAIL,
                message=f"yt-dlp error: {fingguVar_err}",
                tool=self.FINGGU_UPSTREAM_TOOL,
            )
