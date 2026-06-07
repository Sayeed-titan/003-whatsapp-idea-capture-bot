"""
Saves ideas straight into the dream-project-hub repo via the GitHub API.
Figures out the next dream number by scanning existing IDEAS/ and PROJECTS/.
"""
import re

from github import Github, GithubException

from . import config

# Matches the 3-digit dream number in "IDEA_..._004_name.md" and "003_name/".
_NUM_RE = re.compile(r"(?:^|_)(\d{3})_")


def get_repo():
    if not config.GITHUB_TOKEN:
        raise RuntimeError("GITHUB_TOKEN is not set")
    return Github(config.GITHUB_TOKEN).get_repo(config.repo_full_name())


def resolve_branch(repo) -> str:
    return config.GITHUB_BRANCH or repo.default_branch


def next_number(repo, branch: str) -> int:
    """Highest existing dream number across IDEAS/ and PROJECTS/, plus one."""
    found = set()
    for directory in (config.IDEAS_DIR, config.PROJECTS_DIR):
        try:
            entries = repo.get_contents(directory, ref=branch)
        except GithubException:
            continue
        if not isinstance(entries, list):
            entries = [entries]
        for entry in entries:
            match = _NUM_RE.search(entry.name)
            if match:
                found.add(int(match.group(1)))
    return max(found, default=0) + 1


def create_idea_file(repo, branch: str, path: str, content: str, message: str):
    """Commit a new idea file. Returns the commit/content result from PyGithub."""
    return repo.create_file(path, message, content, branch=branch)
