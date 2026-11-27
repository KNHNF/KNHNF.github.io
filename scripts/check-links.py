#!/usr/bin/env python3
"""Link checker for the static pages in this repo.

Usage:
  python3 scripts/check-links.py            offline: local files and fragments only
  python3 scripts/check-links.py --online   also request every external URL

Exit code 1 if any link is broken. Standard library only.
"""
import re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ONLINE = "--online" in sys.argv


class Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append((tag, a[key]))
        if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            m = re.search(r"url=(\S+)", a.get("content", ""), re.I)
            if m:
                self.links.append(("meta-refresh", m.group(1)))
        if tag == "meta" and a.get("content", "").startswith("http") and a.get("property", "").startswith("og:url"):
            self.links.append(("og:url", a["content"]))


def fetch(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "link-check/1.0"})
    try:
        return urllib.request.urlopen(req, timeout=15).status
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):
            req = urllib.request.Request(url, headers={"User-Agent": "link-check/1.0"})
            try:
                return urllib.request.urlopen(req, timeout=15).status
            except urllib.error.HTTPError as e2:
                return e2.code
        return e.code
    except Exception as e:
        return str(e)


bad, seen = 0, set()
for page in sorted(ROOT.glob("*.html")):
    c = Collector()
    c.feed(page.read_text(encoding="utf-8"))
    for tag, url in c.links:
        if url.startswith(("mailto:", "tel:", "data:", "javascript:")):
            continue
        if url.startswith(("http://", "https://")):
            if not ONLINE or url in seen:
                continue
            seen.add(url)
            st = fetch(url)
            ok = st == 200
            print(("OK   " if ok else "FAIL ") + f"{page.name}: {url} -> {st}")
            bad += not ok
        elif url.startswith("#"):
            ok = url[1:] in c.ids or url == "#"
            print(("OK   " if ok else "FAIL ") + f"{page.name}: {url}")
            bad += not ok
        else:
            target = ROOT / url.split("#")[0].split("?")[0].lstrip("/")
            ok = target.exists()
            print(("OK   " if ok else "FAIL ") + f"{page.name}: {url}")
            bad += not ok
print(f"{bad} broken" + ("" if ONLINE else " (offline run, external URLs not requested)"))
sys.exit(1 if bad else 0)
