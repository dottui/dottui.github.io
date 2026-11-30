#!/usr/bin/env python3
"""Puts the home page at / and the built dotTUI documentation at /dottui/, then checks the links between them.

    python3 assemble.py --docs path/to/docs-site --out out
    python3 assemble.py --check        # home page only, no documentation needed
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent / "home"
LINK = re.compile(r'(?:href|src|srcset)="([^"]+)"')


def broken_links(home: Path, root: Path, docs: bool) -> tuple[int, list[str]]:
    """Every local link in the home pages resolves in `root`. Without `docs`, links into /dottui/ are left out."""
    checked, broken = 0, []
    for page in sorted(home.glob("*.html")):
        for url in LINK.findall(page.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:|#", url):
                continue
            path = url.lstrip("/").split("#")[0]
            if path.startswith("dottui/") and not docs:
                continue
            checked += 1
            target = root / path
            if path == "" or path.endswith("/"):
                target = target / "index.html"
            if not target.is_file():
                broken.append(f"{page.name}: {url}")
    return checked, broken


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--docs", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    root = HOME
    if not args.check:
        if not args.docs or not args.out:
            parser.error("--docs and --out are required")
        for needed in ("index.html", "404.html", "api/index.html"):
            if not (args.docs / needed).is_file():
                print(f"{args.docs} is not a built documentation site: it has no {needed}", file=sys.stderr)
                return 1
        root = args.out
        if root.exists():
            print(f"{root} exists already", file=sys.stderr)
            return 1
        shutil.copytree(HOME, root)
        shutil.copytree(args.docs, root / "dottui", ignore=shutil.ignore_patterns("*.map"))

    checked, broken = broken_links(HOME, root, docs=not args.check)
    print(f"{len(broken)} broken of {checked} local links in the home pages")
    for line in broken:
        print(line, file=sys.stderr)
    return 1 if broken or not checked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
