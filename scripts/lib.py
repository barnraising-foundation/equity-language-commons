#!/usr/bin/env python3
"""
lib.py — shared helpers for ELC pipeline scripts.

Stdlib only. Imported by build-coverage-matrix.py, scaffold-term.py,
scaffold-source-pages.py, and enrich-source-pages.py.
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOTS = [PROJECT_ROOT / "source-guides", PROJECT_ROOT / "source-guides" / "discovered"]

# ---------- YAML helpers ----------

def yaml_escape(s: str) -> str:
    """Conservative: always double-quote, escape backslashes and double quotes."""
    if s == "":
        return '""'
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def strip_yaml_string(s: str) -> str:
    s = s.strip()
    if s in ("null", ""):
        return ""
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    return s


# ---------- frontmatter ----------

def parse_frontmatter_scalars(text: str) -> dict[str, str]:
    """Parse top-level scalar keys from YAML frontmatter. Returns {} if no frontmatter."""
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    out: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line or line.startswith((" ", "\t")):
            continue
        m = re.match(r"^([a-zA-Z_]+):(?:\s+(.*))?$", line)
        if m and m.group(2) is not None:
            out[m.group(1)] = m.group(2).strip()
    return out


# ---------- source-guide index ----------

def build_pdf_to_md_index() -> dict[str, Path]:
    """For every extracted .md sibling in source-guides/, parse the header
    comment to find which PDF it came from. Returns: pdf_basename → md path."""
    idx: dict[str, Path] = {}
    for root in SOURCE_ROOTS:
        if not root.exists():
            continue
        for md in root.glob("*.md"):
            if md.name == "MANIFEST.md":
                continue
            head = md.read_text(encoding="utf-8", errors="replace")[:400]
            m = re.search(r"^extracted_from:\s+(.+)$", head, re.MULTILINE)
            if m:
                idx[m.group(1).strip()] = md
    return idx


# ---------- term normalization ----------

_LEADING_ARTICLES = re.compile(r"^(?:the|a|an)\s+", re.IGNORECASE)

# Straight AND curly quotes, plus a stray backslash. The curly ones carry the
# weight here: the terms this normalizes come out of pdftotext, which emits
# typographic quotes, so a class without U+2018/2019/201C/201D silently stops
# stripping them and '"Latinx"' stops matching 'latinx' in the coverage matrix.
# Written as escapes, not literals, so a smart-quote pass over this file cannot
# quietly flatten them again.
_SURROUNDING_QUOTES = re.compile(
    r'^["“”\'‘’\\\\]+|["“”\'‘’\\\\]+$'
)
_MULTISPACE = re.compile(r"\s+")
_NON_WORD_TRAIL = re.compile(r"[\s,;:.!?]+$")


def normalize_term(raw: str) -> str:
    """Lowercase, strip quotes/articles/punctuation, collapse whitespace.
    Hyphens collapse to spaces so 'african-american' and 'african american'
    are the same term in the universe."""
    t = raw.strip()
    t = _SURROUNDING_QUOTES.sub("", t)
    t = t.lower()
    t = t.replace("-", " ")
    t = _LEADING_ARTICLES.sub("", t)
    t = _NON_WORD_TRAIL.sub("", t)
    t = _MULTISPACE.sub(" ", t)
    return t.strip()


# ---------- "is this passage about the page's term?" (lint F8) ----------

import unicodedata as _ud


def fold_text(s: str) -> str:
    """Lowercase, strip accents, turn punctuation into spaces. Keeps '@'
    (Latin@, Chican@) so it cannot fold down to a different word."""
    s = "".join(c for c in _ud.normalize("NFKD", s) if not _ud.combining(c))
    s = re.sub(r"[^a-z0-9@]+", " ", s.lower())
    return s.strip()


def term_variants(term: str, slug: str, aliases: list[str]) -> set[str]:
    """Every name a page answers to: its title, slug and aliases. Titles and
    aliases written 'A / B' count as both A and B."""
    out = set()
    for name in [term, slug.replace("-", " "), *aliases]:
        for part in [name, *name.split("/")]:
            f = fold_text(part)
            if f:
                out.add(f)
    return out


def passage_mentions(passage: str, variants: set[str]) -> bool:
    """True when the passage names one of the variants as whole words.
    Spaces inside a variant are optional ('two spirit' matches 'Two-Spirit'
    and 'twospirit'); a plural -s/-es on any word is allowed ('persons with
    a disability'). YAML escapes (\\n, \\") are decoded first."""
    hay = fold_text(passage.replace("\\n", " ").replace('\\"', '"'))
    for v in variants:
        pat = r"(?:s|es)? ?".join(re.escape(w) for w in v.split())
        if re.search(rf"(?<![a-z0-9@]){pat}(?:s|es)?(?![a-z0-9@])", hay):
            return True
    return False


def off_term_entries(text: str, slug: str) -> list[tuple[str, str, str]]:
    """Lint F8 for one term page. Returns (org, problem, quote) for each
    guidance entry whose quote never names the page's term or an alias and
    has no term_check_override reason of 15+ characters."""
    fm = text.split("\n---\n")[0]
    tm = re.search(r'^term:\s*"(.*)"', fm, re.M)
    am = re.search(r"^aliases:\n((?:[ \t]+-[ \t]+.*\n)+)", fm + "\n", re.M)
    aliases = ([a.strip().strip("\"'") for a in re.findall(r"-\s+(.*)", am.group(1))]
               if am else [])
    variants = term_variants(tm.group(1) if tm else "", slug, aliases)
    out = []
    for entry in re.split(r"\n  - org:", "\n" + fm)[1:]:
        qm = re.search(r'^    quote:\s*"((?:[^"\\]|\\.)*)"', entry, re.M | re.S)
        if not qm or passage_mentions(qm.group(1), variants):
            continue
        ov = re.search(r'^    term_check_override:\s*"(.*)"', entry, re.M)
        if ov and len(ov.group(1).strip()) >= 15:
            continue
        org = entry.splitlines()[0].strip().strip('"')
        problem = ("override reason too short" if ov
                   else "quote never names the term or an alias")
        out.append((org, problem, qm.group(1)))
    return out
