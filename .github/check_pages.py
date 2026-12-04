#!/usr/bin/env python3
"""Check that the shared parts of the site's pages agree.

Usage: check_pages.py PAGE.html...

For every pair of pages p and q:

  - SEE ALSO: p's list without its link to q must equal q's list without
    its link to p (same entries, same order, same icons). Each page must
    link to every other page and never to itself.
  - footer bar: the left and middle cells must match (the right cell is
    each page's own "page count").
  - <head>: the font preload and stylesheet links must match.
"""

import html
import re
import sys
from itertools import combinations


def norm(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def section(src, page, ident):
    m = re.search(
        r'<div class="section" id="%s">(.*?)\n  </div>\n' % ident, src, re.S
    )
    if not m:
        sys.exit(f"{page}: no {ident} section")
    return m.group(1)


def see_also(src, page):
    body = section(src, page, "see-also")
    return [
        (href, norm(inner))
        for href, inner in re.findall(r'<a href="([^"]+)">(.*?)</a>', body, re.S)
    ]


def footer(src, page):
    m = re.search(r'<div class="footer bar">(.*?)</div>', src, re.S)
    if not m:
        sys.exit(f"{page}: no footer bar")
    cells = dict(re.findall(r'<span class="(\w+)">(.*?)</span>', m.group(1), re.S))
    return {k: norm(v) for k, v in cells.items() if k in ("left", "middle")}


def head_links(src):
    head = src.split("</head>", 1)[0]
    return sorted(
        norm(l)
        for l in re.findall(r"<link [^>]*>", head)
        if "stylesheet" in l or "preload" in l
    )


def main(pages):
    errors = []
    data = {}
    for p in pages:
        src = open(p, encoding="utf-8").read()
        data[p] = {
            "see_also": see_also(src, p),
            "footer": footer(src, p),
            "head": head_links(src),
        }
        hrefs = [h for h, _ in data[p]["see_also"]]
        if p in hrefs:
            errors.append(f"{p}: SEE ALSO links to itself")
        for q in pages:
            if q != p and q not in hrefs:
                errors.append(f"{p}: SEE ALSO is missing a link to {q}")

    for p, q in combinations(pages, 2):
        sp = [e for e in data[p]["see_also"] if e[0] != q]
        sq = [e for e in data[q]["see_also"] if e[0] != p]
        if sp != sq:
            only_p = [e for e in sp if e not in sq]
            only_q = [e for e in sq if e not in sp]
            detail = f"only in {p}: {only_p}; only in {q}: {only_q}"
            if not only_p and not only_q:
                detail = "same entries, different order"
            errors.append(f"SEE ALSO differs between {p} and {q} ({detail})")
        for key in ("footer", "head"):
            if data[p][key] != data[q][key]:
                errors.append(
                    f"{key} differs between {p} and {q}: "
                    f"{data[p][key]} vs. {data[q][key]}"
                )

    for e in errors:
        print("error:", e, file=sys.stderr)
    if not errors:
        print(f"ok: {', '.join(pages)} agree")
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
