"""Stage 1, step 1: read a Sherpa Academy article and give every sentence a stable ID.

Usage:  python scripts/stage1/fetch_article.py <article_url> [--out runs] [--from-text page.txt]
Output: <out>/<slug>/article.json      {url, slug, module, title, subtitle, word_count, sentences:[...]}
        <out>/<slug>/article_numbered.md   one line per sentence: "S014 · [section] · kind · text"

Each sentence: {"id": "S014", "section": "10 endings we like > 3. Half a secret",
                "kind": "heading|para|item|excerpt|summary|closing|cta|ui|subtitle", "text": "..."}
'excerpt' marks quoted lines from Pocket FM shows (script cards / blockquotes), so writers and
checkers know those are story quotes, not the article's own claims.

--from-text: fallback if the page ever stops being server-rendered. Pass the page text copied from a
browser; lines starting with '## ' / '### ' are treated as headings, other non-empty lines as paragraphs.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[2]
TEXT_BLOCKS = {"p", "li", "h1", "h2", "h3", "h4", "blockquote", "figcaption", "td", "th", "dt", "dd"}
# Site chrome inside the article body: the closing box's sample-episode editor mock-up.
# The closing box's CTA buttons ("__actions") are KEPT as kind "cta" (decision D47): they are the article's own
# call to action, which the video's call to action must come from.
SKIP_CLASS_PARTS = ("__visual", "editor-sample")
CONTAINERS = {"div", "section", "figure", "ul", "ol", "table", "tbody", "thead", "tr", "dl", "aside", "header", "footer"}
# Sentence split: end punctuation, optional closing quote/bracket, whitespace, then an uppercase/quote/digit start.
SPLIT = re.compile(r'(?<=[.!?…])(?:["”’)\]]+)?\s+(?=["“‘(\[]?[A-Z0-9])')


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    parts, last = [], 0
    for m in SPLIT.finditer(text):
        end = m.start() + len(m.group(0).rstrip())  # keep closing quotes with the sentence
        parts.append(text[last:end].strip())
        last = m.end()
    parts.append(text[last:].strip())
    return [p for p in parts if p]


def kind_for(el, ancestors_classes):
    cls = " ".join(ancestors_classes)
    if el.name in ("h1", "h2", "h3", "h4"):
        return "heading"
    if "script-card" in cls or el.name == "blockquote" or "blockquote" in cls:
        return "excerpt"
    if "__actions" in cls:
        return "cta"  # button labels in the article's closing box, e.g. "Open your draft in Sherpa"
    if "closing" in cls:
        return "closing"
    if "screens" in cls:
        return "ui"  # product screenshots rebuilt as HTML (e.g. the Gold application form)
    if el.name == "li" or "steps" in cls or "glance" in cls or "tabs" in cls:
        return "item"
    return "para"


def has_block_child(el):
    return any(isinstance(d, Tag) and (d.name in TEXT_BLOCKS or d.name in CONTAINERS) for d in el.descendants)


def walk(el, ancestors, emit):
    """Emit leaf text blocks in document order."""
    cls_chain = ancestors + [" ".join(el.get("class", []))]
    if "__actions" in cls_chain[-1]:  # CTA buttons: one block per button label, never merged (D47)
        for a in el.find_all("a"):
            if a.get_text(strip=True):
                emit(a, cls_chain)
        return
    if el.name in TEXT_BLOCKS and not any(isinstance(d, Tag) and d.name in TEXT_BLOCKS for d in el.descendants):
        emit(el, cls_chain)
        return
    if el.name in CONTAINERS and not has_block_child(el):
        if el.get_text(strip=True):
            emit(el, cls_chain)
        return
    for c in el.children:
        if isinstance(c, Tag):
            if c.name in ("script", "style", "svg", "button", "nav", "audio", "video", "img"):
                continue
            ccls = " ".join(c.get("class", []))
            if any(k in ccls for k in SKIP_CLASS_PARTS):
                continue
            walk(c, cls_chain, emit)
        elif isinstance(c, NavigableString) and c.strip() and has_block_child(el):
            emit_text = str(c).strip()
            if len(emit_text) > 2:
                emit(None, cls_chain, emit_text)


def parse_html(html):
    soup = BeautifulSoup(html, "html.parser")
    art = soup.find("article")
    if art is None:
        raise ValueError("no <article> element; page may be client-rendered. Use --from-text.")
    titles = art.find("div", class_=re.compile(r"__titles"))
    h1 = (titles or art).find("h1")
    title = h1.get_text(" ", strip=True) if h1 else ""
    subtitle = ""
    if titles:
        sub = [t.get_text(" ", strip=True) for t in titles.find_all(["p", "div"], recursive=True)
               if t.get_text(strip=True) and t.find("h1") is None and t.get_text(" ", strip=True) != title]
        subtitle = sub[0] if sub else ""
    body = art.find("div", class_=re.compile(r"__body"))
    if body is None:
        raise ValueError("no article body found; use --from-text.")

    blocks = []  # (kind, heading_level|None, text)

    def emit(el, cls_chain, text=None):
        if text is None:
            text = el.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text).replace(" ,", ",").replace(" .", ".").strip()
        if not text:
            return
        kind = kind_for(el, cls_chain) if el is not None else "para"
        level = int(el.name[1]) if el is not None and el.name in ("h1", "h2", "h3", "h4") else None
        in_box = any("prose-box" in c for c in cls_chain)
        if in_box and kind == "para":
            kind = "summary"
        blocks.append((kind, level, text, in_box))

    for child in body.find_all(recursive=False):
        cls = " ".join(child.get("class", []))
        if "helpful" in cls or "nextText" in cls or "workspace-card" in cls:
            continue  # "Was this helpful?" and "Up next" are site chrome, not article content
        walk(child, [], emit)
    return title, subtitle, blocks


def parse_text(txt):
    lines = [l.rstrip() for l in txt.splitlines()]
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "")
    blocks = []
    for l in lines:
        if not l.strip() or l.startswith("# "):
            continue
        if l.startswith("### "):
            blocks.append(("heading", 3, l[4:].strip(), False))
        elif l.startswith("## "):
            blocks.append(("heading", 2, l[3:].strip(), False))
        elif l.lstrip().startswith(("- ", "* ")):
            blocks.append(("item", None, l.lstrip()[2:].strip(), False))
        elif l.startswith("> "):
            blocks.append(("excerpt", None, l[2:].strip(), False))
        else:
            blocks.append(("para", None, l.strip(), False))
    return title, "", blocks


def build(url, title, subtitle, blocks):
    path = [p for p in urlparse(url).path.split("/") if p]
    module = path[1] if len(path) >= 3 and path[0] == "academy" else (path[-2] if len(path) >= 2 else "")
    slug = path[-1] if path else "article"
    sentences, h2, h3 = [], "", ""
    n = 0

    def add(kind, text, section):
        nonlocal n
        n += 1
        sentences.append({"id": f"S{n:03d}", "section": section, "kind": kind, "text": text})

    if subtitle:
        add("subtitle", subtitle, "(title)")
    was_in_box = False
    for kind, level, text, in_box in blocks:
        if was_in_box and not in_box:
            h2, h3 = "", ""  # the "In short" box has its own heading; text after it is the intro
        was_in_box = in_box
        if kind == "heading":
            if level and level <= 2:
                h2, h3 = text, ""
            else:
                h3 = text
            add("heading", text, (h2 or "(intro)") + (f" > {h3}" if h3 else ""))
            continue
        section = (h2 or "(intro)") + (f" > {h3}" if h3 else "")
        if kind == "summary" and not h2:
            section = "In short"
        for s in split_sentences(text):
            add(kind, s, section)
    words = sum(len(s["text"].split()) for s in sentences if s["kind"] != "excerpt")
    return {
        "url": url, "slug": slug, "module": module, "title": title, "subtitle": subtitle,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "word_count_excluding_excerpts": words,
        "excerpt_word_count": sum(len(s["text"].split()) for s in sentences if s["kind"] == "excerpt"),
        "sentence_count": len(sentences),
        "sentences": sentences,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", default=str(ROOT / "runs"))
    ap.add_argument("--from-text")
    a = ap.parse_args()
    if a.from_text:
        title, subtitle, blocks = parse_text(Path(a.from_text).read_text(encoding="utf-8"))
    else:
        r = requests.get(a.url, headers={"User-Agent": "Mozilla/5.0 (sherpa-video-agent)"}, timeout=30)
        r.raise_for_status()
        r.encoding = "utf-8"
        try:
            title, subtitle, blocks = parse_html(r.text)
        except ValueError as e:
            sys.exit(f"PARSE_FAILED: {e}")
    art = build(a.url, title, subtitle, blocks)
    if art["sentence_count"] < 10:
        sys.exit("PARSE_FAILED: fewer than 10 sentences found; use --from-text with the page text.")
    d = Path(a.out) / art["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "article.json").write_text(json.dumps(art, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {art['title']}", f"module: {art['module']} · url: {art['url']}", ""]
    lines += [f"{s['id']} · [{s['section']}] · {s['kind']} · {s['text']}" for s in art["sentences"]]
    (d / "article_numbered.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{art['sentence_count']} sentences, {art['word_count_excluding_excerpts']} words "
          f"(+{art['excerpt_word_count']} in show excerpts) -> {d}")


if __name__ == "__main__":
    main()
