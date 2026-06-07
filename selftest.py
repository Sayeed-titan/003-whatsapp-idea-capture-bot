"""
Quick self-test — run any time to confirm the bot is wired up correctly.

    python selftest.py          # offline checks (imports + formatting logic)
    python selftest.py --live   # also checks GitHub access + next dream number

It never prints secrets — only whether each one is set.
"""
import sys

# Windows consoles default to cp1252, which can't print the status emoji below.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

OK, BAD = "✅", "❌"


def _real(value: str) -> bool:
    """True only if a value is set to something real (not blank, not a placeholder)."""
    v = (value or "").strip().lower()
    return bool(v) and "xxx" not in v and v != "your_auth_token"


def offline_checks() -> bool:
    ok = True

    # 1. Everything imports.
    from bot import config  # noqa: F401
    from bot.idea_format import (build_filename, build_markdown, detect_category,
                                 make_title, slugify)
    print(f"{OK} all modules import")

    # 2. Pure formatting logic behaves.
    cat, cleaned = detect_category("tool: a bot that books meetings", "[PRODUCT]")
    assert cat == "[TOOL]", cat
    assert cleaned == "a bot that books meetings", cleaned

    cat, cleaned = detect_category("an app for splitting bills", "[PRODUCT]")
    assert cat == "[PRODUCT]", cat

    assert slugify("A Bot That Books Meetings!") == "a-bot-that-books-meetings"
    assert make_title("Build an AI that prices software projects. More detail.") \
        == "Build an AI that prices software projects."
    assert build_filename(5, "Hello World").startswith("IDEA_") \
        and "_005_hello-world.md" in build_filename(5, "Hello World")
    md_blank = build_markdown(5, "Hello", "[TOOL]", "body text")
    assert "# Idea #005 — Hello" in md_blank
    assert "<!-- TODO" in md_blank, "blank template should still have TODO placeholders"
    md_enriched = build_markdown(
        5, "Hello", "[TOOL]", "body text",
        enriched={"problem": "P", "audience": "A", "why_it_works": "W",
                  "rough_size": "small", "notes": "N", "next_step": "NS"},
    )
    assert "<!-- TODO" not in md_enriched, "enriched template must not contain TODO placeholders"
    assert "[x] Small app" in md_enriched, "enriched size should tick the matching box"
    print(f"{OK} idea formatting logic (blank + enriched)")

    # 3. Config readiness report.
    print("\nConfig readiness (set in your .env / host env):")
    report = {
        "GITHUB_TOKEN": _real(config.GITHUB_TOKEN),
        "TWILIO_ACCOUNT_SID": _real(config.TWILIO_ACCOUNT_SID),
        "TWILIO_AUTH_TOKEN": _real(config.TWILIO_AUTH_TOKEN),
        f"{config.TRANSCRIBE_PROVIDER.upper()} key": (
            _real(config.GROQ_API_KEY) if config.TRANSCRIBE_PROVIDER == "groq"
            else _real(config.OPENAI_API_KEY) if config.TRANSCRIBE_PROVIDER == "openai"
            else True
        ),
    }
    for name, present in report.items():
        print(f"  {OK if present else BAD} {name}")
        ok = ok and present
    print(f"\n  saves to : {config.repo_full_name()}")
    print(f"  voice    : {config.TRANSCRIBE_PROVIDER}")
    print(f"  enrich   : {config.ENRICH_PROVIDER} ({config.ENRICH_MODEL})")
    print(f"  whitelist: {len(config.PHONE_WHITELIST) or 'open to all'}")
    return ok


def live_checks() -> bool:
    from bot import config, github_store
    repo = github_store.get_repo()
    branch = github_store.resolve_branch(repo)
    nxt = github_store.next_number(repo, branch)
    print(f"\n{OK} GitHub reachable: {config.repo_full_name()} (branch '{branch}')")
    print(f"{OK} next dream number would be #{nxt:03d}")
    return True


if __name__ == "__main__":
    try:
        ready = offline_checks()
        if "--live" in sys.argv:
            live_checks()
    except AssertionError as exc:
        print(f"{BAD} logic check failed: {exc}")
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001
        print(f"{BAD} {type(exc).__name__}: {exc}")
        sys.exit(1)

    print("\nOffline self-test passed." + ("" if ready else "  (fill the ❌ values before going live)"))
