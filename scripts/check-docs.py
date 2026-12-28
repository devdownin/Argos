#!/usr/bin/env python3
"""Validate Markdown documentation in devdownin/Argos (stdlib only).

Checks:
1. Every relative Markdown link, HTML src/srcset image path, and internal #anchor
   resolves across root docs, docs/, contracts/README.md, and ui/README.md.
2. README.md and README.fr.md maintain identical heading-level structure.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE_RE = re.compile(r"^\s*```")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
ATTR_RE = re.compile(r'(?:src|srcset)="([^"]+)"')


def strip_fences(text: str) -> str:
    out: list[str] = []
    inside = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            inside = not inside
            continue
        if not inside:
            out.append(line)
    return "\n".join(out)


def github_slug(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def heading_levels(text: str) -> list[int]:
    return [
        len(m.group(1))
        for line in strip_fences(text).splitlines()
        if (m := HEADING_RE.match(line))
    ]


def collect_slugs(text: str) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for line in strip_fences(text).splitlines():
        m = HEADING_RE.match(line)
        if not m:
            continue
        base = github_slug(m.group(2))
        n = counts.get(base, 0)
        slugs.add(base if n == 0 else f"{base}-{n}")
        counts[base] = n + 1
    return slugs


def target_files() -> list[Path]:
    files = [
        ROOT / "README.md",
        ROOT / "README.fr.md",
        ROOT / "ROADMAP.md",
        ROOT / "BRAND-GUIDELINES.md",
        ROOT / "argos.md",
        ROOT / "contracts" / "README.md",
        ROOT / "ui" / "README.md",
        *sorted((ROOT / "docs").glob("*.md")),
    ]
    return [p for p in files if p.is_file()]


def main() -> int:
    errors: list[str] = []
    files = target_files()
    slugs_by_file = {p: collect_slugs(p.read_text(encoding="utf-8")) for p in files}

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        no_code = strip_fences(path.read_text(encoding="utf-8"))
        own_slugs = slugs_by_file[path]

        for m in LINK_RE.finditer(no_code):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if target.startswith("#"):
                if target[1:] not in own_slugs:
                    errors.append(f"{rel}: broken anchor {target}")
                continue
            file_part, *frag = target.split("#", 1)
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                errors.append(f"{rel}: broken link {target}")
            elif frag and resolved in slugs_by_file and frag[0] not in slugs_by_file[resolved]:
                errors.append(f"{rel}: broken cross-file anchor {target}")

        for m in ATTR_RE.finditer(no_code):
            target = m.group(1)
            if target.startswith(("http://", "https://")):
                continue
            if not (path.parent / target).resolve().exists():
                errors.append(f"{rel}: broken asset {target}")

    en_levels = heading_levels((ROOT / "README.md").read_text(encoding="utf-8"))
    fr_levels = heading_levels((ROOT / "README.fr.md").read_text(encoding="utf-8"))
    if en_levels != fr_levels:
        errors.append(
            f"README.md ({len(en_levels)} headings) and README.fr.md ({len(fr_levels)} headings) "
            "heading structure diverged"
        )

    if errors:
        for err in errors:
            print(f"  ✗ {err}")
        return 1

    print(
        f"Docs OK: {len(files)} file(s) checked, 0 broken links/assets/anchors; "
        f"README.md & README.fr.md parity ({len(en_levels)} headings)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
