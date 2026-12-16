"""P6 evaluation: labels export, the four gates, and the calculated metrics the judge is given.

Usage:
  python scripts/eval/evaluate.py labels <labels.xlsx> <out_dir>      writes out_dir/labels.json and labels.md
  python scripts/eval/evaluate.py gates  <run_dir> [--screenplay F]   needs article.json, labels.json, length_plan.json,
                                                                      factcheck.json (for the accuracy gate)
  python scripts/eval/evaluate.py metrics <run_dir> [--screenplay F]  the "copied word for word" share, as JSON

Gates (pass/fail; a script that fails any gate is rejected and not scored):
  1 Accuracy  zero UNSUPPORTED (or cited_ids_ok false) in factcheck.json, and no unknown source ids
  2 Coverage  every Information and Preview sentence is cited; no Page leftover is spoken (cited in VO);
              plus the validator's coverage errors (D50)
  3 Order     scene purposes run Hook -> Preview -> Body -> Recap -> Call to action; plus the validator's P2 opening
              and article-order errors
  4 Length    the validator's length errors, and no list item under its minimum VO time

"Copied word for word": a non-excerpt VO line counts as copied when at least 80% of its words, and at least 4 words,
form one unbroken run of words from a single article sentence. Excerpt lines (meant to be word for word) and lines
citing only excerpts are excluded. The judge gets the percentage; its score bands are in script-judge.md.
"""
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RANK = {"hook": 1, "preview": 2, "promise": 3, "context": 3, "point": 3, "example": 3, "bridge": 3, "recap": 4, "cta": 5}
NAMES = {1: "Hook", 2: "Preview", 3: "Body", 4: "Recap", 5: "Call to action"}


def read_xlsx(path):
    z = zipfile.ZipFile(io.BytesIO(Path(path).read_bytes()))
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        ss = ["".join(t.text or "" for t in si.iter(M + "t"))
              for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(M + "si")]
    wb = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rid = re.search(r'<sheet [^>]*name="Sentences"[^>]*r:id="([^"]+)"', wb).group(1)
    target = re.search(r'<Relationship [^>]*Id="%s"[^>]*Target="([^"]+)"' % rid, rels) or \
        re.search(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="%s"' % rid, rels)
    t = target.group(1).lstrip("/")
    t = t if t.startswith("xl/") else "xl/" + t
    out = {}
    for r in ET.fromstring(z.read(t)).iter(M + "row"):
        vals = {}
        for c in r.findall(M + "c"):
            col = re.match(r"[A-Z]+", c.get("r")).group()
            if c.get("t") == "inlineStr":
                v = "".join(x.text or "" for x in c.iter(M + "t"))
            else:
                ve = c.find(M + "v")
                v = "" if ve is None else (ss[int(ve.text)] if c.get("t") == "s" else ve.text)
            vals[col] = (v or "").strip()
        if re.match(r"S\d{3}$", vals.get("A", "")):
            why = vals.get("E", "")
            m = re.match(r"Excerpt, (narration|dialogue|inner thought|system message)", why)
            out[vals["A"]] = {"text": vals.get("C", ""), "label": vals.get("D", ""), "why": why,
                              "section": vals.get("F", ""), "excerpt_kind": m.group(1) if m else None}
    return out


def export_labels(xlsx, out_dir):
    lab = read_xlsx(xlsx)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "labels.json").write_text(json.dumps(lab, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# Sentence labels (from %s)" % Path(xlsx).name, "", "ID · label · video section · why · text", ""]
    lines += [f"{k} · {v['label']} · {v['section']} · {v['why']} · {v['text']}" for k, v in lab.items()]
    (out_dir / "labels.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lab)} labels -> {out_dir}")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def norm_words(t):
    return re.findall(r"[a-z0-9]+", t.lower().replace("’", "'").replace("'", ""))


def longest_run(a, b):
    best, prev = 0, [0] * (len(b) + 1)
    for x in a:
        cur = [0] * (len(b) + 1)
        for j, y in enumerate(b, 1):
            if x == y:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    return best


def metrics(d, sp_file):
    art, sp, lab = load(d / "article.json"), load(sp_file), load(d / "labels.json")
    excerpt = {s["id"] for s in art["sentences"] if s["kind"] == "excerpt"} | \
              {k for k, v in lab.items() if v["excerpt_kind"]}
    sents = [norm_words(s["text"]) for s in art["sentences"] if s["id"] not in excerpt]
    total, copied, examples = 0, 0, []
    for sc in sp["scenes"]:
        for v in sc["vo"]:
            if v["sources"] and set(v["sources"]) <= excerpt:
                continue
            if v.get("cta_added"):
                continue
            w = norm_words(v["line"])
            if not w:
                continue
            total += 1
            run = max((longest_run(w, s) for s in sents), default=0)
            if run >= 4 and run >= 0.8 * len(w):
                copied += 1
                if len(examples) < 8:
                    examples.append(v["line"])
    pct = round(100 * copied / total, 1) if total else 0.0
    return {"non_excerpt_vo_lines": total, "copied_word_for_word": copied, "copied_pct": pct, "examples": examples}


def validator_errors(d, sp_file):
    """Run validate.py screenplay on d (with sp_file as screenplay.json) and return its ERROR lines."""
    tmp = None
    if Path(sp_file).resolve() != (d / "screenplay.json").resolve():
        import shutil
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        for f in d.iterdir():
            if f.is_file():
                shutil.copy(f, tmp / f.name)
        shutil.copy(sp_file, tmp / "screenplay.json")
        run_dir = tmp
    else:
        run_dir = d
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/stage1/validate.py"), "screenplay", str(run_dir)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    errs = [l.strip()[len("ERROR"):].strip() for l in r.stdout.splitlines() if l.strip().startswith("ERROR")]
    if tmp:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    return errs


def gates(d, sp_file, fc_file):
    art, sp, lab = load(d / "article.json"), load(sp_file), load(d / "labels.json")
    ids = {s["id"] for s in art["sentences"]}
    vo_ids = {x for sc in sp["scenes"] for v in sc["vo"] for x in v["sources"]}
    all_ids = vo_ids | {x for sc in sp["scenes"] for t in sc["on_screen_text"] for x in t["sources"]}
    verr = validator_errors(d, sp_file)
    g = {}
    # 1 Accuracy
    acc = []
    if fc_file and Path(fc_file).exists():
        fc = load(fc_file)
        added = {f"s{sc['scene']}.vo{j}": v["line"].strip() for sc in sp["scenes"]
                 for j, v in enumerate(sc["vo"], 1) if v.get("cta_added")}
        last = sp["scenes"][-1]  # P7: the end-card copy of the same line is covered too
        added.update({f"s{last['scene']}.txt{j}": t["text"].strip() for j, t in enumerate(last["on_screen_text"], 1)})
        sys.path.insert(0, str(ROOT / "scripts/stage1"))
        from validate import CTA_CRAFT, CTA_PLATFORM
        for it in fc["items"]:
            # P7: the generic Sherpa CTA has no article source; accepted only if it matches an approved text exactly
            if it["ref"] in added and added[it["ref"]] in (CTA_CRAFT, CTA_PLATFORM):
                continue
            if it["verdict"] == "UNSUPPORTED" or it.get("cited_ids_ok") is False:
                acc.append(f"{it['ref']}: {it['verdict']}, cited_ids_ok={it.get('cited_ids_ok')}: {it.get('note', '')[:90]}")
    else:
        acc.append("no factcheck.json: accuracy not checked")
    acc += [f"unknown source id {x}" for x in sorted(all_ids - ids)]
    acc += [e for e in verr if "unknown source ids" in e]
    g["1 Accuracy"] = acc
    # 2 Coverage
    cov = [f"{k} ({v['label']}) never appears: {v['text'][:60]!r}" for k, v in lab.items()
           if v["label"] in ("Information", "Preview") and k not in all_ids]
    cov += [f"{k} is a Page leftover but is spoken: {lab[k]['text'][:60]!r}" for k in sorted(vo_ids)
            if lab.get(k, {}).get("label") == "Page leftover"]
    cov += [e for e in verr if e.startswith("coverage:")]
    g["2 Coverage"] = cov
    # 3 Order
    order = []
    seq = [(sc["scene"], sc["purpose"], RANK.get(sc["purpose"], 3)) for sc in sp["scenes"]]
    for (n1, p1, r1), (n2, p2, r2) in zip(seq, seq[1:]):
        if r2 < r1:
            order.append(f"scene {n2} ({p2}, {NAMES[r2]}) comes after scene {n1} ({p1}, {NAMES[r1]})")
    present = {r for _, _, r in seq}
    for r, name in NAMES.items():
        if r == 2 and not any(v["label"] == "Preview" for v in lab.values()):
            continue
        if r == 5 and not any(v["section"] == "Call to action" for v in lab.values()):
            continue  # the user's rule: a call to action only where the article has a closing box
        if r not in present:
            order.append(f"no {name} scene")
    order += [e for e in verr if e.startswith("P2:") or e.startswith("order:")]
    g["3 Order"] = order
    # 4 Length
    g["4 Length"] = [e for e in verr if "spoken words" in e or "outside" in e or "of VO; minimum" in e
                     or re.search(r"\b\d+(\.\d+)? s\b.*outside", e)]
    other = [e for e in verr if not any(e in v for v in g.values())]
    return g, other


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "labels":
        export_labels(a[1], a[2])
        return
    if len(a) >= 2 and a[0] in ("gates", "metrics"):
        d = Path(a[1])
        sp = Path(a[a.index("--screenplay") + 1]) if "--screenplay" in a else d / "screenplay.json"
        fc = Path(a[a.index("--factcheck") + 1]) if "--factcheck" in a else d / "factcheck.json"
        if a[0] == "metrics":
            print(json.dumps(metrics(d, sp), indent=1, ensure_ascii=False))
            return
        g, other = gates(d, sp, fc)
        ok = all(not v for v in g.values())
        for k, v in g.items():
            print(f"{'PASS' if not v else 'FAIL'}  {k}" + "".join(f"\n      - {x}" for x in v[:12])
                  + (f"\n      … {len(v) - 12} more" if len(v) > 12 else ""))
        if other:
            print("note  other validator errors (not a gate):" + "".join(f"\n      - {x}" for x in other))
        print("GATES PASSED" if ok else "GATES FAILED: rejected, not scored")
        sys.exit(0 if ok else 1)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
