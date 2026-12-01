"""Stage 1: render the JSON outputs into readable Markdown.

Usage:  python scripts/stage1/render.py runs/<slug>
Writes whichever apply: screenplay.md, factcheck.md, storyboard.md
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import compute  # noqa: E402


def load(d, n):
    p = d / n
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else None


def tc(s):
    m, sec = divmod(float(s), 60)
    return f"{int(m)}:{sec:04.1f}"


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", "<br>")


def flags(fc):
    # Storyboard on-screen text carries no writer citations, so cited_ids_ok is not applicable there (D29).
    cite_check = fc.get("target", "screenplay") == "screenplay"
    return [it for it in fc["items"]
            if it["verdict"] in ("UNSUPPORTED", "UNSURE") or (cite_check and not it["cited_ids_ok"])]


def render_screenplay(d, art, sp, fc):
    tm = compute(sp)
    verdict = {it["ref"]: it["verdict"] for it in (fc or {}).get("items", [])}
    out = [f"# Screenplay: {sp['title']}", "",
           f"**Source article:** [{art['title']}]({art['url']})  ",
           f"**Module:** {art['module']} · **Article type:** {sp['article_type']}  ",
           f"**Spoken words:** {tm['total_words']} · **Estimated runtime:** {tc(tm['total_s'])} at {tm['wpm']} wpm · "
           f"**Scenes:** {len(sp['scenes'])}", ""]
    if fc:
        fl = flags(fc)
        out += [f"**Fact-check:** {len(fc['items'])} lines checked, {len(fl)} flagged for human review "
                f"(see [factcheck.md](factcheck.md)).", ""]
    if tm.get("provisional_params"):
        out += ["> ⚠ Timing uses provisional style parameters.", ""]
    for sc, t in zip(sp["scenes"], tm["scenes"]):
        out += [f"## Scene {sc['scene']} · {sc['name']}  `{tc(t['start_s'])}–{tc(t['end_s'])}`", "",
                f"*Purpose:* {sc['purpose']}", "", "**VO**", ""]
        for j, v in enumerate(sc["vo"], 1):
            ref = f"s{sc['scene']}.vo{j}"
            src = ", ".join(v["sources"]) if v["sources"] else "bridge"
            mark = f" · ✔ {verdict[ref]}" if ref in verdict and verdict[ref] in ("SUPPORTED", "FAITHFUL_PARAPHRASE", "NO_CLAIM") \
                else (f" · ⚠ **{verdict[ref]}**" if ref in verdict else "")
            out.append(f"> {v['line']}  \n> <sub>[{src}]{mark}</sub>")
            out.append("")
        if sc["on_screen_text"]:
            out += ["**On-screen text:** " + " · ".join(f"“{esc(t['text'])}”" for t in sc["on_screen_text"]), ""]
        out += [f"**Visual notes:** {sc['visual_notes']}", "",
                f"**BGM:** {sc['bgm']}", "",
                f"**SFX:** {'; '.join(sc['sfx']) if sc['sfx'] else '—'}", "", "---", ""]
    (d / "screenplay.md").write_text("\n".join(out), encoding="utf-8")


def render_factcheck(d, art, fc, title):
    sents = {s["id"]: s["text"] for s in art["sentences"]}
    fl = flags(fc)
    counts = {}
    for it in fc["items"]:
        counts[it["verdict"]] = counts.get(it["verdict"], 0) + 1
    out = [f"# {title}", "", f"Article: [{art['title']}]({art['url']})", "",
           "Checked by the `fact-checker` subagent, which sees only the article and the script. "
           "It never sees the writer's notes or the extraction.", "",
           "**Verdicts:** " + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
           "## Flags for human review", ""]
    if not fl:
        out += ["None. Every line is supported by the article or carries no factual claim.", ""]
    for it in fl:
        bad_cite = fc.get("target", "screenplay") == "screenplay" and not it["cited_ids_ok"]
        out += [f"- **{it['ref']}** · {it['verdict']}{' · writer cited wrong ids' if bad_cite else ''}  ",
                f"  “{esc(it['text'])}”  ", f"  {esc(it['note'])}", ""]
    out += ["## All lines", "", "| Ref | Line | Verdict | Evidence | Note |", "|---|---|---|---|---|"]
    for it in fc["items"]:
        ev = "<br>".join(f"{i}: {esc(sents.get(i, '?')[:110])}" for i in it["evidence"]) or "—"
        out.append(f"| {it['ref']} | {esc(it['text'])} | {it['verdict']} | {ev} | {esc(it['note'])} |")
    return "\n".join(out) + "\n"


def render_storyboard(d, art, sb):
    g = sb["global"]
    out = [f"# Storyboard: {sb['title']}", "",
           f"**Source article:** [{art['title']}]({art['url']})  ",
           f"**Format:** {sb['format']['aspect']}, {sb['format']['resolution']}, {sb['format']['fps']} fps · "
           f"**Runtime:** {tc(sb['total_s'])} · **Scenes:** {len(sb['scenes'])}", "",
           "## Global", "",
           f"- **Palette:** {', '.join(g['palette'])}",
           f"- **Fonts:** {g['fonts']}",
           f"- **Voice:** {g['voice']}",
           f"- **BGM track:** {g['bgm_track']}", ""]
    for sc in sb["scenes"]:
        tr = sc["transition_in"]
        out += [f"## Scene {sc['scene']} · {sc['name']}  `{tc(sc['start_s'])}–{tc(sc['end_s'])}` "
                f"({sc['end_s'] - sc['start_s']:.1f} s)", "",
                f"**Transition in:** {tr['type']} ({tr['duration_s']} s){' · ' + tr['note'] if tr.get('note') else ''}", "",
                "| Time | Visual | Layout | Motion | On-screen text |", "|---|---|---|---|---|"]
        for sh in sc["shots"]:
            ost = "<br>".join(f"“{esc(t['text'])}” <sub>{tc(t['in_s'])}–{tc(t['out_s'])} · {esc(t['style'])}</sub>"
                              for t in sh["on_screen_text"]) or "—"
            out.append(f"| {tc(sh['start_s'])}–{tc(sh['end_s'])} | {esc(sh['visual'])} | {esc(sh['layout'])} | "
                       f"{esc(sh['motion'])} | {ost} |")
        out += ["", "**VO**", ""]
        out += [f"- `{tc(v['start_s'])}` {v['line']}" for v in sc["vo"]]
        out += ["", "**Music & sound**", ""]
        cues = [("BGM", c["at_s"], f"{c['action']} · {c['level_db']} dB · {c['note']}") for c in sc["bgm"]] + \
               [("SFX", c["at_s"], f"{c['sound']} · {c['level_db']} dB" + (f" · {c['note']}" if c.get("note") else ""))
                for c in sc["sfx"]]
        out += [f"- `{tc(t)}` **{k}** {txt}" for k, t, txt in sorted(cues, key=lambda x: x[1])]
        out += ["", "---", ""]
    (d / "storyboard.md").write_text("\n".join(out), encoding="utf-8")


def main():
    d = Path(sys.argv[1])
    art = load(d, "article.json")
    sp, fc, sb, fcs = (load(d, n) for n in ("screenplay.json", "factcheck.json", "storyboard.json",
                                            "factcheck_storyboard.json"))
    done = []
    if sp:
        render_screenplay(d, art, sp, fc)
        done.append("screenplay.md")
    if fc:
        md = render_factcheck(d, art, fc, "Fact-check: screenplay")
        if fcs:
            md += "\n\n" + render_factcheck(d, art, fcs, "Fact-check: storyboard on-screen text").replace("# Fact", "# Fact", 1)
        (d / "factcheck.md").write_text(md, encoding="utf-8")
        done.append("factcheck.md")
    if sb:
        render_storyboard(d, art, sb)
        done.append("storyboard.md")
    print("rendered: " + ", ".join(done))


if __name__ == "__main__":
    main()
