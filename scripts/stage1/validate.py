"""Stage 1: deterministic checks on every agent output. Exit code 1 if any ERROR.

Usage:
  python scripts/stage1/validate.py extraction  runs/<slug>
  python scripts/stage1/validate.py screenplay  runs/<slug>
  python scripts/stage1/validate.py factcheck   runs/<slug> [--target screenplay|storyboard]
  python scripts/stage1/validate.py storyboard  runs/<slug>
  python scripts/stage1/validate.py all         runs/<slug>     (whatever files exist)

What is checked (and why) is listed in each function. LLM judgement is never trusted for anything a
script can check: quotes must be verbatim, ids must exist, words and seconds are counted, timelines must join up.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import compute, count_words, load_params  # noqa: E402


class Report:
    def __init__(self, name):
        self.name, self.errors, self.warnings = name, [], []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warnings.append(m)

    def show(self):
        status = "FAIL" if self.errors else "OK"
        print(f"[{status}] {self.name}: {len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        for e in self.errors:
            print(f"   ERROR  {e}")
        for w in self.warnings:
            print(f"   warn   {w}")
        return not self.errors


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def load(d, name):
    p = d / name
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else None


def schema_check(rep, obj, schema_name):
    schema = json.loads((ROOT / "schemas" / schema_name).read_text(encoding="utf-8-sig"))
    for e in sorted(jsonschema.Draft202012Validator(schema).iter_errors(obj), key=lambda e: list(e.path)):
        rep.err(f"schema {'/'.join(map(str, e.path)) or '(root)'}: {e.message[:160]}")


def length_targets(d, p):
    """Seconds/words the run must hit: from length_plan.json (D49) if present, else the 3-4 min default."""
    lp = load(d, "length_plan.json")
    if lp:
        return lp["target_words"], lp["target_seconds"], lp
    return p["target_words"], p["target_seconds"], None


def norm_words(t):
    return re.sub(r"[^a-z0-9 ]", " ", t.lower().replace("’", "'").replace("'", "")).split()


def check_coverage(rep, sp, tm, plan):
    """D50: every article section and list item appears, in the article's order; list items get min VO time
    and are named. Fails the run on anything missing, out of order, or rushed."""
    part = sp.get("part")
    units = [u for u in plan["units"] if part is None or u.get("part", 1) == part]
    lines = []  # (position, sources, seconds, text)
    for si, (sc, ts) in enumerate(zip(sp["scenes"], tm["scenes"])):
        for li, (v, tv) in enumerate(zip(sc["vo"], ts["vo"])):
            lines.append(((si, li), set(v["sources"]), tv["end_s"] - tv["start_s"], v["line"]))
        for t in sc["on_screen_text"]:
            lines.append(((si, 99), set(t["sources"]), 0.0, t["text"]))
    first, missing = {}, []
    for u in units:
        ids = set(u["ids"])
        hits = [ln for ln in lines if ln[1] & ids]
        if not hits:
            missing.append(u); continue
        first[u["n"]] = min(h[0] for h in hits)
        if u["kind"] == "list_item":
            secs = sum(h[2] for h in hits if h[2] > 0)
            if secs + 1e-6 < u["min_s"]:
                rep.err(f"list item '{u['title']}' gets {secs:.1f} s of VO; minimum is {u['min_s']} s")
            title = norm_words(re.sub(r"^\d+\.\s*", "", u["title"]))
            if not any(" ".join(title) in " ".join(norm_words(h[3])) for h in hits):
                rep.err(f"list item '{u['title']}' is never named (in VO or on screen)")
        elif u["kind"] == "step" and u["min_s"]:
            secs = sum(h[2] for h in hits if h[2] > 0)
            if secs + 1e-6 < u["min_s"]:
                rep.warn(f"step '{u['title']}' gets {secs:.1f} s of VO; aim for {u['min_s']} s")
    for u in missing:
        rep.err(f"coverage: unit {u['n']} '{u['title']}' ({u['kind']}) never appears - cite its sentences")
    seq = [u for u in units if u["n"] in first]
    for a, b in zip(seq, seq[1:]):
        if first[b["n"]] < first[a["n"]]:
            rep.err(f"order: '{b['title']}' first appears (scene {first[b['n']][0] + 1}) before "
                    f"'{a['title']}' (scene {first[a['n']][0] + 1}); the article has it after")
    print(f"   info   coverage: {len(first)}/{len(units)} units present"
          + (f", plan '{plan['tier']}' part {part}" if part else f", plan '{plan['tier']}'"))


SPOILER = re.compile(r"^\s*spoilers?\b", re.I)
# P7: the generic Sherpa call to action, added when none of the last 5 VO lines mentions Sherpa
CTA_CRAFT = "Open your draft in Sherpa and try it on your next episode."
CTA_PLATFORM = "Open Sherpa and take your next step."
PLATFORM_MODULE = re.compile(r"(^|-)(earn|earning|earnings|grow|audience|discover|discovery|safe|safety|support|review|reviews|contract|contracts|payout|payouts)(-|$)", re.I)


def cta_text(art):
    """P7: which generic CTA this article gets, from its module."""
    return CTA_PLATFORM if PLATFORM_MODULE.search(art.get("module", "") or "") else CTA_CRAFT


NUM = re.compile(r"\b\d[\d,.]*\b|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|thousand|million)\b", re.I)


W = r"(?:\d[\d,.]*|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|thousand|million|billion)"


def count_numbers(sent):
    """P8: count distinct quantities. 'fifty thousand' is one; a range 'X to Y' or 'X-Y' is one; 'one' is not counted
    (mostly a pronoun); 'Episode N' labels and list ordinals ('One,' / 'Step three') are not quantities."""
    t = re.sub(r"\b(?:episodes?|ep|steps?|number|chapter)\s+" + W, " ", sent, flags=re.I)
    t = re.sub(r"^\s*" + W + r"\s*[,:.]", " ", t, flags=re.I)
    t = re.sub(W + r"(?:\s+" + W + r")+", "N", t, flags=re.I)
    t = re.sub(r"(?:N|" + W + r")\s*(?:to|-|–)\s*(?:N|" + W + r")", "N", t, flags=re.I)
    return len(re.findall(r"\bN\b|" + r"\b" + W + r"\b", t, flags=re.I))


def check_clarity(sp, art, rep):
    """P8: warn on long spoken sentences and on sentences with two or more numbers (excerpts exempt)."""
    excerpt = {x["id"] for x in art["sentences"] if x["kind"] == "excerpt"}
    for sc in sp["scenes"]:
        for j, v in enumerate(sc["vo"], 1):
            if v.get("cta_added") or (v["sources"] and set(v["sources"]) <= excerpt):
                continue
            for sent in re.split(r"(?<=[.!?])\s+", v["line"].strip()):
                n = len(sent.split())
                if n > 20:
                    rep.warn(f"P8: s{sc['scene']}.vo{j} has a {n}-word sentence; split it for the ear: {sent[:50]!r}")
                if count_numbers(sent) >= 2:
                    rep.warn(f"P8: s{sc['scene']}.vo{j} has two or more numbers in one sentence: {sent[:50]!r}")


def check_cta(sp, art, rep):
    """P7: the last 5 VO lines must mention Sherpa, else the last line is the generic CTA (cta_added: true)."""
    vo = [v for sc in sp["scenes"] for v in sc["vo"]]
    want = cta_text(art)
    for v in vo:
        if v.get("cta_added"):
            if v["line"].strip() != want:
                rep.err(f"P7: cta_added line must be exactly {want!r}, got {v['line']!r}")
            if v is not vo[-1]:
                rep.err("P7: the cta_added line must be the very last VO line")
            if v.get("sources"):
                rep.err("P7: the cta_added line takes no sources")
    if vo and not any("sherpa" in v["line"].lower() for v in vo[-5:]):
        rep.err(f"P7: none of the last 5 VO lines mentions Sherpa; add {want!r} as the last line with cta_added: true")
    if vo and vo[-1].get("cta_added"):
        last = sp["scenes"][-1]
        if not any(t["text"].strip() == want for t in last["on_screen_text"]):
            rep.err("P7: show the cta_added line on the end card (on_screen_text of the last scene)")

BODY = ("context", "point", "example")


def check_images(rep, d, art, sp):
    """P3: a scene that covers a section with a confirmed matching article image must use it (scene 'images').
    Recap and preview scenes only summarise, so they're exempt. Unconfirmed matches are listed as warnings."""
    imgs = load(d, "images.json")
    if imgs is None:
        return
    sec_of = {s["id"]: s["section"] for s in art["sentences"]}
    known = {i["id"] for i in imgs["images"]}
    for sc in sp["scenes"]:
        for x in sc.get("images", []):
            if x not in known:
                rep.err(f"s{sc['scene']}: uses unknown image {x}")
        if sc["purpose"] in ("recap", "preview"):
            continue
        ids = {x for v in sc["vo"] for x in v["sources"]} | {x for t in sc["on_screen_text"] for x in t["sources"]}
        secs = {sec_of.get(i) for i in ids}
        for im in imgs["images"]:
            for m in im.get("matches", []):
                if m["section"] in secs and im["id"] not in sc.get("images", []):
                    if m.get("confirmed") is True:
                        rep.err(f"s{sc['scene']}: covers '{m['section']}' but doesn't use its article image "
                                f"{im['id']} ('{im['caption']}'); add it to the scene's images")
                    elif m.get("confirmed") is None:
                        rep.warn(f"s{sc['scene']}: image {im['id']} matches '{m['section']}' but isn't checked yet "
                                 f"(match_images.py --confirm)")


def check_opening(rep, art, sp):
    """P2: hook from the article's opening (never the summary box or a spoiler line), then a preview
    that uses every summary-box item and nothing else, then the body. A spoiler line is kept as an
    on-screen note right after the hook. Replaces D50's 'no previews' rule. Applies to every screenplay."""
    preview = {s["id"] for s in art["sentences"] if s["section"] == "In short" and s["kind"] != "heading"}
    spoiler = {s["id"] for s in art["sentences"] if SPOILER.match(s["text"])}
    # P6: a para straight after a spoiler line in the same section continues it ("This covers Episodes 1 to 200")
    ss = art["sentences"]
    for a, b in zip(ss, ss[1:]):
        if a["id"] in spoiler and b["section"] == a["section"] and b["kind"] == "para" and re.search(r"\bcovers\b", b["text"], re.I):
            spoiler.add(b["id"])
    sc = sp["scenes"]
    if sc[0]["purpose"] != "hook":
        rep.err("P2: scene 1 must be the hook")
    first = next((v for v in sc[0]["vo"] if v["sources"]), None)
    if first is None:
        rep.err("P2: the hook has no sourced VO line from the article's opening")
    elif set(first["sources"]) & (preview | spoiler):
        rep.err("P2: the hook must open on the article's opening, not the summary box or a spoiler line")
    hook_ids = {x for s in sc if s["purpose"] == "hook" for v in s["vo"] for x in v["sources"]}
    if hook_ids & spoiler:
        rep.err("P2: a spoiler line is read in the hook; show it as an on-screen note after the hook")
    if spoiler and sp.get("article_type") == "case-study":
        # P7: case studies show the spoiler note first, in the opening scene, before the hook's story
        if not any(set(t["sources"]) & spoiler for t in sc[0]["on_screen_text"]):
            rep.err("P7: case study: the spoiler note must be on screen in scene 1, as the very first thing")
    elif spoiler:
        after = next((i for i, s in enumerate(sc) if s["purpose"] != "hook"), None)
        shown = after is not None and any(set(t["sources"]) & spoiler for t in sc[after]["on_screen_text"])
        if not shown:
            rep.err("P2: the spoiler line must be an on-screen note in the scene right after the hook")
    if not preview:
        rep.warn("P2: article has no summary box; no preview checked")
        return
    pv = [i for i, s in enumerate(sc) if s["purpose"] == "preview"]
    if not pv:
        rep.err("P2: no preview scene (purpose 'preview') built from the summary box")
        return
    body = [i for i, s in enumerate(sc) if s["purpose"] in BODY]
    if body and max(pv) > min(body):
        rep.err("P2: the preview must come after the hook and before the body")
    cited = set()
    for i in pv:
        for j, v in enumerate(sc[i]["vo"], 1):
            extra = set(v["sources"]) - preview
            if extra:
                rep.err(f"P2: s{i + 1}.vo{j} in the preview cites non-summary sentences {sorted(extra)}")
            cited |= set(v["sources"])
            if len(v["line"].split()) > 15:
                rep.warn(f"P2: s{i + 1}.vo{j} preview line is {len(v['line'].split())} words; name the topic, don't explain it")
        for t in sc[i]["on_screen_text"]:
            if set(t["sources"]) - preview - spoiler:
                rep.err(f"P2: preview on-screen text {t['text'][:40]!r} cites non-summary sentences")
            cited |= set(t["sources"])
    missing = sorted(preview - cited)
    if missing:
        rep.err(f"P2: preview leaves out summary-box items {missing}")
    for i in body:
        for j, v in enumerate(sc[i]["vo"], 1):
            if v["sources"] and set(v["sources"]) <= preview:
                rep.warn(f"P2: s{i + 1}.vo{j} repeats a preview item as its own point; cite where the article covers it")


def check_extraction(d):
    """Every quote must appear verbatim in the sentence it cites (brief: 'linking each to the exact sentence')."""
    rep = Report("extraction")
    art, ex = load(d, "article.json"), load(d, "extraction.json")
    if ex is None:
        rep.err("extraction.json missing")
        return rep
    schema_check(rep, ex, "extraction.schema.json")
    sents = {s["id"]: s for s in art["sentences"]}
    items = [("core_idea", ex.get("core_idea", {}))] + [(k["id"], k) for k in ex.get("key_points", [])] + \
            [(e["id"], e) for e in ex.get("examples", [])]
    for label, it in items:
        for src in it.get("sources", []):
            s = sents.get(src.get("id"))
            if s is None:
                rep.err(f"{label}: cites unknown id {src.get('id')}")
            elif norm(src.get("quote", "")) not in norm(s["text"]):
                rep.err(f"{label}: quote not verbatim in {src['id']}: {src.get('quote', '')[:70]!r}")
            elif s["kind"] == "heading":
                rep.warn(f"{label}: cites a heading ({src['id']}) - prefer body sentences")
    kp_ids = {k["id"] for k in ex.get("key_points", [])}
    for e in ex.get("examples", []):
        for k in e.get("supports", []):
            if k not in kp_ids:
                rep.err(f"{e['id']}: supports unknown key point {k}")
    return rep


def check_screenplay(d):
    """Schema, real source ids, 450-600 spoken words, 180-240 s at the measured WPM, hook timing."""
    rep = Report("screenplay")
    art, sp = load(d, "article.json"), load(d, "screenplay.json")
    if sp is None:
        rep.err("screenplay.json missing")
        return rep
    schema_check(rep, sp, "screenplay.schema.json")
    if rep.errors:
        return rep
    p = load_params()
    if p.get("provisional"):
        rep.warn("style_params.json is PROVISIONAL (Stage 0 not finished) - timing is approximate")
    ids = {s["id"] for s in art["sentences"]}
    for i, sc in enumerate(sp["scenes"], 1):
        if sc["scene"] != i:
            rep.err(f"scene numbering: expected {i}, got {sc['scene']}")
        for j, v in enumerate(sc["vo"], 1):
            bad = [x for x in v["sources"] if x not in ids]
            if bad:
                rep.err(f"s{i}.vo{j}: unknown source ids {bad}")
            if not v["sources"] and not v.get("bridge") and not v.get("cta_added"):
                rep.err(f"s{i}.vo{j}: no sources and not marked bridge: {v['line'][:60]!r}")
        for j, t in enumerate(sc["on_screen_text"], 1):
            bad = [x for x in t["sources"] if x not in ids]
            if bad:
                rep.err(f"s{i}.txt{j}: unknown source ids {bad}")
    tm = compute(sp, p)
    words_t, secs_t, plan = length_targets(d, p)
    lo, hi = words_t
    if not lo <= tm["total_words"] <= hi:
        rep.err(f"spoken words {tm['total_words']} outside {lo}-{hi}")
    slo, shi = secs_t
    if not slo <= tm["total_s"] <= shi:
        rep.err(f"estimated runtime {tm['total_s']} s outside {slo}-{shi} s (at {p['wpm']} wpm)")
    if sp["scenes"][0]["purpose"] != "hook":
        rep.err("scene 1 must be the hook")
    pt = p["per_type"].get(sp["article_type"], {})
    if pt:
        if tm["scenes"][0]["end_s"] > pt["hook_max_s"]:
            rep.warn(f"hook runs {tm['scenes'][0]['end_s']} s; style guide max for {sp['article_type']} is {pt['hook_max_s']} s")
        scale = secs_t[1] / p["target_seconds"][1]  # longer videos get proportionally more scenes (D49)
        a, b = round(pt["scenes"][0] * scale), round(pt["scenes"][1] * scale)
        if not a <= len(sp["scenes"]) <= b:
            rep.warn(f"{len(sp['scenes'])} scenes; style guide range for {sp['article_type']} is {a}-{b}")
        promise = [t for sc, t in zip(sp["scenes"], tm["scenes"]) if sc["purpose"] == "promise"]
        if not promise:
            rep.warn("no scene with purpose 'promise' - the style guide asks the viewer to be told what they'll get")
        elif "promise_by_s" in pt and promise[0]["end_s"] > pt["promise_by_s"]:
            rep.warn(f"promise lands at {promise[0]['end_s']} s; style guide wants it by {pt['promise_by_s']} s")
    # viewer-and-goal brief (D47): the action must come from the article, ideally its own CTA/closing box
    kinds = {s["id"]: s["kind"] for s in art["sentences"]}
    b = sp.get("brief")
    if b is None:
        rep.warn("no viewer-and-goal brief (written before D47?)")
    else:
        for fld in ("goal_sources", "action_sources"):
            bad = [x for x in b.get(fld, []) if x not in ids]
            if bad:
                rep.err(f"brief.{fld}: unknown ids {bad}")
        has_closing = any(k in ("cta", "closing") for k in kinds.values())
        if has_closing and not any(kinds.get(x) in ("cta", "closing") for x in b.get("action_sources", [])):
            rep.warn("brief.action does not cite the article's cta/closing sentences")
        # P7: the approved generic CTA (cta_added, and its end-card copy) is allowed; any other Sherpa mention still needs the article
        approved = (CTA_CRAFT, CTA_PLATFORM)
        rest = [{**c, "vo": [v for v in c["vo"] if not v.get("cta_added")],
                 "on_screen_text": [t for t in c["on_screen_text"] if t["text"].strip() not in approved]} for c in sp["scenes"]]
        if "sherpa" in json.dumps(rest).lower() and not any(kinds.get(x) == "cta" for x in b.get("action_sources", []))                 and not any("sherpa" in s["text"].lower() for s in art["sentences"]):
            rep.err("script mentions Sherpa but the article never does - an invented call to action")
        if sp["scenes"][-1]["purpose"] != "cta":
            rep.warn("last scene is not the call to action")
    if RULES == "post-submission":  # P2, P3, P7, P8 apply only to scripts written after the 3 Dec submission (P9)
        check_opening(rep, art, sp)
        check_cta(sp, art, rep)
        check_clarity(sp, art, rep)
        check_images(rep, d, art, sp)
    if plan:
        check_coverage(rep, sp, tm, plan)
    else:
        rep.warn("no length_plan.json: run scripts/stage1/plan_length.py (coverage not checked)")
    bridges = sum(1 for sc in sp["scenes"] for v in sc["vo"] if v.get("bridge"))
    print(f"   info   {tm['total_words']} words, {tm['total_s']} s, {len(sp['scenes'])} scenes, {bridges} bridge lines")
    return rep


def expected_refs(d, target):
    if target == "screenplay":
        sp = load(d, "screenplay.json")
        refs = {}
        for sc in sp["scenes"]:
            for j, v in enumerate(sc["vo"], 1):
                refs[f"s{sc['scene']}.vo{j}"] = v["line"]
            for j, t in enumerate(sc["on_screen_text"], 1):
                refs[f"s{sc['scene']}.txt{j}"] = t["text"]
        return refs
    sb = load(d, "storyboard.json")
    refs = {}
    for sc in sb["scenes"]:
        k = 0
        for sh in sc["shots"]:
            for t in sh["on_screen_text"]:
                k += 1
                refs[f"s{sc['scene']}.txt{k}"] = t["text"]
    return refs


def check_factcheck(d, target="screenplay"):
    """Every VO line and on-screen text has exactly one verdict; evidence ids are real; text matches."""
    fname = "factcheck.json" if target == "screenplay" else "factcheck_storyboard.json"
    rep = Report(f"factcheck ({target})")
    fc, art = load(d, fname), load(d, "article.json")
    if fc is None:
        rep.err(f"{fname} missing")
        return rep
    schema_check(rep, fc, "factcheck.schema.json")
    if rep.errors:
        return rep
    ids = {s["id"] for s in art["sentences"]}
    want = expected_refs(d, target)
    got = {}
    for it in fc["items"]:
        if it["ref"] in got:
            rep.err(f"duplicate verdict for {it['ref']}")
        got[it["ref"]] = it
        bad = [x for x in it["evidence"] if x not in ids]
        if bad:
            rep.err(f"{it['ref']}: unknown evidence ids {bad}")
        if it["verdict"] in ("SUPPORTED", "FAITHFUL_PARAPHRASE") and not it["evidence"]:
            rep.err(f"{it['ref']}: {it['verdict']} without evidence ids")
    for r in want:
        if r not in got:
            rep.err(f"no verdict for {r}: {want[r][:60]!r}")
        elif norm(got[r]["text"]) != norm(want[r]):
            rep.err(f"{r}: checked text differs from the {target} text")
    for r in got:
        if r not in want:
            rep.err(f"verdict for nonexistent line {r}")
    counts = {}
    for it in fc["items"]:
        counts[it["verdict"]] = counts.get(it["verdict"], 0) + 1
    # storyboard on-screen text has no writer citations, so cited_ids_ok only counts in screenplay mode (D29)
    flagged = [it for it in fc["items"] if it["verdict"] in ("UNSUPPORTED", "UNSURE")
               or (target == "screenplay" and not it["cited_ids_ok"])]
    print(f"   info   verdicts {counts}; {len(flagged)} flagged for human review")
    return rep


def check_storyboard(d):
    """Timeline joins up, totals in range, shots cover each scene, VO is the screenplay's VO unchanged,
    every cue sits inside its scene. 'Someone should be able to make the video without guessing.'"""
    rep = Report("storyboard")
    sb, sp = load(d, "storyboard.json"), load(d, "screenplay.json")
    if sb is None:
        rep.err("storyboard.json missing")
        return rep
    schema_check(rep, sb, "storyboard.schema.json")
    if rep.errors:
        return rep
    p = load_params()
    tol = 0.05
    if len(sb["scenes"]) != len(sp["scenes"]):
        rep.err(f"{len(sb['scenes'])} storyboard scenes vs {len(sp['scenes'])} screenplay scenes")
    prev_end = 0.0
    for sc in sb["scenes"]:
        n = sc["scene"]
        if abs(sc["start_s"] - prev_end) > tol:
            rep.err(f"scene {n} starts at {sc['start_s']} but previous ended at {prev_end}")
        if sc["end_s"] <= sc["start_s"]:
            rep.err(f"scene {n} has non-positive length")
        prev_end = sc["end_s"]
        t = sc["start_s"]
        for k, sh in enumerate(sc["shots"], 1):
            if abs(sh["start_s"] - t) > tol:
                rep.err(f"scene {n} shot {k} starts {sh['start_s']}, expected {round(t, 2)} (gap/overlap)")
            t = sh["end_s"]
            for ot in sh["on_screen_text"]:
                if ot["in_s"] < sh["start_s"] - tol or ot["out_s"] > sh["end_s"] + tol or ot["out_s"] <= ot["in_s"]:
                    rep.err(f"scene {n} shot {k}: on-screen text timing outside shot: {ot['text'][:40]!r}")
            for fld in ("visual", "layout", "motion"):
                if len(sh[fld].strip()) < 8:
                    rep.err(f"scene {n} shot {k}: '{fld}' too thin to build from")
        if abs(t - sc["end_s"]) > tol:
            rep.err(f"scene {n}: shots end at {round(t, 2)} but scene ends at {sc['end_s']}")
        for v in sc["vo"]:
            if v["start_s"] < sc["start_s"] - tol or v["end_s"] > sc["end_s"] + tol:
                rep.err(f"scene {n}: VO outside scene: {v['line'][:40]!r}")
        for cue in sc["bgm"] + sc["sfx"]:
            if not sc["start_s"] - tol <= cue["at_s"] <= sc["end_s"] + tol:
                rep.err(f"scene {n}: cue at {cue['at_s']} outside scene")
        if not sc["bgm"]:
            rep.err(f"scene {n}: no BGM cue (use 'continue' if unchanged)")
    if abs(prev_end - sb["total_s"]) > tol:
        rep.err(f"total_s {sb['total_s']} != last scene end {prev_end}")
    _, (slo, shi), _ = length_targets(d, p)
    shi += p.get("end_hold_s", 0)  # the end-card hold (D47) sits after the last line
    if not slo <= sb["total_s"] <= shi:
        rep.err(f"total {sb['total_s']} s outside {slo}-{shi} s")
    sp_lines = [norm(v["line"]) for sc in sp["scenes"] for v in sc["vo"]]
    sb_lines = [norm(v["line"]) for sc in sb["scenes"] for v in sc["vo"]]
    if sp_lines != sb_lines:
        for i, (a, b) in enumerate(zip(sp_lines, sb_lines)):
            if a != b:
                rep.err(f"VO line {i + 1} differs from screenplay: {b[:50]!r} vs {a[:50]!r}")
                break
        if len(sp_lines) != len(sb_lines):
            rep.err(f"storyboard has {len(sb_lines)} VO lines, screenplay has {len(sp_lines)}")
    return rep


RULES = "post-submission"


def main():
    global RULES
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", choices=["submission", "post-submission"], default="post-submission",
                    help="submission: the rules the 3 Dec samples were written for (P9)")
    ap.add_argument("what", choices=["extraction", "screenplay", "factcheck", "storyboard", "all"])
    ap.add_argument("run_dir")
    ap.add_argument("--target", default="screenplay", choices=["screenplay", "storyboard"])
    a = ap.parse_args()
    RULES = a.rules
    d = Path(a.run_dir)
    reps = []
    if a.what in ("extraction", "all") and (d / "extraction.json").exists():
        reps.append(check_extraction(d))
    if a.what in ("screenplay", "all") and (d / "screenplay.json").exists():
        reps.append(check_screenplay(d))
    if a.what == "factcheck":
        reps.append(check_factcheck(d, a.target))
    if a.what == "all":
        if (d / "factcheck.json").exists():
            reps.append(check_factcheck(d, "screenplay"))
        if (d / "factcheck_storyboard.json").exists():
            reps.append(check_factcheck(d, "storyboard"))
    if a.what in ("storyboard", "all") and (d / "storyboard.json").exists():
        reps.append(check_storyboard(d))
    if not reps:
        sys.exit("nothing to validate")
    ok = all([r.show() for r in reps])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
