<p align="center">
  <img src="https://img.shields.io/badge/FingguWebSense-v1.0.0-blue?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/Python-3.10+-green?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License" />
  <img src="https://img.shields.io/badge/Built%20by-Finggu-orange?style=for-the-badge" alt="Finggu" />
  <img src="https://img.shields.io/badge/API%20Fees-Zero-brightgreen?style=for-the-badge" alt="Zero API Fees" />
</p>

<h1 align="center">🧠 FingguWebSense</h1>

<p align="center">
  <strong>Give your AI agent a brain that reads the entire internet — free, open, unstoppable.</strong>
</p>

<p align="center">
  Search Twitter · Read Reddit · Extract YouTube transcripts · Browse GitHub · Parse RSS · Semantic web search
  <br/>
  One install. One CLI. Zero API fees. 8 advanced features built-in.
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-channels">Channels</a> ·
  <a href="#-8-new-advanced-features">8 New Features</a> ·
  <a href="#-cli-reference">CLI Reference</a> ·
  <a href="#-architecture">Architecture</a>
</p>

---

## Why FingguWebSense?

Your AI agent is powerful — but blind to the live internet. Every time you ask it to:

- 🐦 *"Search Twitter for opinions on this product"* → **no Twitter API, $100/month**
- 📺 *"Summarize this YouTube tutorial"* → **no transcript access**
- 📖 *"Find Reddit threads about this bug"* → **403 blocked**
- 🌐 *"Read this article and extract key facts"* → **raw HTML noise**
- 🔍 *"Research this topic across 5 sources simultaneously"* → **one-by-one drudgery**

**FingguWebSense solves all of this in one install.**

```bash
pip install finggu-websense
finggu-websense install
```

That's it. Your agent can now read, search, watch, and analyze the entire internet — for free.

---

## ✨ What Makes FingguWebSense Different

| Feature | Other Tools | FingguWebSense |
|---------|-------------|----------------|
| Twitter access | Requires $100/mo API | ✅ Cookie auth, zero cost |
| Reddit reading | Blocked or broken | ✅ rdt-cli bypasses 403 |
| Multi-channel parallel search | Manual loops | ✅ FingguNexus (8 channels at once) |
| Result caching | None | ✅ FingguCacheLayer (disk-backed, TTL) |
| Credential security | Plain text | ✅ FingguVault (encrypted) |
| Feed monitoring | Write your own cron | ✅ FingguScheduler built-in |
| AI content analysis | Separate setup | ✅ FingguSentinel (5-provider fallback) |
| SKILL.md for agents | Manual | ✅ Auto-generated & installed |
| Proxy management | Manual | ✅ FingguProxyRouter with health tracking |
| Pipeline automation | Code it yourself | ✅ FingguPipeline declarative chains |

---

## 🚀 Quick Start

**One-line agent install** — paste this into your AI agent (Claude Code, Cursor, Windsurf, etc.):

```
Install FingguWebSense: pip install finggu-websense && finggu-websense install
```

Or manually:

```bash
pip install finggu-websense
finggu-websense install          # installs all upstream tools
finggu-websense doctor           # verify all channels are ready
```

**Already installed? Update:**

```bash
pip install --upgrade finggu-websense
finggu-websense install
```

**Server / production environment?**

```bash
finggu-websense install --safe   # preview what will be installed, don't auto-run
```

---

## 📡 Channels

FingguWebSense is a **scaffolding toolkit**, not a framework. Each channel is a thin wrapper that checks whether the upstream tool is available and configured — your agent then calls the upstream tool directly with no overhead layer.

| Channel | Upstream Tool | Auth Required | What You Can Do |
|---------|--------------|---------------|-----------------|
| 🌐 **web** | Jina Reader | None | Read any public URL as clean Markdown |
| 📺 **youtube** | yt-dlp | None | Transcripts, metadata, search, 1800+ sites |
| 🐦 **twitter** | twitter-cli | Cookie (free) | Search, read tweets, timelines, threads |
| 📖 **reddit** | rdt-cli | Cookie (free) | Search, full posts + comment trees |
| 📦 **github** | gh CLI | Optional | Repos, issues, PRs, code search, API |
| 📡 **rss** | feedparser | None | Any RSS/Atom feed |
| 🔍 **exa_search** | Exa via mcporter | Auto-configured | AI semantic search across the web |

### Don't like an upstream tool? Swap it.

```
channels/
├── web.py          → Jina Reader     ← swap with Firecrawl, Crawl4AI
├── twitter.py      → twitter-cli     ← swap with official API
├── youtube.py      → yt-dlp          ← swap with YouTube Data API
├── reddit.py       → rdt-cli         ← swap with PRAW
├── github.py       → gh CLI          ← swap with PyGitHub
├── rss.py          → feedparser      ← swap with atoma
└── exa_search.py   → Exa/mcporter    ← swap with Tavily, SerpAPI
```

Each channel is a single Python file with a `finggu_check()` method. Replace it in minutes.

---

## ⚡ 8 New Advanced Features

> These are what make FingguWebSense **substantially more powerful** than any similar tool.

### 1. 🗄️ FingguCacheLayer — Intelligent Result Caching

Avoid redundant fetches. Every result is cached to disk with configurable TTL. Your agent stops burning compute re-fetching the same URLs.

```python
from finggu_websense.providers import FingguCacheLayer, FingguCacheKey

cache = FingguCacheLayer()
key = FingguCacheKey.finggu_make("web", "https://example.com")
result = cache.finggu_get(key)

if result is None:
    result = fetch_the_data()
    cache.finggu_set(key, result, channel="web", ttl=3600)
```

```bash
finggu-websense cache stats           # see what's cached
finggu-websense cache clear           # clear all
finggu-websense cache clear --channel twitter   # clear one channel
```

---

### 2. ⏰ FingguScheduler — Background Feed Watcher

Monitor RSS feeds, Twitter searches, Reddit threads, and GitHub repos automatically. Detects content changes using content hashing and writes diffs your agent can read.

```python
from finggu_websense.providers import FingguScheduler

scheduler = FingguScheduler()
scheduler.finggu_add_job(
    channel="rss",
    query="https://techcrunch.com/feed/",
    interval_seconds=1800,
    label="TechCrunch"
)
updates = scheduler.finggu_run_due_jobs(fetch_fn=my_fetch)
```

```bash
finggu-websense watch add rss https://techcrunch.com/feed/ --label "TechCrunch"
finggu-websense watch list
finggu-websense watch remove <job_id>
```

---

### 3. 🤖 FingguSentinel — AI Content Analyzer

After any fetch, run automatic AI analysis: extract entities, key facts, sentiment, relevance score, and credibility flags. Uses a 4-provider fallback chain (Gemini → Groq → OpenRouter → Mistral). Free tiers for all.

```python
from finggu_websense.providers import FingguSentinel

sentinel = FingguSentinel(topic="India AI startup ecosystem")
result = sentinel.finggu_analyze(content=fetched_text)

print(result.finggu_to_markdown())
# → Summary, key facts, entities, sentiment, credibility flags
```

Set API keys via environment variables — `FINGGU_GEMINI_KEY`, `FINGGU_GROQ_KEY`, `FINGGU_OPENROUTER_KEY`, `FINGGU_MISTRAL_KEY`.

---

### 4. 🔗 FingguPipeline — Declarative Automation Chains

Define multi-step fetch → filter → analyze → export workflows without writing loops. Perfect for daily digests, competitive intelligence, and research automation.

```python
from finggu_websense.providers import FingguPipeline

(FingguPipeline("morning-digest")
    .finggu_add_fetch(channel="rss", queries=[
        "https://techcrunch.com/feed/",
        "https://feeds.feedburner.com/venturebeat/SZYF",
    ])
    .finggu_add_filter(keywords=["India", "AI"], min_score=0.4)
    .finggu_add_analyze(topic="Indian tech ecosystem")
    .finggu_add_export(format="markdown", filename="digest.md")
    .finggu_run(fetch_fn=my_fetch_fn, analyze_fn=sentinel.finggu_analyze)
)
```

---

### 5. 🌍 FingguProxyRouter — Smart Proxy Rotation

Running on a VPS? Platforms like Bilibili and LinkedIn block datacenter IPs. FingguProxyRouter manages a proxy pool, rotates on failure, tracks which proxies work for which channels, and auto-recovers dead proxies.

```python
from finggu_websense.providers import FingguProxyRouter

router = FingguProxyRouter()
router.finggu_add_proxy("http://user:pass@proxyhost:8080", country="IN")
proxy = router.finggu_get_best(channel="bilibili")
# Pass proxy.url to your HTTP request
```

> 💻 **Local machine users don't need this.** FingguProxyRouter activates only when needed.

---

### 6. 📝 FingguSkillWriter — Auto-generate Agent SKILL.md

After install, FingguSkillWriter writes a comprehensive SKILL.md to all detected AI agent directories (Claude, Cursor, Windsurf). Your agent knows exactly which command to run for any web task — without you writing a single line of docs.

```bash
finggu-websense skill install    # write SKILL.md to all agent dirs
finggu-websense skill preview    # print to stdout
```

The generated SKILL.md includes the exact CLI commands, examples, and decision table for every channel.

---

### 7. ⚡ FingguNexus — Multi-Channel Parallel Intelligence

Query multiple channels simultaneously using Python threading. Get results from Twitter + Reddit + Web + GitHub at the same time. Merges and ranks results by weight and speed.

```python
from finggu_websense.providers import FingguNexus, FingguNexusQuery

nexus = FingguNexus(fetch_fn=my_fetch)
result = nexus.finggu_query(
    topic="India AI startup scene 2025",
    queries=[
        FingguNexusQuery(channel="twitter", query="India AI startup 2025", weight=1.5),
        FingguNexusQuery(channel="reddit", query="India AI startup", weight=1.0),
        FingguNexusQuery(channel="exa_search", query="India AI startup 2025", weight=2.0),
        FingguNexusQuery(channel="github", query="india AI startup", weight=0.8),
    ]
)
print(result.finggu_to_markdown())
```

**Shorthand:**
```python
result = nexus.finggu_quick("India AI 2025", channels=["twitter", "reddit", "web"])
```

---

### 8. 🔐 FingguVault — Encrypted Credential Manager

Store Twitter cookies, Reddit tokens, and LinkedIn auth in a single encrypted vault. XOR+SHA256 encryption, file permissions set to 600, credentials auto-expire by channel TTL. No more credentials in `.env` files.

```python
from finggu_websense.providers import FingguVault

vault = FingguVault()
vault.finggu_set("twitter", "cookie", "auth_token=abc123...")
cookie = vault.finggu_get("twitter", "cookie")
```

```bash
finggu-websense vault doctor          # see what's stored, what's expired
finggu-websense vault delete twitter  # delete credentials for a channel
```

---

## 🖥️ CLI Reference

```bash
# Health check all channels
finggu-websense doctor

# Install everything
finggu-websense install
finggu-websense install --safe        # preview only

# Cache management
finggu-websense cache stats
finggu-websense cache clear
finggu-websense cache clear --channel twitter

# Feed watchers
finggu-websense watch add rss https://techcrunch.com/feed/ --label "TechCrunch" --interval 3600
finggu-websense watch list
finggu-websense watch remove <job_id>

# Credential vault
finggu-websense vault doctor
finggu-websense vault delete <channel>

# SKILL.md for your AI agent
finggu-websense skill preview
finggu-websense skill install

# Version
finggu-websense version
```

---

## 🏗️ Architecture

FingguWebSense is a **scaffolding layer**, not a framework. The data flow is:

```
Your AI Agent
    │
    ▼
finggu-websense install   ← sets up tools, writes SKILL.md
    │
    ▼
Agent reads SKILL.md      ← knows which command to run
    │
    ▼
Agent runs: twitter search "..."  / yt-dlp / curl r.jina.ai / ...
    │                                   │
    ▼                                   ▼
Upstream tools           FingguWebSense providers (optional):
(no overhead wrapper)    FingguCacheLayer, FingguSentinel,
                         FingguNexus, FingguPipeline, etc.
```

**Zero overhead on the hot path.** Providers are opt-in, not mandatory.

---

## 🔒 Security

| Measure | Detail |
|---------|--------|
| 🔐 **FingguVault** | All credentials encrypted at rest, file permissions 600 |
| 🛡️ **Safe mode** | `--safe` flag never auto-installs anything |
| 👁️ **Open source** | Every line auditable — no telemetry, no phone-home |
| 🍪 **Cookie guidance** | Use dedicated alt accounts for Twitter/Reddit, not main accounts |
| 🏠 **Local-first** | All data stays on your machine. No cloud sync. |

> ⚠️ Cookie-based authentication (Twitter, Reddit) carries platform ban risk if used aggressively. Use dedicated accounts.

---

## 🛠️ Development

```bash
git clone https://github.com/sudarshanpjadhav/finggu-websense
cd finggu-websense
pip install -e ".[dev]"
pytest tests/
```

All contributions welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 🙏 Credits

FingguWebSense stands on the shoulders of these excellent open-source projects:

[twitter-cli](https://github.com/public-clis/twitter-cli) · [rdt-cli](https://github.com/public-clis/rdt-cli) · [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Jina Reader](https://github.com/jina-ai/reader) · [Exa](https://exa.ai) · [mcporter](https://github.com/nicobailon/mcporter) · [feedparser](https://github.com/kurtmckee/feedparser) · [gh CLI](https://cli.github.com)

---

## 📬 Contact

**Sudarshan Jadhav** — Founder, [Finggu](https://finggu.com)

- 🌐 Website: [finggu.com](https://finggu.com)
- 💼 GitHub: [@sudarshanpjadhav](https://github.com/sudarshanpjadhav)
- 📧 Email: hello@finggu.com

> Bug reports and feature requests → [GitHub Issues](https://github.com/sudarshanpjadhav/finggu-websense/issues)

---

## License

[MIT](LICENSE) © 2025 Sudarshan Jadhav / Finggu

---

<p align="center">
  <sub>Built with ❤️ in Pimpri, Maharashtra, India 🇮🇳</sub>
  <br/>
  <sub>⭐ Star this repo if it saves you time!</sub>
</p>
