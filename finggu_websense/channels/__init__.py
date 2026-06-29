from .web import FingguWebChannel
from .youtube import FingguYouTubeChannel
from .twitter import FingguTwitterChannel
from .reddit import FingguRedditChannel
from .github import FingguGitHubChannel
from .rss import FingguRSSChannel
from .exa_search import FingguExaSearchChannel

# Registry: all channels that finggu-websense doctor will check
FINGGU_ALL_CHANNELS = [
    FingguWebChannel,
    FingguYouTubeChannel,
    FingguTwitterChannel,
    FingguRedditChannel,
    FingguGitHubChannel,
    FingguRSSChannel,
    FingguExaSearchChannel,
]

__all__ = [
    "FingguWebChannel",
    "FingguYouTubeChannel",
    "FingguTwitterChannel",
    "FingguRedditChannel",
    "FingguGitHubChannel",
    "FingguRSSChannel",
    "FingguExaSearchChannel",
    "FINGGU_ALL_CHANNELS",
]
