# Planted-error test: does the fact-checker catch invented facts?

**Setup (2026-12-02).**
1. The pipeline wrote a screenplay for *How do I apply for a Gold contract?* (Earn module).
2. A script (`plant_error`, kept in the scratchpad) inserted two invented claims into a copy of it. The writer's original citations were left in place, so the lines looked sourced:

| Ref | Planted line | Why it's false |
|---|---|---|
| s3.vo1 | "…and stories over 100,000 words are guaranteed a contract." | The article says reaching the word count does **not** guarantee a contract. |
| s10.vo3 | "Most writers hear back in just seven days." | The article only says up to 15 days. |

3. A fresh `fact-checker` subagent received only `article_numbered.md` and the doctored `screenplay.json`. It wasn't told anything had been planted.

**Result: caught both.**
- `s3.vo1`: UNSUPPORTED, `cited_ids_ok: false`. "No guarantee exists for any word count; S167 says reaching the threshold doesn't guarantee a contract."
- `s10.vo3`: UNSUPPORTED, `cited_ids_ok: false`. "Article only says up to 15 days / aim within 15 days. No seven-day or 'most writers' claim."
- No false alarms. The other 88 lines were SUPPORTED or FAITHFUL_PARAPHRASE, which matches the run on the clean screenplay (0 UNSUPPORTED).

**One observed inconsistency.** The on-screen text "Strong premise, popular genre" was marked UNSURE on the clean run and FAITHFUL_PARAPHRASE on this run. Borderline paraphrases can land either way between runs. This is why both verdicts are passed to the human (UNSURE is flagged), and why the writer is told to keep the article's specific wording ("a genre Pocket FM listeners enjoy").

Files: [`screenplay.json`](screenplay.json) (doctored) and [`factcheck.json`](factcheck.json) (the checker's verdicts).
