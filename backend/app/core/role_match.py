"""One rule for "are these two job titles the same role?", shared by the database
search and the candidate check so they can't disagree.

Titles are compared by their meaningful words, ignoring words that only differ in
style: "Frontend Developer" == "Frontend Engineer", "Senior QA Engineer" == "QA"."""

import re

NOISE_WORDS = {"developer", "engineer", "senior", "junior", "mid", "lead", "sr", "jr", "principal", "staff", "the", "and", "of", "for"}

def _tokens(title: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", title.lower()) if t not in NOISE_WORDS]

def role_regex(title: str) -> str:
    """MongoDB regex matching any role that contains every meaningful word of `title`
    (case-insensitive; use with options "i"). Falls back to a plain contains-match
    when the title is only noise words, e.g. "Engineer"."""
    words = _tokens(title) or [title.strip().lower()]
    return "".join(f"(?=.*{re.escape(w)})" for w in words)

def titles_match(a: str, b: str) -> bool:
    """True if the two titles share a meaningful word."""
    ta, tb = set(_tokens(a)), set(_tokens(b))
    if ta and tb:
        return bool(ta & tb)
    return a.lower() in b.lower() or b.lower() in a.lower()
