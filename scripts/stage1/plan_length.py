"""Stage 1, step 1b (before writing): estimate the article's content load and decide the video's length (D49).

Rules (style_guide.md §1b, style_params.json "length"):
  default   3-4 min   when the content fits without rushing
  extended  up to 7 min for dense articles (e.g. a list of more than 5 items, or a method plus examples)
  parts     beyond 7 min: a short series, each part 3-5 min with its own recap and call to action
Also writes the ordered coverage inventory the validator enforces: every article section (H2) and every
sub-section / list item (H3), in the article's order, with the sentence ids that belong to it.

Usage:  python scripts/stage1/plan_length.py <run_dir>
Output: <run_dir>/length_plan.json  (tier, parts, target seconds/words, one-line reason, ordered units)
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_H2 = {"in short"}  # summary box: may be cited anywhere, not a coverage unit


def norm_title(t):
    t = re.sub(r"^(step\s*\d+\s*:\s*|\d+\.\s*)", "", t.strip(), flags=re.I)
    return re.sub(r"\s+", " ", t.replace("’", "'")).lower()


def main():
    d = Path(sys.argv[1])
    art = json.loads((d / "article.json").read_text(encoding="utf-8-sig"))
    P = json.loads((ROOT / "style_params.json").read_text(encoding="utf-8-sig"))
    L = P["length"]
    sents = art["sentences"]

    # 1) headings in order -> units (H2 = section, H3 = sub-section / list item); merge same-named H3s
    units, by_key = [], {}
    for s in sents:
        if s["kind"] != "heading":
            continue
        path = s["section"]
        h2, _, h3 = path.partition(" > ")
        if h3:  # H3 heading
            parent = h2
            if parent.lower() in SKIP_H2:
                continue
            key = (parent, norm_title(h3))
            title, level = h3, 3
        else:
            if h2.lower() in SKIP_H2:
                continue
            key, title, level, parent = (h2, None), h2, 2, None
        if key not in by_key:
            u = {"title": title, "level": level, "parent": parent, "paths": [], "ids": []}
            by_key[key] = u
            units.append(u)
        by_key[key]["paths"].append(path)
    for u in units:
        u["ids"] = [s["id"] for s in sents if s["section"] in u["paths"]]
        body = [s for s in sents if s["section"] in u["paths"] and s["kind"] != "heading"]
        u["words"] = sum(len(s["text"].split()) for s in body)
        u["ui_only"] = bool(body) and all(s["kind"] == "ui" for s in body)
    units = [u for u in units if not u["ui_only"] and u["ids"]]

    # 2) classify: list items (an H2 with more than 5 children), steps (smaller groups), sections; the closing box
    kids = {}
    for u in units:
        if u["level"] == 3:
            kids.setdefault(u["parent"], []).append(u)
    closing_paths = {s["section"] for s in sents if s["kind"] in ("closing", "cta")}
    # a run of numbered top-level sections ("1. ...", "2. ...") is a list too (e.g. "seven decisions" articles)
    numbered_h2 = [u for u in units if u["level"] == 2 and re.match(r"^\d+\.\s", u["title"])]
    h2_list = {id(u) for u in numbered_h2} if len(numbered_h2) > 5 else set()
    h2_steps = {id(u) for u in numbered_h2} if 1 < len(numbered_h2) <= 5 else set()
    for u in units:
        if id(u) in h2_list:
            u["kind"] = "list_item"
        elif id(u) in h2_steps:
            u["kind"] = "step"
        elif u["level"] == 3:
            u["kind"] = "list_item" if len(kids[u["parent"]]) > 5 else "step"
        elif set(u["paths"]) & closing_paths:
            u["kind"] = "closing"
        else:
            u["kind"] = "section"
        u["min_s"] = {"list_item": L["min_item_s"], "step": L["min_step_s"]}.get(u["kind"], 0)

    # 3) estimate the time each needs at an unrushed pace
    def need(u):
        if u["kind"] == "list_item":
            return L["est_item_s"]
        if u["kind"] == "step":
            return L["est_step_s"]
        if u["kind"] == "closing":
            return 0  # counted in the call-to-action allowance
        own_children = kids.get(u["title"], [])
        if own_children:
            return 8  # the section's own framing; its children carry the time
        return min(25, 10 + u["words"] / 40)
    est = L["fixed_s"] + sum(need(u) for u in units)
    n_items = sum(u["kind"] == "list_item" for u in units)
    n_steps = sum(u["kind"] == "step" for u in units)

    if est <= L["default"]["seconds"][1]:
        tier, parts, lo, hi = "default", 1, *L["default"]["seconds"]
        reason = f"Fits in 3-4 min: estimated {est:.0f} s for {len(units)} units ({n_items} list items, {n_steps} steps)."
    elif est <= L["extended"]["seconds"][1]:
        tier, parts = "extended", 1
        lo = max(L["extended"]["seconds"][0], round(est * 0.92))
        hi = min(L["extended"]["seconds"][1], round(est * 1.12))
        reason = (f"Too dense for 4 min without rushing: {n_items} list items and {n_steps} method steps need about "
                  f"{est:.0f} s, so extend to {lo/60:.1f}-{hi/60:.1f} min (max 7).")
    else:
        tier = "parts"
        parts = math.ceil(est / L["part"]["seconds"][1])
        lo, hi = L["part"]["seconds"]
        reason = (f"About {est:.0f} s of content is more than 7 min, so split into {parts} parts of 3-5 min, "
                  f"each with its own recap and call to action.")
    wps = P["wpm"] / 60 * L["speech_fraction"]
    words = [round(lo * wps / 5) * 5, round(hi * wps / 5) * 5] if tier != "default" else L["default"]["words"]
    plan = {"article_slug": art["slug"], "tier": tier, "parts": parts, "estimate_s": round(est),
            "target_seconds": [lo, hi], "target_words": words, "reason": reason,
            "rules": "Cover every unit, in this order. List items: name + one-line definition + the article's "
                     "example, at least min_s of VO each. No skipping, merging or reordering.",
            "units": [{"n": i + 1, "title": u["title"], "kind": u["kind"], "parent": u["parent"],
                       "min_s": u["min_s"], "ids": u["ids"]} for i, u in enumerate(units)]}
    if tier == "parts":  # split units in order into parts of roughly equal estimated time
        per = est / parts; acc = L["fixed_s"] / 2; part = 1
        for pu, u in zip(plan["units"], units):
            if acc > per * part and part < parts:
                part += 1
            pu["part"] = part; acc += need(u)
    (d / "length_plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{tier}: {reason}  target {lo}-{hi} s, {words[0]}-{words[1]} words, {len(units)} units")


if __name__ == "__main__":
    main()
