"""
FingguWebSense — FingguSkillWriter
NEW Feature: Auto-generate and install SKILL.md files for your AI agent.

After install, FingguSkillWriter creates a comprehensive SKILL.md that
teaches your agent EXACTLY which command to run for any web task.
No more "I don't know how to search Twitter" — your agent has the playbook.

Also supports auto-updating: when upstream tools update their CLI flags,
FingguSkillWriter re-generates the SKILL.md with the correct new syntax.

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import json
import time
from pathlib import Path
from typing import Optional

FINGGU_SKILL_TEMPLATE_VERSION = "2.0"
FINGGU_SKILL_DEFAULT_DIRS = [
    Path.home() / ".claude" / "skills",
    Path.home() / ".cursor" / "skills",
    Path.home() / ".windsurf" / "skills",
    Path.home() / ".config" / "agent-skills",
]


class FingguSkillWriter:
    """
    Generates SKILL.md files that teach AI agents to use FingguWebSense channels.

    Usage:
        writer = FingguSkillWriter()
        writer.finggu_install(target_dirs=None)   # auto-detects agent dirs
        writer.finggu_preview()                    # print to stdout without writing
    """

    FINGGU_SKILL_CHANNELS = {
        "web": {
            "description": "Read any public webpage as clean Markdown",
            "commands": [
                'curl https://r.jina.ai/<URL>',
                'curl -H "Accept: text/event-stream" https://r.jina.ai/<URL>',
            ],
            "examples": [
                'curl https://r.jina.ai/https://finggu.com',
                'curl https://r.jina.ai/https://news.ycombinator.com',
            ],
        },
        "youtube": {
            "description": "Extract transcripts, metadata from YouTube and 1800+ video sites",
            "commands": [
                'yt-dlp --dump-json "<URL>"',
                'yt-dlp --write-sub --skip-download --sub-lang en "<URL>"',
                'yt-dlp --list-subs "<URL>"',
                'yt-dlp "ytsearch5:<query>"',
            ],
            "examples": [
                'yt-dlp --dump-json "https://youtube.com/watch?v=dQw4w9WgXcQ"',
                'yt-dlp "ytsearch3:India AI startup 2025"',
            ],
        },
        "twitter": {
            "description": "Search Twitter, read tweets, browse timelines (cookie auth, free)",
            "commands": [
                'twitter search "<query>"',
                'twitter tweet <URL>',
                'twitter timeline @<username>',
                'twitter thread <URL>',
                'twitter trending',
            ],
            "examples": [
                'twitter search "Finggu AI India"',
                'twitter tweet https://x.com/elonmusk/status/123',
            ],
        },
        "reddit": {
            "description": "Search Reddit, read posts + full comment trees",
            "commands": [
                'rdt search "<query>"',
                'rdt read <POST_ID>',
                'rdt subreddit <SUBREDDIT> --limit 10',
                'rdt comments <POST_ID>',
            ],
            "examples": [
                'rdt search "best Python tools 2025"',
                'rdt subreddit india --limit 20',
            ],
        },
        "github": {
            "description": "Browse repos, search code, manage issues/PRs",
            "commands": [
                'gh repo view <owner>/<repo>',
                'gh search repos "<query>" --limit 10',
                'gh issue list --repo <owner>/<repo>',
                'gh pr list --repo <owner>/<repo>',
                'gh api /repos/<owner>/<repo>/contents/<path>',
                'gh search code "<query>" --repo <owner>/<repo>',
            ],
            "examples": [
                'gh repo view sudarshanpjadhav/finggu-websense',
                'gh search repos "WordPress SEO plugin India" --limit 5',
            ],
        },
        "rss": {
            "description": "Parse any RSS/Atom feed",
            "commands": [
                'python3 -c "import feedparser; f=feedparser.parse(\'<URL>\'); [print(e.title,e.link) for e in f.entries[:5]]"',
            ],
            "examples": [
                'python3 -c "import feedparser; f=feedparser.parse(\'https://techcrunch.com/feed/\'); [print(e.title) for e in f.entries[:5]]"',
            ],
        },
        "exa_search": {
            "description": "AI-powered semantic search across the entire internet",
            "commands": [
                "mcporter call 'exa.search(query: \"<query>\")'",
                "mcporter call 'exa.findSimilar(url: \"<URL>\")'",
            ],
            "examples": [
                "mcporter call 'exa.search(query: \"latest open source LLM tools 2025\")'",
            ],
        },
    }

    def finggu_generate_markdown(self, channels: dict = None) -> str:
        """Generate the full SKILL.md content."""
        fingguVar_channels = channels or self.FINGGU_SKILL_CHANNELS
        fingguVar_lines = [
            "# FingguWebSense — Agent Skill Guide",
            f"> Generated by FingguWebSense v{FINGGU_SKILL_TEMPLATE_VERSION} | finggu.com",
            f"> Last updated: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}",
            "",
            "## When to use this skill",
            "Use FingguWebSense when the user asks you to:",
            "- Read, summarize, or extract data from any URL",
            "- Search Twitter, Reddit, YouTube, GitHub, or the web",
            "- Monitor RSS feeds for updates",
            "- Research a topic using multiple sources",
            "",
            "## Quick Decision Table",
            "",
            "| Task | Channel | Command |",
            "|------|---------|---------|",
            "| Read a webpage | web | `curl https://r.jina.ai/<URL>` |",
            "| Search the internet | exa_search | `mcporter call 'exa.search(...)'` |",
            "| YouTube transcript | youtube | `yt-dlp --write-sub ...` |",
            "| Search Twitter | twitter | `twitter search \"...\"` |",
            "| Read Reddit thread | reddit | `rdt read <POST_ID>` |",
            "| Browse GitHub repo | github | `gh repo view owner/repo` |",
            "| Parse RSS feed | rss | `python3 -c \"import feedparser...\"` |",
            "",
        ]
        for fingguVar_ch, fingguVar_info in fingguVar_channels.items():
            fingguVar_lines += [
                f"## Channel: {fingguVar_ch}",
                f"**Purpose:** {fingguVar_info['description']}",
                "",
                "**Commands:**",
            ]
            for fingguVar_cmd in fingguVar_info["commands"]:
                fingguVar_lines.append(f"```bash\n{fingguVar_cmd}\n```")
            if fingguVar_info.get("examples"):
                fingguVar_lines.append("**Examples:**")
                for fingguVar_ex in fingguVar_info["examples"]:
                    fingguVar_lines.append(f"```bash\n{fingguVar_ex}\n```")
            fingguVar_lines.append("")

        fingguVar_lines += [
            "## FingguWebSense CLI",
            "```bash",
            "finggu-websense doctor          # Check all channel health",
            "finggu-websense install          # Install/update all tools",
            "finggu-websense install --safe   # Preview only, don't auto-install",
            "finggu-websense cache clear      # Clear result cache",
            "finggu-websense watch add rss https://techcrunch.com/feed/  # Add feed watcher",
            "finggu-websense pipeline run morning-digest.json             # Run a pipeline",
            "```",
            "",
            "---",
            "*Built by Finggu — finggu.com | github.com/sudarshanpjadhav*",
        ]
        return "\n".join(fingguVar_lines)

    def finggu_preview(self) -> None:
        """Print SKILL.md to stdout."""
        print(self.finggu_generate_markdown())

    def finggu_install(self, target_dirs: Optional[list[Path]] = None) -> list[str]:
        """
        Write SKILL.md to all detected agent skill directories.
        Returns list of paths where file was written.
        """
        fingguVar_dirs = target_dirs or [d for d in FINGGU_SKILL_DEFAULT_DIRS if d.parent.exists()]
        fingguVar_written = []
        fingguVar_content = self.finggu_generate_markdown()
        for fingguVar_dir in fingguVar_dirs:
            try:
                fingguVar_dir.mkdir(parents=True, exist_ok=True)
                fingguVar_path = fingguVar_dir / "finggu-websense.md"
                fingguVar_path.write_text(fingguVar_content)
                fingguVar_written.append(str(fingguVar_path))
            except Exception:
                pass
        return fingguVar_written
