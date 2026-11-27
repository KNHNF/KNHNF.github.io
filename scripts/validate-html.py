#!/usr/bin/env python3
"""Structural HTML checks for the static pages in this repo. Standard library only.

This is not the W3C validator. It checks the things that most often break
a small static page: doctype, lang, charset, viewport, title, description,
canonical, unique ids, img alt, balanced tags, valid JSON-LD.
For full validation run the Nu validator (https://validator.w3.org/nu/) on index.html.
Exit code 1 if any check fails.
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.ids = [], [], set()
        self.meta, self.has = {}, set()
        self.in_title = self.in_ld = False
        self.title = ""
        self.ld = []
        self.lang = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append(f"duplicate id {a['id']}")
            self.ids.add(a["id"])
        if tag == "meta":
            if "charset" in a:
                self.has.add("charset")
            if a.get("name"):
                self.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.has.add("canonical")
        if tag == "img" and "alt" not in a:
            self.errors.append("img without alt")
        if tag == "title":
            self.in_title = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
            self.ld.append("")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script":
            self.in_ld = False
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unbalanced </{tag}>")
            if tag in self.stack:
                while self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()

    def handle_data(self, d):
        if self.in_title:
            self.title += d
        if self.in_ld:
            self.ld[-1] += d


fail = 0
for page in sorted(ROOT.glob("*.html")):
    raw = page.read_text(encoding="utf-8")
    p = P()
    p.feed(raw)
    errs = list(p.errors)
    if not raw.lstrip().lower().startswith("<!doctype html>"):
        errs.append("missing doctype")
    if not p.lang:
        errs.append("html lang missing")
    for k in ("charset", "canonical"):
        if k not in p.has:
            errs.append(f"missing {k}")
    if "width=device-width" not in p.meta.get("viewport", ""):
        errs.append("missing responsive viewport")
    if not p.title.strip():
        errs.append("empty title")
    elif len(p.title) > 70:
        errs.append(f"title is {len(p.title)} chars, over 70")
    d = p.meta.get("description", "")
    if not d:
        errs.append("missing meta description")
    elif len(d) > 170:
        errs.append(f"description is {len(d)} chars, over 170")
    if p.stack:
        errs.append(f"unclosed tags: {p.stack}")
    if len(re.findall(r"<h1[ >]", raw)) != 1:
        errs.append("page should have exactly one h1")
    for blob in p.ld:
        try:
            json.loads(blob)
        except ValueError as e:
            errs.append(f"invalid JSON-LD: {e}")
    print(f"{page.name}: " + ("OK" if not errs else "FAIL"))
    for e in errs:
        print("  - " + e)
    fail += bool(errs)
sys.exit(1 if fail else 0)
