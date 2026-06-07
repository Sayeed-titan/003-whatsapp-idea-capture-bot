"""
After a fresh idea is committed, also add a row to the hub's DASHBOARD.md
(Dream Idea Backlog table) and DREAMER.md (Project Registry table) so the
new dream shows up in the indexes — not just as an orphan file in IDEAS/.

Failure is non-fatal: caller logs and continues. The idea file is the source
of truth; index rows are convenience.
"""
import logging
import re

from github import GithubException

log = logging.getLogger(__name__)


def add_to_hub_indexes(repo, branch: str, *, number: int, title: str,
                       file_path: str, category: str, captured_date: str,
                       potential: str = "TBD — review later"):
    """Best-effort: add a row to DASHBOARD.md and DREAMER.md. Returns dict of results."""
    results = {}
    try:
        results["DASHBOARD.md"] = _add_dashboard_row(
            repo, branch, number, title, file_path, category, potential, captured_date,
        )
    except Exception:
        log.exception("Failed to update DASHBOARD.md")
        results["DASHBOARD.md"] = False
    try:
        results["DREAMER.md"] = _add_dreamer_row(
            repo, branch, number, title, file_path, captured_date,
        )
    except Exception:
        log.exception("Failed to update DREAMER.md")
        results["DREAMER.md"] = False
    return results


def _add_dashboard_row(repo, branch, number, title, file_path, category, potential, captured_date):
    row = (
        f"| {number:03d} | [{title}]({file_path}) | {category} | "
        f"{potential} | {captured_date} |"
    )
    return _replace_file(
        repo, branch, "DASHBOARD.md",
        lambda txt: _insert_into_section(txt, "## Dream Idea Backlog", row, number),
        f"DASHBOARD: add Dream #{number:03d} — {title} (via WhatsApp bot)",
    )


def _add_dreamer_row(repo, branch, number, title, file_path, captured_date):
    row = (
        f"| {number:03d} | {title} | [{file_path}]({file_path}) | "
        f"Dream | {captured_date} |"
    )
    return _replace_file(
        repo, branch, "DREAMER.md",
        lambda txt: _insert_into_section(txt, "## Project Registry", row, number),
        f"DREAMER: register Dream #{number:03d} — {title} (via WhatsApp bot)",
    )


def _replace_file(repo, branch: str, path: str, mutator, message: str) -> bool:
    """Read path on branch, apply mutator(text)->new_text, commit if changed."""
    try:
        contents = repo.get_contents(path, ref=branch)
    except GithubException as exc:
        log.warning("Skipping %s update — not reachable: %s", path, exc)
        return False
    text = contents.decoded_content.decode("utf-8")
    new_text = mutator(text)
    if new_text == text:
        return False
    repo.update_file(path, message, new_text, contents.sha, branch=branch)
    return True


_HEADER_RE = re.compile(r"^(#{1,6})\s")


def _insert_into_section(text: str, section_header: str, new_row: str, number: int) -> str:
    """Append `new_row` to the markdown table that follows `section_header`.

    - If a row for this dream number already exists, return text unchanged.
    - If the section or its table can't be found, return text unchanged (best-effort).
    """
    marker = f"| {number:03d} "  # idempotency guard
    if marker in text:
        return text

    lines = text.splitlines()

    # Find the section header line.
    start = None
    for i, line in enumerate(lines):
        if line.strip() == section_header:
            start = i
            break
    if start is None:
        return text

    # Walk forward: find the table (lines starting with |), track the last row,
    # stop at the next markdown header.
    last_row_idx = None
    in_table = False
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if _HEADER_RE.match(line):
            break
        if line.startswith("|"):
            in_table = True
            last_row_idx = i
        elif in_table and line.strip() == "":
            # blank line after table = table is done
            break

    if last_row_idx is None:
        return text

    lines.insert(last_row_idx + 1, new_row)
    suffix = "\n" if text.endswith("\n") else ""
    return "\n".join(lines) + suffix
