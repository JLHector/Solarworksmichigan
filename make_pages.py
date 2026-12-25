#!/usr/bin/env python3
"""Regenerate one HTML file per page from index.html.

index.html holds the whole site. Every other .html file is a copy of it with
its own title, description and share preview, so each address works on its own.
Edit index.html, run `python3 make_pages.py`, then commit everything.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://solarworksmichigan.com"
NAME = "Solar Works Michigan"
SHARE_IMAGE = f"{SITE}/img/ground-array-2.jpg"

# path: (title, description)
PAGES = {
    "/": ("Solar design, service & monitoring in Michigan",
          "Solar design, repairs, installs and monitoring across Michigan from Jamie Hector, a solar designer and technician based in Standish. Call or text (989) 313-3072."),
    "/products": ("Solar panels, inverters & batteries",
                  "The solar equipment Jamie designs with, installs and services in Michigan: inverters, batteries, panels, generators and the parts that tie them together."),
    "/products/inverters": ("Solar inverters",
                            "Hybrid inverters for whole-home backup, off-grid inverters for cabins and shops, and Enphase microinverters for grid-tied roofs."),
    "/products/batteries": ("Solar batteries",
                            "Lithium iron phosphate (LFP) batteries for home backup and off-grid systems, sized to what you actually run."),
    "/products/panels": ("Solar panels",
                         "The solar panels Jamie trusts on Michigan roofs and ground mounts."),
    "/products/controls": ("Solar controls & combiners",
                           "The parts that tie solar, batteries, the grid and a generator together."),
    "/products/bos": ("Balance of system parts",
                      "The parts between the panels and your house that keep everything safe, protected and up to code."),
    "/products/generators": ("Standby generators",
                             "Standby power that kicks in when the grid goes down, installed and serviced in Michigan."),
    "/installs": ("Solar installs in mid-Michigan",
                  "Ground mounts, rooftop solar, battery backup and off-grid systems built for homes, farms, shops and cabins across mid-Michigan."),
    "/monitoring": ("Solar monitoring",
                    "Your solar app is free, but nobody checks it. Jamie watches it for you and reaches out when something's off."),
    "/services": ("Solar repair & service",
                  "Installer went out of business? Inverter throwing codes? Solar service on every major brand, across Michigan."),
    "/booking": ("Book a call with a solar technician",
                 "Talk to a real solar technician. 15, 30 and 60 minute calls with set prices. Call or text (989) 313-3072 to pick a time."),
    "/faq": ("Solar questions, answered",
             "Straight answers about solar service, monitoring, parts, warranties and service area in Michigan."),
    "/about": ("About Jamie Hector",
               "Meet Jamie Hector, the solar designer and technician behind Solar Works Michigan, based in Standish."),
    "/contact": ("Contact",
                 "Call or text Jamie at (989) 313-3072 for solar quotes, repairs and monitoring anywhere in Michigan."),
}

START, END = "<!--page-head-->", "<!--/page-head-->"


def full_title(path):
    title = PAGES[path][0]
    return f"{NAME} | {title}" if path == "/" else f"{title} | {NAME}"


def head(path):
    esc = lambda t: html.escape(t, quote=True)
    titles = json.dumps({p: full_title(p) for p in PAGES}).replace("<", "\\u003c")
    if path is None:
        tags = f'<title>Page not found | {NAME}</title><meta name="robots" content="noindex">'
    else:
        title, desc = esc(full_title(path)), esc(PAGES[path][1])
        url = SITE + path
        tags = "\n".join([
            f"<title>{title}</title>",
            f'<meta name="description" content="{desc}">',
            f'<link rel="canonical" href="{url}">',
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">',
            f'<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">',
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SHARE_IMAGE}">',
            '<meta name="twitter:card" content="summary_large_image">',
        ])
    return f"{START}{tags}<script>window.__swTitles={titles}</script>{END}"


def main():
    source = (ROOT / "index.html").read_text()
    pattern = re.compile(re.escape(START) + ".*?" + re.escape(END), re.S)
    if len(pattern.findall(source)) != 1:
        raise SystemExit("index.html needs exactly one page-head block")
    build = lambda path: pattern.sub(lambda _: head(path), source)
    for path in PAGES:
        out = ROOT / ("index.html" if path == "/" else path[1:] + ".html")
        out.parent.mkdir(exist_ok=True)
        out.write_text(build(path))
    (ROOT / "404.html").write_text(build(None))
    urls = "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in PAGES)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Wrote {len(PAGES)} pages")


if __name__ == "__main__":
    main()
