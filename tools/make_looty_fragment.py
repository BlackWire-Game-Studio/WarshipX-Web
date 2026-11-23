"""Copy the Looty Island status page into the site as an SPA fragment.

Usage: python tools/make_looty_fragment.py <path to WarshipX>/docs/design/looty_island/status_site

Puts the page's <body> content (image paths made absolute, one back link added at
the top) into index.html between the LOOTY:START and LOOTY:END markers, inside the
<template id="view-looty">, and copies img/*.jpg to looty-island/img/.
"""
import re
import shutil
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BACK_LINK = (
    '<div class="relative z-10 mx-auto max-w-5xl px-4 sm:px-6 pt-4">'
    '<a href="/adi" class="inline-flex items-center gap-1.5 rounded-full border border-white/10 '
    'bg-ink-900/70 px-3 py-1 text-xs font-medium text-sea-200 hover:text-gold-300 '
    'hover:border-gold-400/40 focus:outline-none focus-visible:ring-2 focus-visible:ring-gold-400">'
    "&larr; Adi's work</a></div>\n"
)


def main() -> None:
    src_dir = Path(sys.argv[1])
    html = (src_dir / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S)
    if not m:
        sys.exit("no <body> found")
    body = m.group(1)
    if "<script" in body:
        sys.exit("status page body has a script; check it by hand")
    body = re.sub(r'(src|href)="img/', r'\1="/looty-island/img/', body)
    out = SITE / "index.html"
    shell = out.read_text(encoding="utf-8")
    start, end = "<!-- LOOTY:START -->", "<!-- LOOTY:END -->"
    if shell.count(start) != 1 or shell.count(end) != 1:
        sys.exit("index.html needs exactly one LOOTY:START and one LOOTY:END marker")
    head, rest = shell.split(start)
    _, tail = rest.split(end)
    shell = head + start + "\n" + BACK_LINK + body.strip() + "\n" + end + tail
    out.write_text(shell, encoding="utf-8", newline="\n")

    img_out = SITE / "looty-island" / "img"
    if img_out.exists():
        shutil.rmtree(img_out)
    img_out.mkdir(parents=True)
    n = 0
    for jpg in sorted((src_dir / "img").glob("*.jpg")):
        shutil.copy2(jpg, img_out / jpg.name)
        n += 1
    print(f"wrote {out.relative_to(SITE)} and {n} images")


if __name__ == "__main__":
    main()
