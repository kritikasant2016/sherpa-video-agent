"""P3: match the article's own images to screenplay scenes, and record each match in images.json.

Usage:  python scripts/stage1/match_images.py <run_dir>
        python scripts/stage1/match_images.py <run_dir> --confirm img03 "Step 3: Fill in every field" yes "shows the full form"

Step 1 (this script, automatic): candidate matches.
  - Caption first: an image matches a section when its caption matches that section's heading
    ("Fill in every field" -> "Step 3: Fill in every field"). Images often sit far from the text they illustrate
    (e.g. a carousel near the top), so this comes first.
  - Then section: an image with no caption match matches the section it sits in.
  A scene uses a match when it cites sentences in that section.
Step 2 (the agent, by looking): open each matched image and check that it shows what the scene's voiceover
  describes; record it with --confirm (yes/no + a note). Unconfirmed matches are not used; "no" drops the match.
Matches are kept per section (not per scene number), so they survive screenplay revisions; the scenes citing
each section are listed for review. Labels are separate: a Page leftover caption is not spoken, but its image
is still used.
"""
import json
import re
import sys
from pathlib import Path

STOP = {"a", "an", "the", "of", "to", "in", "on", "for", "and", "or", "is", "it", "its", "it's", "your", "you",
        "we", "our", "if", "then", "be", "this", "that", "with", "at", "by"}


def words(t):
    t = t.lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"^step\s+\d+\s*:\s*", "", t)
    return [w for w in re.findall(r"[a-z0-9']+", t)]


def content(t):
    return {w for w in words(t) if w not in STOP}


def caption_matches(caption, heading):
    c, h = content(caption), content(heading)
    return bool(c) and (c <= h or " ".join(words(caption)) in " ".join(words(heading)))


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def scenes_citing(sp, art_sections, section):
    out = []
    for sc in sp["scenes"]:
        ids = {x for v in sc["vo"] for x in v["sources"]} | {x for t in sc["on_screen_text"] for x in t["sources"]}
        if any(art_sections.get(i) == section for i in ids):
            out.append(f"{sc['scene']}. {sc['name']}")
    return out


def match(d):
    art, imgs = load(d / "article.json"), load(d / "images.json")
    sp_path = d / "screenplay.json"
    sp = load(sp_path) if sp_path.exists() else {"scenes": []}
    sec_of = {s["id"]: s["section"] for s in art["sentences"]}
    headings = {s["section"]: s["text"] for s in art["sentences"] if s["kind"] == "heading"}
    cited = {sec_of.get(x) for sc in sp["scenes"] for v in sc["vo"] for x in v["sources"]}
    cited |= {sec_of.get(x) for sc in sp["scenes"] for t in sc["on_screen_text"] for x in t["sources"]}
    for im in imgs["images"]:
        old = {m["section"]: m for m in im.get("matches", [])}
        found = []
        for sec, head in headings.items():
            if sec in cited and sec != im["section"] and caption_matches(im["caption"], head):
                found.append((sec, "caption", f"caption '{im['caption']}' matches heading '{head}'"))
        if not found and im["section"] in cited:
            found.append((im["section"], "section", f"image sits in section '{im['section']}', which the script cites"))
        im["matches"] = []
        for sec, method, reason in found:
            prev = old.get(sec, {})
            im["matches"].append({"section": sec, "method": method, "reason": reason,
                                  "scenes": scenes_citing(sp, sec_of, sec),
                                  "confirmed": prev.get("confirmed"), "check_note": prev.get("check_note", "")})
    (d / "images.json").write_text(json.dumps(imgs, indent=1, ensure_ascii=False), encoding="utf-8")
    return imgs


def confirm(d, img_id, section, verdict, note):
    imgs = load(d / "images.json")
    im = next(i for i in imgs["images"] if i["id"] == img_id)
    m = next((m for m in im["matches"] if m["section"] == section or m["section"].endswith(section)), None)
    if m is None:
        sys.exit(f"{img_id} has no match for section {section!r}")
    m["confirmed"], m["check_note"] = verdict == "yes", note
    (d / "images.json").write_text(json.dumps(imgs, indent=1, ensure_ascii=False), encoding="utf-8")


def report(imgs):
    for im in imgs["images"]:
        if not im["matches"]:
            print(f"{im['id']} | {im['caption']} | no match")
        for m in im["matches"]:
            c = {True: "yes", False: "no", None: "not checked"}[m["confirmed"]]
            print(f"{im['id']} | {im['caption']} | {m['section']} | scenes {m['scenes']} | {m['method']} | {c}")


def main():
    if len(sys.argv) >= 7 and sys.argv[2] == "--confirm":
        confirm(Path(sys.argv[1]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
        report(load(Path(sys.argv[1]) / "images.json"))
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    report(match(Path(sys.argv[1])))


if __name__ == "__main__":
    main()
