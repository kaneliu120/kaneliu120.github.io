#!/usr/bin/env python3
"""Build the GitBook mirror of this Jekyll site.

kaneliu120.github.io (branch main) is the source. This script writes a
Markdown tree that GitBook Git Sync can read into OUT_DIR, which is a checkout
of the gitbook-mirror branch. Every page gets a canonical link back to its
github.io URL so search engines treat github.io as the original.

Only the paths in MANAGED are replaced. Anything else in OUT_DIR, such as
files GitBook writes itself (gitbook-docs.yaml, .gitbook/), is left alone.

Usage: build_gitbook_mirror.py SRC_DIR OUT_DIR
Standard library only, so it runs on a stock GitHub runner.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

SITE = "https://kaneliu120.github.io"
MANAGED = ["README.md", "SUMMARY.md", ".gitbook.yaml", "en", "zh", "articles", "x402-weekly"]


@dataclass
class Page:
    out_path: str  # relative to OUT_DIR
    url: str  # canonical URL on github.io
    title: str
    description: str
    body: str
    sort_key: str


def parse_scalar(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    if len(raw) >= 2 and raw[0] == raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    return raw


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    """Return (scalar front matter fields, body). The site's front matter is flat key: value."""
    text = text.lstrip("\ufeff")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$", line)
        if m:
            fields[m.group(1)] = parse_scalar(m.group(2))
    return fields, text[end + 5 :]


def site_link(match: re.Match[str]) -> str:
    return f"]({SITE}{match.group(1)}"


def clean_body(body: str, title: str, source: Path) -> str:
    body = body.lstrip("\n")
    first = next((line for line in body.splitlines() if line.strip()), "")
    if not first.startswith("# "):
        body = f"# {title}\n\n{body}"
    # Root-relative links only resolve on github.io.
    body = re.sub(r"\]\((/[^)\s]*)", site_link, body)
    if "{%" in body or "{{" in body:
        # GitBook reads {% %} as its own block syntax; flag it instead of guessing.
        print(f"::warning file={source}::Liquid-like tag in body, check the GitBook page")
    return body.rstrip() + "\n"


def front_matter(description: str, url: str) -> str:
    lines = ["---"]
    if description:
        lines.append("description: " + json.dumps(description, ensure_ascii=False))
    lines += ["metaLinks:", f"  canonical: {url}", "---", ""]
    return "\n".join(lines)


def collection(src: Path, folder: str, out_folder: str, url_prefix: str) -> list[Page]:
    pages = []
    for path in sorted((src / folder).glob("*.md")):
        fm, body = split_front_matter(path.read_text(encoding="utf-8"))
        title = fm.get("title") or path.stem
        pages.append(
            Page(
                out_path=f"{out_folder}/{path.name}",
                url=f"{SITE}{url_prefix}{path.stem}/",
                title=title,
                description=fm.get("meta_description") or fm.get("subtitle", ""),
                body=clean_body(body, title, path),
                sort_key=fm.get("order_key") or path.stem,
            )
        )
    return sorted(pages, key=lambda p: (p.sort_key, p.out_path))


def posts(src: Path) -> list[Page]:
    pages = []
    for path in sorted((src / "_posts").glob("*.md")):
        m = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", path.stem)
        if not m:
            continue
        date, slug = m.groups()
        fm, body = split_front_matter(path.read_text(encoding="utf-8"))
        title = fm.get("title") or slug
        permalink = fm.get("permalink") or f"/{slug}/"  # _config.yml permalink: /:title/
        pages.append(
            Page(
                out_path=f"articles/{slug}.md",
                url=SITE + permalink,
                title=title,
                description=fm.get("subtitle", ""),
                body=clean_body(body, title, path),
                sort_key=f"{date}-{slug}",
            )
        )
    return sorted(pages, key=lambda p: p.sort_key, reverse=True)


def weekly(src: Path) -> list[Page]:
    pages = []
    for path in sorted((src / "x402-weekly").glob("*.md")):
        if path.name == "index.md":
            continue
        fm, body = split_front_matter(path.read_text(encoding="utf-8"))
        title = fm.get("title") or path.stem
        pages.append(
            Page(
                out_path=f"x402-weekly/{path.name}",
                url=SITE + (fm.get("permalink") or f"/x402-weekly/{path.stem}/"),
                title=title,
                description=fm.get("subtitle", ""),
                body=clean_body(body, title, path),
                sort_key=path.stem,
            )
        )
    return sorted(pages, key=lambda p: p.sort_key, reverse=True)


README = """# AI Industry Replacement Analysis

Long-form analysis of how AI is changing work, industry by industry, plus the x402 weekly data tutorials.

This is a read-only mirror of [kaneliu120.github.io]({site}/). The original pages live there and are updated there first.

本站是 [kaneliu120.github.io]({site}/) 的只读镜像，原文以 github.io 为准。

* English industry library: [{site}/en/]({site}/en/)
* 中文行业库：[{site}/zh/]({site}/zh/)
* Data catalog: [{site}/datasets/]({site}/datasets/)
"""

GITBOOK_YAML = """root: ./

structure:
  readme: README.md
  summary: SUMMARY.md
"""


def link_text(title: str) -> str:
    return title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def build(src: Path, out: Path) -> dict[str, int]:
    groups = [
        ("English Industry Library", collection(src, "_en_docs", "en", "/en/")),
        ("中文行业库", collection(src, "_zh_docs", "zh", "/zh/")),
        ("Articles", posts(src)),
        ("x402 weekly", weekly(src)),
    ]
    for name in MANAGED:
        target = out / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()

    summary = ["# Summary", "", "* [AI Industry Replacement Analysis](README.md)", ""]
    counts = {}
    for heading, pages in groups:
        counts[heading] = len(pages)
        if not pages:
            continue
        summary += [f"## {heading}", ""]
        for page in pages:
            dest = out / page.out_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(front_matter(page.description, page.url) + "\n" + page.body, encoding="utf-8")
            summary.append(f"* [{link_text(page.title)}]({page.out_path})")
        summary.append("")

    (out / "README.md").write_text(front_matter("", SITE + "/") + "\n" + README.format(site=SITE), encoding="utf-8")
    (out / "SUMMARY.md").write_text("\n".join(summary), encoding="utf-8")
    (out / ".gitbook.yaml").write_text(GITBOOK_YAML, encoding="utf-8")
    return counts


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    src, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    counts = build(src, out)
    print(json.dumps(counts, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
