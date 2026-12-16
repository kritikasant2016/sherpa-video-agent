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
from urllib.parse import parse_qs, urljoin, urlparse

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
        for img in el.find_all("img"):  # P3: images inside a leaf block
            emit(img, cls_chain, image=True)
        return
    if el.name in CONTAINERS and not has_block_child(el):
        if el.get_text(strip=True):
            emit(el, cls_chain)
        for img in el.find_all("img"):
            emit(img, cls_chain, image=True)
        return
    for c in el.children:
        if isinstance(c, Tag):
            if c.name == "img":  # P3: images are recorded (not sentences) so the video can use them
                emit(c, cls_chain, image=True)
                continue
            if c.name in ("script", "style", "svg", "button", "nav", "audio", "video"):
                continue
            ccls = " ".join(c.get("class", []))
            if any(k in ccls for k in SKIP_CLASS_PARTS):
                continue
            walk(c, cls_chain, emit)
        elif isinstance(c, NavigableString) and c.strip() and has_block_child(el):
            emit_text = str(c).strip()
            if len(emit_text) > 2:
                emit(None, cls_chain, emit_text)


COUNTER = re.compile(r"^(screen|step|slide)\s+\d+\s+of\s+\d+\.?$", re.I)


def image_info(img):
    """P3: an article image with its own source URL, alt text and caption. The caption is the text of the
    largest container that holds only this image (e.g. one carousel panel), minus counters like 'Screen 2 of 7'."""
    src = img.get("src") or img.get("data-src") or ""
    if not src:
        return None
    q = parse_qs(urlparse(src).query)
    if "url" in q:  # Next.js image proxy: download the original asset
        src = q["url"][0]
    box = img
    while box.parent is not None and box.parent.name not in ("body", "article") and len(box.parent.find_all("img")) == 1:
        box = box.parent
    texts = [t for t in (re.sub(r"\s+", " ", s).strip() for s in box.stripped_strings) if t and not COUNTER.match(t)]
    if not texts:  # carousel: images in one strip, captions in a parallel list marked "Screen k of N"
        anc = box.parent
        for _ in range(4):
            if anc is None or anc.name in ("body", "article"):
                break
            imgs = anc.find_all("img")
            segs, cur = [], None
            for t in (re.sub(r"\s+", " ", x).strip() for x in anc.stripped_strings):
                if COUNTER.match(t):
                    cur = []
                    segs.append(cur)
                elif cur is not None and t:
                    cur.append(t)
            if len(imgs) > 1 and len(segs) >= len(imgs):
                texts = segs[imgs.index(img)]
                break
            anc = anc.parent
    fig = img.find_parent("figure")
    figcap = fig.find("figcaption").get_text(" ", strip=True) if fig and fig.find("figcaption") else ""
    return {"src": src, "alt": img.get("alt", "").strip(), "caption": figcap or (texts[0] if texts else ""),
            "caption_text": " ".join(texts)[:500]}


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

    def emit(el, cls_chain, text=None, image=False):
        if image:
            info = image_info(el)
            if info:
                blocks.append(("image", None, info, any("prose-box" in c for c in cls_chain)))
            return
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
    images = []
    was_in_box = False
    for kind, level, text, in_box in blocks:
        if was_in_box and not in_box:
            h2, h3 = "", ""  # the "In short" box has its own heading; text after it is the intro
        was_in_box = in_box
        if kind == "image":  # P3: where the image sits: its section and the sentence just before it
            images.append({**text, "section": (h2 or "(intro)") + (f" > {h3}" if h3 else ""),
                           "after_id": sentences[-1]["id"] if sentences else None})
            continue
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
    for im in images:  # the sentence the image sits next to: its caption's sentence if found, else the one before
        cap = im["caption"].rstrip(".").lower()
        hit = next((s["id"] for s in sentences if cap and s["text"].rstrip(".").lower() == cap
                    and s["section"].startswith(im["section"].split(" > ")[0])), None)
        im["near_id"] = hit or im.pop("after_id")
        im.pop("after_id", None)
    words = sum(len(s["text"].split()) for s in sentences if s["kind"] != "excerpt")
    return {
        "url": url, "slug": slug, "module": module, "title": title, "subtitle": subtitle,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "word_count_excluding_excerpts": words,
        "excerpt_word_count": sum(len(s["text"].split()) for s in sentences if s["kind"] == "excerpt"),
        "sentence_count": len(sentences),
        "sentences": sentences,
        "_images": images,
    }


def save_images(images, url, d, slug):
    """P3: download every article image and write d/images.json. Image files go in the run folder's images/
    when the run folder is outside the repo, otherwise in the cache, so they are never committed."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from sherpa_env import cache_dir
    inside_repo = ROOT in d.resolve().parents
    img_dir = (cache_dir() / "images" / slug) if inside_repo else (d / "images")
    img_dir.mkdir(parents=True, exist_ok=True)

    def shown(p):  # never write a personal absolute path into a committed file
        try:
            return "<cache>/" + p.relative_to(cache_dir()).as_posix()
        except ValueError:
            return p.as_posix()
    seen, out = {}, []
    for im in images:
        full = urljoin(url, im["src"])
        if full in seen:  # the same asset reused (e.g. in the closing box): record it once
            seen[full]["also_at"].append(im["near_id"])
            continue
        n = len(out) + 1
        name = f"img{n:02d}_" + re.sub(r"[^A-Za-z0-9._-]", "_", Path(urlparse(full).path).name)[-60:]
        try:
            r = requests.get(full, headers={"User-Agent": "Mozilla/5.0 (sherpa-video-agent)"}, timeout=30)
            r.raise_for_status()
            (img_dir / name).write_bytes(r.content)
            file, err = shown(img_dir / name), None
        except requests.RequestException as e:
            file, err = None, str(e)[:120]
        rec = {"id": f"img{n:02d}", "url": full, "file": file, "alt": im["alt"], "caption": im["caption"],
               "caption_text": im["caption_text"], "section": im["section"], "near_id": im["near_id"],
               "also_at": [], "matches": []}
        if err:
            rec["download_error"] = err
        seen[full] = rec
        out.append(rec)
    (d / "images.json").write_text(json.dumps({"image_dir": shown(img_dir), "images": out}, indent=1, ensure_ascii=False),
                                   encoding="utf-8")
    print(f"{len(out)} images -> {img_dir}")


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
    images = art.pop("_images", [])
    d = Path(a.out) / art["slug"]
    d.mkdir(parents=True, exist_ok=True)
    if not a.from_text:
        save_images(images, a.url, d, art["slug"])
    (d / "article.json").write_text(json.dumps(art, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {art['title']}", f"module: {art['module']} · url: {art['url']}", ""]
    lines += [f"{s['id']} · [{s['section']}] · {s['kind']} · {s['text']}" for s in art["sentences"]]
    (d / "article_numbered.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{art['sentence_count']} sentences, {art['word_count_excluding_excerpts']} words "
          f"(+{art['excerpt_word_count']} in show excerpts) -> {d}")


if __name__ == "__main__":
    main()
