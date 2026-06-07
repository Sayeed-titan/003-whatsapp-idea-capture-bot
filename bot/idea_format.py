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

# Map LLM "rough_size" -> the template's checkbox lines.
_SIZE_LABELS = (
    ("weekend", "Weekend project (1-3 days)"),
    ("small",   "Small app (1-4 weeks)"),
    ("medium",  "Medium product (1-3 months)"),
    ("big",     "Big product (3+ months)"),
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


def _size_section(rough_size: str) -> str:
    chosen = (rough_size or "").strip().lower()
    return "\n".join(
        f"- [{'x' if key == chosen else ' '}] {label}"
        for key, label in _SIZE_LABELS
    )


def build_markdown(number: int, title: str, category: str, body: str,
                   source: str = "WhatsApp", date: str | None = None,
                   enriched: dict | None = None) -> str:
    """Render the markdown file.

    If `enriched` is provided (dict with keys problem/audience/why_it_works/
    rough_size/notes/next_step), fill the template's sections from it. Otherwise
    fall back to the original `<!-- TODO -->` placeholders.
    """
    date = date or today_str()
    if enriched:
        problem = enriched.get("problem") or "_(no problem statement returned by enrichment)_"
        audience = enriched.get("audience") or "_(no audience returned by enrichment)_"
        why = enriched.get("why_it_works") or "_(no rationale returned by enrichment)_"
        size_block = _size_section(enriched.get("rough_size", ""))
        notes = enriched.get("notes") or "_(none yet)_"
        next_step = enriched.get("next_step") or "_(no next step returned by enrichment)_"
        enrich_footer = ""
    else:
        problem = "<!-- TODO: what frustration, gap, or need does this address? -->"
        audience = "<!-- TODO: target user or customer -->"
        why = "<!-- TODO: what makes this viable or interesting? -->"
        size_block = _size_section("")
        notes = "<!-- captured on the go; flesh out later -->"
        next_step = "<!-- TODO: first concrete thing to do if you build this -->"
        enrich_footer = ""

    return f"""# Idea #{number:03d} — {title}

**Date captured:** {date}
**Category:** {category}
**Status:** Dream → Captured
**Source:** {source} (auto-captured via bot #003)

---

## The Idea
{body}

## The Problem It Solves
{problem}

## Who Would Use This / Buy This
{audience}

## Why It Could Work
{why}

## Rough Size
{size_block}

## Notes / Links / References
{notes}

---

## Next Step (if promoting)
{next_step}
{enrich_footer}"""
