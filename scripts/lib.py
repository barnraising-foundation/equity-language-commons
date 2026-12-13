#!/usr/bin/env python3
"""
lib.py — shared helpers for ELC pipeline scripts.

Stdlib only. Imported by build-coverage-matrix.py, scaffold-term.py,
scaffold-source-pages.py, and enrich-source-pages.py.
"""

from __future__ import annotations

import json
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


def _word_pat(word: str) -> str:
    """One word plus an optional plural: -s, -es, or y -> ies."""
    if len(word) > 2 and word.endswith("y") and word[-2] not in "aeiou":
        return re.escape(word[:-1]) + r"(?:y|ys|ies)"
    return re.escape(word) + r"(?:s|es)?"


def yaml_dq(raw: str) -> str:
    """Decode the body of a YAML double-quoted scalar (\\n, \\t, \\", \\uXXXX).
    YAML's double-quoted escapes are a superset of JSON's for every form used
    in this repo, so json does the work; anything it can't read is left as is."""
    try:
        return json.loads('"' + raw.replace("\n", " ") + '"')
    except ValueError:
        return raw.replace("\\n", " ").replace('\\"', '"')


def passage_mentions(passage: str, variants: set[str]) -> bool:
    """True when the (already decoded) passage names one of the variants as
    whole words. Spaces inside a variant are optional ('two spirit' matches
    'Two-Spirit' and 'twospirit'); any word may take a plural ('persons with
    a disability', 'allies')."""
    hay = fold_text(passage)
    for v in variants:
        pat = " ?".join(_word_pat(w) for w in v.split())
        if re.search(rf"(?<![a-z0-9@]){pat}(?![a-z0-9@])", hay):
            return True
    return False


_DQ = r'"((?:[^"\\]|\\.)*)"'


def page_aliases(fm: str) -> list[str]:
    """Aliases from either YAML form: a block list or an inline [..] list."""
    out = []
    am = re.search(r"^aliases:\n((?:[ \t]+-[ \t]+.*\n)+)", fm + "\n", re.M)
    if am:
        for line in re.findall(r"-[ \t]+(.*)", am.group(1)):
            q = re.match(_DQ, line.strip())
            out.append(yaml_dq(q.group(1)) if q else line.split(" #")[0].strip().strip("'"))
    im = re.search(r"^aliases:[ \t]*\[(.*)\]", fm, re.M)
    if im:
        out += [yaml_dq(a) for a in re.findall(_DQ, im.group(1))]
    return out


def off_term_entries(text: str, slug: str) -> list[tuple[str, str, str]]:
    """Lint F8 for one term page. Returns (org, problem, quote) for each
    guidance entry whose quote never names the page's term or an alias and
    has no term_check_override reason of 15+ characters. A quote written in
    a form this parser can't read (single-quoted, plain, block) is reported
    rather than skipped."""
    fm = text.split("\n---\n")[0]
    tm = re.search(r"^term:\s*" + _DQ, fm, re.M)
    variants = term_variants(yaml_dq(tm.group(1)) if tm else "", slug, page_aliases(fm))
    out = []
    for entry in re.split(r"\n  - org:", "\n" + fm)[1:]:
        org = entry.splitlines()[0].strip().strip('"')
        line = re.search(r"^    quote:[ \t]*(.*)$", entry, re.M)
        if not line or line.group(1).strip() in ("null", "~"):
            continue
        qm = re.search(r"^    quote:[ \t]*" + _DQ, entry, re.M | re.S)
        if not qm:
            out.append((org, "quote is not a double-quoted string; F8 can't read it",
                        line.group(1)))
            continue
        quote = yaml_dq(qm.group(1))
        if passage_mentions(quote, variants):
            continue
        ov = re.search(r"^    term_check_override:[ \t]*" + _DQ, entry, re.M)
        if ov and len(yaml_dq(ov.group(1)).strip()) >= 15:
            continue
        problem = ("override reason too short" if ov
                   else "quote never names the term or an alias")
        out.append((org, problem, quote))
    return out


# ---------- summary archives (verify-content V1) ----------

SUMMARY_LIST = PROJECT_ROOT / "notes" / "verification" / "summary-archives.txt"


def listed_summaries(path: Path = SUMMARY_LIST) -> set[str]:
    """Basenames from notes/verification/summary-archives.txt."""
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text().splitlines():
        name = line.split("|")[0].strip()
        if name and not name.startswith("#"):
            out.add(name)
    return out


def is_summary_archive(path: str, listed: set[str]) -> bool:
    """True when an archive file is our own summary or notes, not source text:
    listed by basename, or marked 'archive_kind: summary' near the top."""
    if Path(path).name in listed:
        return True
    try:
        with open(path, errors="replace") as f:
            head = f.read(600)
    except OSError:
        return False
    return bool(re.search(r"^archive_kind:\s*summary\b", head, re.M))
