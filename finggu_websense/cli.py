"""
FingguWebSense CLI
Entry point: finggu-websense <command> [options]

Commands:
    doctor          Check all channel health
    install         Install/update all upstream tools
    cache           Manage result cache
    watch           Manage feed watchers
    vault           Manage credentials
    skill           Install SKILL.md for your AI agent
    version         Show version info

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import sys
import json
import argparse
from finggu_websense import FINGGU_VERSION, FINGGU_APP_NAME


FINGGU_ANSI_GREEN = "\033[92m"
FINGGU_ANSI_YELLOW = "\033[93m"
FINGGU_ANSI_RED = "\033[91m"
FINGGU_ANSI_CYAN = "\033[96m"
FINGGU_ANSI_BOLD = "\033[1m"
FINGGU_ANSI_RESET = "\033[0m"

FINGGU_ICON_OK = "✅"
FINGGU_ICON_WARN = "⚠️ "
FINGGU_ICON_FAIL = "❌"
FINGGU_ICON_SKIP = "⏭️ "


def finggu_colorize(text: str, color: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"{color}{text}{FINGGU_ANSI_RESET}"


def fingguFn_printBanner() -> None:
    print(finggu_colorize(f"""
╔══════════════════════════════════════════════════════╗
║         🌐 FingguWebSense v{FINGGU_VERSION}                       ║
║   AI Agent Internet Intelligence Toolkit             ║
║   Built by Finggu · finggu.com                       ║
╚══════════════════════════════════════════════════════╝
""", FINGGU_ANSI_CYAN))


def fingguFn_cmdDoctor(args) -> None:
    """Run health checks on all channels."""
    from finggu_websense.channels import FINGGU_ALL_CHANNELS

    fingguFn_printBanner()
    print(finggu_colorize(f"{'Channel':<20} {'Status':<8} Message", FINGGU_ANSI_BOLD))
    print("─" * 70)

    fingguVar_all_ok = True
    for fingguVar_ChanClass in FINGGU_ALL_CHANNELS:
        ch = fingguVar_ChanClass()
        status = ch.finggu_check()
        if status.status == "ok":
            icon = FINGGU_ICON_OK
            color = FINGGU_ANSI_GREEN
        elif status.status == "warn":
            icon = FINGGU_ICON_WARN
            color = FINGGU_ANSI_YELLOW
            fingguVar_all_ok = False
        else:
            icon = FINGGU_ICON_FAIL
            color = FINGGU_ANSI_RED
            fingguVar_all_ok = False

        fingguVar_line = f"{icon} {status.name:<18} {status.status:<8} {status.message.splitlines()[0]}"
        print(finggu_colorize(fingguVar_line, color))

    print()
    if fingguVar_all_ok:
        print(finggu_colorize("🎉 All channels ready!", FINGGU_ANSI_GREEN))
    else:
        print(finggu_colorize("💡 Run: finggu-websense install  to fix issues", FINGGU_ANSI_YELLOW))


def fingguFn_cmdInstall(args) -> None:
    """Install/update all upstream tools."""
    fingguFn_printBanner()
    print("🔧 Installing FingguWebSense dependencies...\n")

    FINGGU_INSTALL_STEPS = [
        ("pip install yt-dlp --upgrade", "yt-dlp (YouTube + 1800 sites)"),
        ("pip install feedparser --upgrade", "feedparser (RSS/Atom)"),
        ("pipx install twitter-cli", "twitter-cli (Twitter/X)"),
        ("pipx install rdt-cli", "rdt-cli (Reddit)"),
        ("npm install -g mcporter", "mcporter (MCP bridge for Exa, etc.)"),
    ]

    if args.safe:
        print(finggu_colorize("🛡️  SAFE MODE — showing what would be installed:\n", FINGGU_ANSI_YELLOW))
        for fingguVar_cmd, fingguVar_label in FINGGU_INSTALL_STEPS:
            print(f"  → {fingguVar_label}")
            print(finggu_colorize(f"    $ {fingguVar_cmd}", FINGGU_ANSI_CYAN))
        print()
        print("Run without --safe to actually install.")
        return

    import subprocess
    for fingguVar_cmd, fingguVar_label in FINGGU_INSTALL_STEPS:
        print(f"Installing {fingguVar_label}...")
        try:
            result = subprocess.run(
                fingguVar_cmd.split(), capture_output=True, text=True, timeout=120
            )
            if result.returncode == 0:
                print(finggu_colorize(f"  ✅ Done", FINGGU_ANSI_GREEN))
            else:
                print(finggu_colorize(f"  ⚠️  Warning: {result.stderr.strip()[:100]}", FINGGU_ANSI_YELLOW))
        except Exception as fingguVar_err:
            print(finggu_colorize(f"  ❌ Failed: {fingguVar_err}", FINGGU_ANSI_RED))

    print()
    print("Installing SKILL.md for your AI agents...")
    from finggu_websense.providers import FingguSkillWriter
    writer = FingguSkillWriter()
    fingguVar_written = writer.finggu_install()
    if fingguVar_written:
        for fingguVar_path in fingguVar_written:
            print(finggu_colorize(f"  ✅ {fingguVar_path}", FINGGU_ANSI_GREEN))
    else:
        print(finggu_colorize("  ⚠️  No agent skill directories detected.", FINGGU_ANSI_YELLOW))

    print()
    print(finggu_colorize("✅ FingguWebSense install complete!", FINGGU_ANSI_GREEN))
    print("Run: finggu-websense doctor  to verify all channels.\n")


def fingguFn_cmdCache(args) -> None:
    """Cache management commands."""
    from finggu_websense.providers import FingguCacheLayer
    cache = FingguCacheLayer()
    if args.cache_cmd == "clear":
        fingguVar_count = cache.finggu_clear(channel=args.channel or None)
        print(finggu_colorize(f"✅ Cleared {fingguVar_count} cache entries.", FINGGU_ANSI_GREEN))
    elif args.cache_cmd == "stats":
        stats = cache.finggu_stats()
        print(json.dumps(stats, indent=2))


def fingguFn_cmdWatch(args) -> None:
    """Feed watcher management."""
    from finggu_websense.providers import FingguScheduler
    scheduler = FingguScheduler()
    if args.watch_cmd == "add":
        job = scheduler.finggu_add_job(
            channel=args.channel,
            query=args.query,
            interval_seconds=args.interval,
            label=args.label or "",
        )
        print(finggu_colorize(f"✅ Watch job added: {job.job_id} | {job.label}", FINGGU_ANSI_GREEN))
    elif args.watch_cmd == "list":
        jobs = scheduler.finggu_list_jobs()
        if not jobs:
            print("No watch jobs configured.")
        for job in jobs:
            fingguVar_status = "🟢" if job.enabled else "🔴"
            print(f"{fingguVar_status} [{job.job_id}] {job.label}")
            print(f"   Channel: {job.channel} | Query: {job.query}")
            print(f"   Interval: {job.interval_seconds}s | Runs: {job.run_count}")
    elif args.watch_cmd == "remove":
        if scheduler.finggu_remove_job(args.job_id):
            print(finggu_colorize(f"✅ Removed job {args.job_id}", FINGGU_ANSI_GREEN))
        else:
            print(finggu_colorize(f"❌ Job not found: {args.job_id}", FINGGU_ANSI_RED))


def fingguFn_cmdVault(args) -> None:
    """Credential vault management."""
    from finggu_websense.providers import FingguVault
    vault = FingguVault()
    if args.vault_cmd == "doctor":
        report = vault.finggu_doctor()
        if not report:
            print("Vault is empty.")
        for item in report:
            fingguVar_status = "⚠️  EXPIRED" if item["expired"] else f"✅ {item['expires_in_days']}d left"
            print(f"[{item['channel']}] {item['key']} — {fingguVar_status} — {item['value_preview']}")
    elif args.vault_cmd == "delete":
        count = vault.finggu_delete(args.channel, args.key or "")
        print(finggu_colorize(f"✅ Deleted {count} credential(s).", FINGGU_ANSI_GREEN))


def fingguFn_cmdSkill(args) -> None:
    """SKILL.md generation."""
    from finggu_websense.providers import FingguSkillWriter
    writer = FingguSkillWriter()
    if args.skill_cmd == "preview":
        writer.finggu_preview()
    elif args.skill_cmd == "install":
        written = writer.finggu_install()
        for path in written:
            print(finggu_colorize(f"✅ {path}", FINGGU_ANSI_GREEN))
        if not written:
            print(finggu_colorize("⚠️  No agent directories found. Use skill preview.", FINGGU_ANSI_YELLOW))


def fingguFn_cmdVersion(args) -> None:
    print(f"FingguWebSense v{FINGGU_VERSION} | finggu.com | github.com/sudarshanpjadhav/finggu-websense")


def finggu_main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="finggu-websense",
        description="FingguWebSense — AI Agent Internet Intelligence Toolkit",
    )
    subparsers = parser.add_subparsers(dest="command")

    # doctor
    subparsers.add_parser("doctor", help="Check health of all channels")

    # install
    p_install = subparsers.add_parser("install", help="Install all upstream tools")
    p_install.add_argument("--safe", action="store_true", help="Preview only, don't install")
    p_install.add_argument("--channel", help="Install only a specific channel")

    # cache
    p_cache = subparsers.add_parser("cache", help="Manage result cache")
    cache_sub = p_cache.add_subparsers(dest="cache_cmd")
    p_cache_clear = cache_sub.add_parser("clear")
    p_cache_clear.add_argument("--channel", help="Clear only this channel's cache")
    cache_sub.add_parser("stats")

    # watch
    p_watch = subparsers.add_parser("watch", help="Manage feed watchers")
    watch_sub = p_watch.add_subparsers(dest="watch_cmd")
    p_watch_add = watch_sub.add_parser("add")
    p_watch_add.add_argument("channel")
    p_watch_add.add_argument("query")
    p_watch_add.add_argument("--interval", type=int, default=3600, help="Interval in seconds")
    p_watch_add.add_argument("--label", default="")
    p_watch_remove = watch_sub.add_parser("remove")
    p_watch_remove.add_argument("job_id")
    watch_sub.add_parser("list")

    # vault
    p_vault = subparsers.add_parser("vault", help="Manage credentials securely")
    vault_sub = p_vault.add_subparsers(dest="vault_cmd")
    vault_sub.add_parser("doctor")
    p_vault_del = vault_sub.add_parser("delete")
    p_vault_del.add_argument("channel")
    p_vault_del.add_argument("--key", default="")

    # skill
    p_skill = subparsers.add_parser("skill", help="Generate/install SKILL.md for AI agents")
    skill_sub = p_skill.add_subparsers(dest="skill_cmd")
    skill_sub.add_parser("preview")
    skill_sub.add_parser("install")

    # version
    subparsers.add_parser("version", help="Show version info")

    args = parser.parse_args()

    FINGGU_CMD_MAP = {
        "doctor": fingguFn_cmdDoctor,
        "install": fingguFn_cmdInstall,
        "cache": fingguFn_cmdCache,
        "watch": fingguFn_cmdWatch,
        "vault": fingguFn_cmdVault,
        "skill": fingguFn_cmdSkill,
        "version": fingguFn_cmdVersion,
    }

    if args.command in FINGGU_CMD_MAP:
        FINGGU_CMD_MAP[args.command](args)
    else:
        fingguFn_printBanner()
        parser.print_help()


if __name__ == "__main__":
    finggu_main()
