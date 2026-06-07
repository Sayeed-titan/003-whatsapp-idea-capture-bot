"""
Turn raw captured text into a properly formatted idea file that matches the
dream-project-hub IDEAS/ convention:  IDEA_YYYY-MM-DD_NNN_slug.md
"""
import re
from datetime import datetime, timezone

CATEGORY_TAGS = ("PRODUCT", "TOOL", "CONTENT", "CREATIVE")

# Matches an optional leading tag like "tool: ...", "#tool ...", "[tool] ..."
_TAG_RE = re.compile(
    r"^\s*[\[#]?\s*(" + "|".join(CATEGORY_TAGS) + r")\b[\]:\-\s]*",
    re.IGNORECASE,
)


def detect_category(text: str, default: str):
    """Return (category_tag, text_without_tag). Falls back to `default`."""
    match = _TAG_RE.match(text or "")
    if match:
        tag = match.group(1).upper()
        cleaned = (text[match.end():]).strip()
        # If the message was *only* a tag, keep the original text instead.
        return f"[{tag}]", cleaned or text.strip()
    return default, (text or "").strip()


def make_title(text: str) -> str:
    """A short human title from the first sentence / first words of the idea."""
    first = ""
    for line in (text or "").splitlines():
        if line.strip():
            first = line.strip()
            break
    if not first:
        return "Untitled idea"
    first = re.split(r"(?<=[.!?])\s", first)[0]
    words = first.split()
    if len(words) > 12:
        first = " ".join(words[:12]) + "…"
    return first[:80]


def slugify(title: str) -> str:
    s = (title or "").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    s = "-".join(s.split("-")[:6])  # cap at ~6 words
    return s[:50].strip("-") or "idea"


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def build_filename(number: int, title: str, date: str | None = None) -> str:
    date = date or today_str()
    return f"IDEA_{date}_{number:03d}_{slugify(title)}.md"


def build_markdown(number: int, title: str, category: str, body: str,
                   source: str = "WhatsApp", date: str | None = None) -> str:
    date = date or today_str()
    return f"""# Idea #{number:03d} — {title}

**Date captured:** {date}
**Category:** {category}
**Status:** Dream → Captured
**Source:** {source} (auto-captured via bot #003)

---

## The Idea
{body}

## The Problem It Solves
<!-- TODO: what frustration, gap, or need does this address? -->

## Who Would Use This / Buy This
<!-- TODO: target user or customer -->

## Why It Could Work
<!-- TODO: what makes this viable or interesting? -->

## Rough Size
- [ ] Weekend project (1-3 days)
- [ ] Small app (1-4 weeks)
- [ ] Medium product (1-3 months)
- [ ] Big product (3+ months)

## Notes / Links / References
<!-- captured on the go; flesh out later -->

---

## Next Step (if promoting)
<!-- TODO: first concrete thing to do if you build this -->
"""
