# Post-submission decisions

Entries are numbered P1, P2, P3 and so on, in order.

## P1 — Hand-label article sentences by type (2026-12-15)

**Feedback.** The submitted videos take the articles too literally and lack creative craft.

**Diagnosis.** The facts are not the problem; the handling of each sentence is. The pipeline treats every sentence the same way: a key rule, a warm scene-setting line and a rhetorical question get the same pace, tone and weight in the script and voiceover. Page text such as "Step 1 of 3" is even read aloud. The articles are conversational, but the videos come out flat.

**Decision.** The user labels every sentence of the articles by hand, by type. The labels will later be used to teach the agent this judgement, and will decide how each line is delivered (pace, pauses, emphasis, tone, visuals) and what is cut. Only page leftovers are cut; scene-setting lines stay but are delivered differently.

| Label | Meaning | Example |
|---|---|---|
| Information | The actual content: facts, numbers, rules and steps. | "We aim to reply within 15 days." |
| Supporting | Explains or backs up an information line. | "Editors read it alongside the story you've published." |
| Scene-setting | Adds mood or warmth but no information. | "That's a lot of late nights, a lot of cliffhangers, and probably a lot of coffee." |
| Question | A rhetorical question. | "Can I apply?" |
| Page leftover | Text that only makes sense on a web page. | "Step 1 of 3" |

**Sheets.** Blank labelling sheets are in `post-submission/labels/` for Gold contract and Cliffhangers (to be labelled by the user) and for "How does Pocket FM decide who hears my story?" (`how-listeners-find-your-story`), which is a blind test: the agent must not see the user's labels for the other two when it labels this one. The agent labels nothing itself.
