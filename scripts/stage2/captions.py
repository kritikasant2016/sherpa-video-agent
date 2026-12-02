"""Stage 2, step 7: timed captions from the final voiceover (decision D40: Whisper for timing, the script for words).

Whisper (word timestamps) runs on the exact VO track. Its words are aligned to the known script words with
difflib, so show names and spellings always come from the script, and timing comes from the audio. Script words
Whisper missed get times interpolated within their line (line spans are known from timing_actual.json).
Captions: one line each, at most 42 characters, broken at sentence/clause punctuation or a pause; each stays up
at least 0.8 s and never overlaps the next.

Usage:  python scripts/stage2/captions.py <run_dir> [--model small]
Output: <run_dir>/video/captions/captions.srt, captions.ass, words.json
"""
import argparse
import difflib
import json
import re
from pathlib import Path

MAXC, MIN_DUR, GAP_BREAK = 42, 0.8, 0.35


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def snap_to_speech(words, silences, key_s="s", key_e="e"):
    """Move a word's start to the end of a pause it overlaps: the start falls inside the pause, or a pause of
    0.15 s or more sits inside the word's listed span (Whisper stretched the word back over the silence)."""
    n = 0
    for w in words:
        for s0, s1 in silences:
            inside = s0 - 0.02 <= w[key_s] < s1 - 0.03
            swallowed = w[key_s] < s0 and s1 < w[key_e] and (s1 - s0) >= 0.15
            if inside or swallowed:
                w[key_s] = s1; w[key_e] = max(w[key_e], s1 + 0.05); n += 1
                break
    return n


def tc_srt(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def tc_ass(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--model", default="small")
    a = ap.parse_args()
    vd = Path(a.run_dir) / "video"
    cd = vd / "captions"
    cd.mkdir(parents=True, exist_ok=True)
    tm = json.loads((vd / "timing_actual.json").read_text(encoding="utf-8-sig"))

    import whisper
    model = whisper.load_model(a.model)
    res = model.transcribe(str(vd / "vo" / "voiceover.wav"), word_timestamps=True, language="en", fp16=False)
    heard = [(w["word"].strip(), w["start"], w["end"]) for seg in res["segments"] for w in seg.get("words", [])]

    # script words with their line span
    script = []
    for sc in tm["scenes"]:
        for li, v in enumerate(sc["vo"]):
            for tok in v["line"].split():
                script.append({"text": tok, "line": (sc["scene"], li), "ls": v["start_s"], "le": v["end_s"]})
    sm = difflib.SequenceMatcher(a=[norm(w["text"]) for w in script], b=[norm(h[0]) for h in heard], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w, h = script[blk.a + k], heard[blk.b + k]
            w["s"], w["e"] = h[1], h[2]
    matched = sum(1 for w in script if "s" in w)
    # interpolate unmatched words inside their line
    by_line = {}
    for i, w in enumerate(script):
        by_line.setdefault(w["line"], []).append(i)
    for idxs in by_line.values():
        ls, le = script[idxs[0]]["ls"], script[idxs[0]]["le"]
        known = [(j, script[j]["s"], script[j]["e"]) for j in idxs if "s" in script[j]]
        for pos, j in enumerate(idxs):
            if "s" in script[j]:
                continue
            prev = max((k for k in known if k[0] < j), default=None, key=lambda k: k[0])
            nxt = min((k for k in known if k[0] > j), default=None, key=lambda k: k[0])
            t0 = prev[2] if prev else ls
            t1 = nxt[1] if nxt else le
            gap_words = [x for x in idxs if (prev is None or x > prev[0]) and (nxt is None or x < nxt[0])]
            step = (t1 - t0) / max(1, len(gap_words))
            r = gap_words.index(j)
            script[j]["s"], script[j]["e"] = t0 + r * step, t0 + (r + 1) * step
    # Whisper often stretches the first word after a pause back over the silence ("The" listed from the end of
    # the previous sentence). Snap any word that starts inside a measured silence to that silence's end.
    import subprocess
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(vd / "vo" / "voiceover.wav"), "-af",
                        "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    silences = list(zip(starts, ends))
    snapped = snap_to_speech(script, silences)
    # keep times inside their line span and monotonic
    last = 0.0
    for w in script:
        w["s"] = max(w["s"], w["ls"] - 0.05, last); w["e"] = max(w["e"], w["s"] + 0.05); last = w["s"]

    # group into caption lines: per VO line, split at sentence ends (and long-clause commas or pauses),
    # then wrap each phrase into balanced chunks of <= MAXC characters, so no orphan word sits alone
    def chunks(ws):
        """Fewest chunks of <= MAXC chars, then the most even split (minimise the longest chunk)."""
        L = [len(x["text"]) for x in ws]
        span = lambda i, j: sum(L[i:j]) + (j - i - 1)
        n = len(ws)
        for k in range(1, n + 1):
            best = {(0, 0): (0, [])}  # (words used, chunks used) -> (max len, cut points)
            for c in range(k):
                for (i, cc), (mx, cuts) in list(best.items()):
                    if cc != c:
                        continue
                    for j in range(i + 1, n + 1):
                        s = span(i, j)
                        if s > MAXC:
                            break
                        key = (j, c + 1)
                        cand = (max(mx, s), cuts + [j])
                        if key not in best or cand[0] < best[key][0]:
                            best[key] = cand
            if (n, k) in best:
                cuts = [0] + best[(n, k)][1]
                return [ws[a:b] for a, b in zip(cuts, cuts[1:])]
        return [ws]

    caps = []
    for idxs in by_line.values():
        ws = [script[j] for j in idxs]
        phrases, cur = [], []
        for i, w in enumerate(ws):
            cur.append(w)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            text = " ".join(x["text"] for x in cur)
            rest = " ".join(x["text"] for x in ws[i + 1:])
            sentence = re.search(r"[.!?…:;]\W*$", w["text"])
            clause = re.search(r",\W*$", w["text"]) and len(text) >= 18 and len(rest) >= 12
            pause = nxt is not None and nxt["s"] - w["e"] > GAP_BREAK and len(text) >= 12 and len(rest) >= 12
            short = len(text) < 8 and nxt is not None  # "One." stays with the phrase that follows it
            if nxt is None or ((sentence or clause or pause) and not short):
                phrases.append(cur); cur = []
        for ph in phrases:
            for ch in chunks(ph):
                caps.append({"start": ch[0]["s"], "end": ch[-1]["e"], "text": " ".join(x["text"] for x in ch)})
    for k, c in enumerate(caps):
        nxt_start = caps[k + 1]["start"] if k + 1 < len(caps) else c["end"] + 1
        c["end"] = min(max(c["end"] + 0.15, c["start"] + MIN_DUR), nxt_start - 0.04)

    (cd / "words.json").write_text(json.dumps({"model": a.model, "script_words": len(script), "matched": matched,
        "words": [{k: w[k] for k in ("text", "s", "e")} for w in script]}, indent=1, ensure_ascii=False), encoding="utf-8")
    srt = "\n".join(f"{k}\n{tc_srt(c['start'])} --> {tc_srt(c['end'])}\n{c['text']}\n" for k, c in enumerate(caps, 1))
    (cd / "captions.srt").write_text(srt, encoding="utf-8")
    esc = lambda s: s.replace("{", "(").replace("}", ")")
    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
        "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        # paper text (#F2EBDD -> &H00DDEBF2) on a 60% charcoal box (#1E1B1A, alpha 0x66 -> &H661A1B1E); bottom-centre in the safe band
        "Style: Sherpa,Inter SemiBold,46,&H00DDEBF2,&H00DDEBF2,&H661A1B1E,&H661A1B1E,0,0,0,0,100,100,0,0,3,14,0,2,200,200,52,1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ] + [f"Dialogue: 0,{tc_ass(c['start'])},{tc_ass(c['end'])},Sherpa,,0,0,0,,{esc(c['text'])}" for c in caps]
    (cd / "captions.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")
    print(f"{len(caps)} captions; Whisper matched {matched}/{len(script)} script words; "
          f"{snapped} word starts snapped out of silences")


if __name__ == "__main__":
    main()
