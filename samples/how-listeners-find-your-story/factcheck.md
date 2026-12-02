# Fact-check: screenplay

Article: [How does Pocket FM decide who hears my story?](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story)

Checked by the `fact-checker` subagent, which sees only the article and the script. It never sees the writer's notes or the extraction.

**Verdicts:** FAITHFUL_PARAPHRASE 46 · SUPPORTED 36 · UNSURE 1

## Flags for human review

- **s7.txt2** · UNSURE  
  “About 45 to 80 of every 100 press play on Episode 2”  
  Figure exact, but the card drops 'among shows earning over $1M' and 'Episode 1 listeners'; on its own it reads as a general rate.

## All lines

| Ref | Line | Verdict | Evidence | Note |
|---|---|---|---|---|
| s1.vo1 | Say you publish Episode 1 tonight. | SUPPORTED | S011: Say you publish Episode 1 tonight. | Verbatim S011. |
| s1.vo2 | By tomorrow, a few dozen people have pressed play. | SUPPORTED | S012: By tomorrow, a few dozen people have pressed play on it. | S012 minus 'on it'. |
| s1.vo3 | Between them, they'll decide whether anyone else gets to hear it. | FAITHFUL_PARAPHRASE | S013: You'll never meet them, but between them they're about to make the most important decision your series will fa | Compresses S013; drops 'most important decision this month' framing without changing meaning. |
| s1.txt1 | Episode 1: published tonight | FAITHFUL_PARAPHRASE | S011: Say you publish Episode 1 tonight. | Card form of the hypothetical in S011. |
| s1.txt2 | Does anyone else get to hear it? | FAITHFUL_PARAPHRASE | S013: You'll never meet them, but between them they're about to make the most important decision your series will fa | Question form of the decision in S013. |
| s2.vo1 | Here's how Pocket FM decides who hears your series, and what you can do about it. | FAITHFUL_PARAPHRASE | S001: How Pocket FM decides who hears your series, and what you can do about it | Near-verbatim subtitle S001. |
| s2.txt1 | Who hears your series, and why | FAITHFUL_PARAPHRASE | S001: How Pocket FM decides who hears your series, and what you can do about it | Topic card; 'and why' is a framing gloss, the article explains the reasons throughout. |
| s3.vo1 | On Pocket FM, your series doesn't go out to everyone at once. | SUPPORTED | S014: That's how discovery works on Pocket FM.<br>S015: Your series doesn't go out to everyone at once. | S015 with S014's Pocket FM context. |
| s3.vo2 | It goes to a small group first, and their listening decides who hears it next. | SUPPORTED | S016: It goes to a small group, and that group's listening decides who hears it next.<br>S003: When you publish, our system works out what your series is, picks the listeners most likely to enjoy it, and s | Matches S016; 'first' also in S003. |
| s3.txt1 | Not everyone at once | SUPPORTED | S015: Your series doesn't go out to everyone at once. | S015. |
| s3.txt2 | A small group first | SUPPORTED | S016: It goes to a small group, and that group's listening decides who hears it next.<br>S025: A small group first. | S025 'A small group first'. |
| s4.vo1 | The system reads your title, description, genre and story, to work out what your series is. | FAITHFUL_PARAPHRASE | S020: It works out what your series is.<br>S021: It reads what you've given it: your title, description, genre, and the story itself. | Merges S020 and S021; S019 cited as context. |
| s4.vo2 | It shows it to a small group most likely to enjoy it. | FAITHFUL_PARAPHRASE | S023: It picks the kind of listener most likely to enjoy your story.<br>S024: It recommends your series to some of those listeners.<br>S025: A small group first.<br>S003: When you publish, our system works out what your series is, picks the listeners most likely to enjoy it, and s | Compresses S023-S025; S003 says the same. |
| s4.vo3 | Once at least 30 to 40 have started listening, it watches who presses play on the next episode. | FAITHFUL_PARAPHRASE | S026: It waits for at least 30 to 40 people to start listening.<br>S028: It watches what they do.<br>S029: Who presses play on the next episode, and who stops. | Threshold kept exactly; drops 'and who stops' without changing meaning. |
| s4.vo4 | If they keep going, it shows your series to more people like them. | SUPPORTED | S030: If they keep going, it widens the circle.<br>S031: It shows your series to more people like them. | S030 + S031. |
| s4.vo5 | 30 to 40 becomes 100, then 300, then 1,000, and so on. | SUPPORTED | S032: 30 to 40 becomes 100, then 300, then 1,000, and so on. | Verbatim S032. |
| s4.vo6 | Each circle of listeners earns you the next one. | SUPPORTED | S034: Each circle of listeners earns you the next one. | Verbatim S034; S033 context. |
| s4.vo7 | It never asks how long you've been writing. | FAITHFUL_PARAPHRASE | S035: Nothing in that loop asks how long you've been writing, or how many followers you have elsewhere. | 'Nothing in that loop asks' = 'never asks'; drops followers clause. |
| s4.vo8 | Only whether the people who heard it wanted more. | FAITHFUL_PARAPHRASE | S036: It asks one thing at each step: did the people who heard it want more? | 'Only' matches 'asks one thing at each step'. |
| s4.txt1 | Reads what you gave it | FAITHFUL_PARAPHRASE | S021: It reads what you've given it: your title, description, genre, and the story itself. | S021 compressed. |
| s4.txt2 | At least 30 to 40 listeners | FAITHFUL_PARAPHRASE | S026: It waits for at least 30 to 40 people to start listening. | Threshold matches S026. |
| s4.txt3 | 30 to 40 → 100 → 300 → 1,000… | SUPPORTED | S032: 30 to 40 becomes 100, then 300, then 1,000, and so on. | Numbers match S032. |
| s4.txt4 | Did they want more? | FAITHFUL_PARAPHRASE | S036: It asks one thing at each step: did the people who heard it want more? | S036 question compressed. |
| s5.vo1 | Four things you write before anyone listens tell the system what your series is. | FAITHFUL_PARAPHRASE | S038: The system can only show your series to the right people if you tell it, clearly, what your series is.<br>S039: That's the job of four things you write before anyone listens. | Combines S038 and S039. |
| s5.vo2 | Your genre is the shelf your series sits on. Pick the one your first episodes deliver. | FAITHFUL_PARAPHRASE | S041: It's the shelf your series sits on, and one of the clearest hints the system gets about who to show it to.<br>S042: Choose the genre your first episodes deliver. | S041 + S042. |
| s5.vo3 | Your title can signal it, the way System, Alpha or Billionaire does. | FAITHFUL_PARAPHRASE | S045: A title that signals its genre, the way "System", "Alpha", or "Billionaire" does, helps both the system and th | Same examples as S045; hedge 'can' appropriate. |
| s5.vo4 | Your description says who it's about, what they want, and what stands in the way. | FAITHFUL_PARAPHRASE | S048: Say who it's about, what they want, and what stands in the way. | S048 is an instruction ('Say...'); VO states it descriptively. Meaning intact, slight mood shift. |
| s5.vo5 | And your cover has to tell listeners the genre at a glance. | SUPPORTED | S049: Your cover.<br>S051: It has to tell them the genre at a glance. | S051. |
| s5.txt1 | Who your first 30 to 40 are | SUPPORTED | S037: Who your first 30 to 40 are | Section heading S037. |
| s5.txt2 | Genre: what your first episodes deliver | FAITHFUL_PARAPHRASE | S042: Choose the genre your first episodes deliver. | S042 compressed. |
| s5.txt3 | System · Alpha · Billionaire | SUPPORTED | S045: A title that signals its genre, the way "System", "Alpha", or "Billionaire" does, helps both the system and th | Exact examples from S045. |
| s5.txt4 | Who · Wants what · What's in the way | FAITHFUL_PARAPHRASE | S048: Say who it's about, what they want, and what stands in the way. | S048 compressed. |
| s5.txt5 | Genre at a glance | SUPPORTED | S051: It has to tell them the genre at a glance. | S051. |
| s6.vo1 | A bigger genre reaches more people, but the wrong people. | FAITHFUL_PARAPHRASE | S053: Picking a bigger genre to reach more people does reach more people, but they're the wrong people. | S053 compressed; S052 is a rhetorical lead-in. |
| s6.vo2 | A fantasy fan who presses play on a contract-marriage romance stops after one episode. | SUPPORTED | S054: A fantasy fan who presses play on a contract-marriage romance stops after one episode. | Verbatim S054. |
| s6.vo3 | To the system, that looks like your story didn't hold listeners. | SUPPORTED | S055: To the system, that looks like your story didn't hold listeners, when really it reached people who were never  | First clause of S055. |
| s6.txt1 | Bigger genre, wrong people | FAITHFUL_PARAPHRASE | S053: Picking a bigger genre to reach more people does reach more people, but they're the wrong people. | S053 compressed. |
| s6.txt2 | The wrong first group can stop a good series | FAITHFUL_PARAPHRASE | S056: The wrong first group can stop a good series before the right listeners ever see it. | S056 truncated; 'can' hedge kept. |
| s7.vo1 | In every one of Pocket FM's biggest shows, the biggest drop is from Episode 1 to Episode 2. | SUPPORTED | S059: The first place they can stop is between Episode 1 and Episode 2, and in every one of our biggest shows, that' | S059 ('our biggest shows'); S058 context. |
| s7.vo2 | Look at shows that have earned more than a million dollars. | FAITHFUL_PARAPHRASE | S060: Even among our shows that have earned more than a million dollars, somewhere between about 45 and 80 of every  | Sets up S060's population; figure kept exact. |
| s7.vo3 | Somewhere between about 45 and 80 of every 100 Episode 1 listeners press play on Episode 2. | SUPPORTED | S060: Even among our shows that have earned more than a million dollars, somewhere between about 45 and 80 of every  | Exact S060 range and hedge 'about'; population set by previous VO line. |
| s7.vo4 | That gap decides how fast your circle widens. | FAITHFUL_PARAPHRASE | S061: That gap, from 45 to 80, is the difference between a circle that widens fast and one that widens slowly.<br>S067: The next circle depends on how many people press play on Episode 2. | S061 'is the difference between' fast and slow widening; S067 supports the causal reading. |
| s7.vo5 | So end Episode 1 on something a listener has to resolve. A question, a threat, a choice, a reveal. | SUPPORTED | S065: End Episode 1 on something a listener has to resolve.<br>S066: A question, a threat, a choice, a reveal. | Verbatim S065-S066. |
| s7.vo6 | Get to your story's promise fast. | SUPPORTED | S068: Get to your story's promise fast. | Verbatim S068. |
| s7.vo7 | And keep the first ten episodes tight. That's when the system decides how far to widen the circle. | SUPPORTED | S070: Keep the first ten episodes tight.<br>S071: That's when the system is deciding how far to widen the circle. | S070-S071, 'is deciding' to 'decides'. |
| s7.txt1 | Biggest drop: Episode 1 → Episode 2 | SUPPORTED | S059: The first place they can stop is between Episode 1 and Episode 2, and in every one of our biggest shows, that' | S059. |
| s7.txt2 | About 45 to 80 of every 100 press play on Episode 2 | UNSURE | S060: Even among our shows that have earned more than a million dollars, somewhere between about 45 and 80 of every  | Figure exact, but the card drops 'among shows earning over $1M' and 'Episode 1 listeners'; on its own it reads as a general rate. |
| s7.txt3 | End Episode 1 unresolved | FAITHFUL_PARAPHRASE | S065: End Episode 1 on something a listener has to resolve. | S065 compressed. |
| s7.txt4 | Promise fast | FAITHFUL_PARAPHRASE | S068: Get to your story's promise fast. | S068 compressed. |
| s7.txt5 | First ten episodes: tight | FAITHFUL_PARAPHRASE | S070: Keep the first ten episodes tight. | S070. |
| s8.vo1 | Once it's live, two things keep it in front of listeners. | FAITHFUL_PARAPHRASE | S073: Your series goes live as soon as you publish the first chapter.<br>S074: After that, two things keep it in front of listeners: | S073-S074 compressed. |
| s8.vo2 | How it performs, and new episodes arriving. | SUPPORTED | S075: How it performs.<br>S077: New episodes arriving. | S075 and S077. |
| s8.vo3 | Publishing steadily improves your chances of being discovered, though nothing guarantees a feature. | FAITHFUL_PARAPHRASE | S080: Publishing steadily, in a long-form story that keeps people listening, improves your chances of being discover<br>S081: Nothing guarantees that a series is featured, and a feature isn't something you can request.<br>S078: Visibility depends on you continuing to publish. | Drops S080's 'in a long-form story that keeps people listening' qualifier; S078 supports the core. 'Nothing guarantees' kept. |
| s8.vo4 | At 25,000 words, your series is reviewed against the content guidelines. It stays visible only if it passes. | SUPPORTED | S084: 25,000 words: we review the series against our content guidelines.<br>S085: It stays visible only if it passes. | S084-S085, number exact; S083 cited as context only. |
| s8.vo5 | At 50,000 words, the system has seen enough to start finding your audience properly. | FAITHFUL_PARAPHRASE | S086: 50,000 words: by now, the system has seen enough of your story, and enough early listeners, to start finding y | S086, number exact; compresses 'story and early listeners' to 'enough'. |
| s8.vo6 | It's also when you can apply for a Gold contract. | SUPPORTED | S087: It's also when you can apply for a Gold contract. | Verbatim S087. |
| s8.vo7 | Don't judge your numbers before then. | FAITHFUL_PARAPHRASE | S088: Don't judge your series by its numbers before this point. | S088. |
| s8.txt1 | Performance + new episodes | FAITHFUL_PARAPHRASE | S075: How it performs.<br>S077: New episodes arriving. | S075 + S077. |
| s8.txt2 | No guaranteed feature | FAITHFUL_PARAPHRASE | S081: Nothing guarantees that a series is featured, and a feature isn't something you can request. | S081. |
| s8.txt3 | 25,000 words: content review | FAITHFUL_PARAPHRASE | S084: 25,000 words: we review the series against our content guidelines. | S084, number exact. |
| s8.txt4 | 50,000 words: finding your audience | FAITHFUL_PARAPHRASE | S086: 50,000 words: by now, the system has seen enough of your story, and enough early listeners, to start finding y | S086, number exact; 'start' implied by timeline. |
| s8.txt5 | Don't judge the numbers before this | FAITHFUL_PARAPHRASE | S088: Don't judge your series by its numbers before this point. | S088. |
| s9.vo1 | Changing your title again and again. Each change can make your series harder to find. | SUPPORTED | S090: Changing your title again and again.<br>S091: Each change can make your series harder to find. | Verbatim S090-S091, 'can' kept. |
| s9.vo2 | Picking the biggest genre instead of the right one, slow openings, and long gaps between episodes. | SUPPORTED | S093: Picking the genre with the biggest audience instead of the right one.<br>S095: Slow openings.<br>S097: Long gaps between episodes. | S093 ('genre with the biggest audience'), S095, S097. |
| s9.vo3 | And asking for a feature. Discovery is driven by how listeners behave. | SUPPORTED | S099: Asking for a feature.<br>S100: Discovery is driven by how listeners behave. | Verbatim S099-S100. |
| s9.vo4 | So give the people who've found you a reason to keep going. | FAITHFUL_PARAPHRASE | S101: The best way to be shown to more people is to give the people who've found you a reason to keep going. | S101 as imperative. |
| s9.txt1 | Things that work against you | SUPPORTED | S089: Things that work against you | Heading S089. |
| s9.txt2 | Title changes | FAITHFUL_PARAPHRASE | S090: Changing your title again and again. | S090 compressed. |
| s9.txt3 | Biggest genre, not right genre | FAITHFUL_PARAPHRASE | S093: Picking the genre with the biggest audience instead of the right one. | S093 compressed. |
| s9.txt4 | Slow openings | SUPPORTED | S095: Slow openings. | S095. |
| s9.txt5 | Long gaps | FAITHFUL_PARAPHRASE | S097: Long gaps between episodes. | S097 compressed. |
| s9.txt6 | Asking for a feature | SUPPORTED | S099: Asking for a feature. | S099. |
| s9.txt7 | Give them a reason to keep going | FAITHFUL_PARAPHRASE | S101: The best way to be shown to more people is to give the people who've found you a reason to keep going. | S101 compressed. |
| s10.vo1 | A small group hears your series first. | FAITHFUL_PARAPHRASE | S016: It goes to a small group, and that group's listening decides who hears it next.<br>S003: When you publish, our system works out what your series is, picks the listeners most likely to enjoy it, and s | S016/S003. |
| s10.vo2 | Your title, cover, description and genre decide who's in it. | SUPPORTED | S006: Your title, cover, description, and genre decide who is in that first small group. | S006. |
| s10.vo3 | Your first episodes decide whether there's a second group. | SUPPORTED | S007: Your first episodes decide whether there's a second group. | Verbatim S007. |
| s10.txt1 | Small group first | SUPPORTED | S025: A small group first. | S025; S016 cited also supports. |
| s10.txt2 | Your packaging picks the group | FAITHFUL_PARAPHRASE | S006: Your title, cover, description, and genre decide who is in that first small group. | 'Packaging' glosses title, cover, description, genre from S006; paired with VO. |
| s10.txt3 | First episodes earn the next circle | FAITHFUL_PARAPHRASE | S007: Your first episodes decide whether there's a second group.<br>S034: Each circle of listeners earns you the next one. | S007 with S034's 'earns' wording. |
| s11.vo1 | Before you publish your next series, read your title, cover and description as a stranger would. | SUPPORTED | S102: Before you publish your next series, read your title, cover, and description as a stranger would, and ask whet | Verbatim S102 first half. |
| s11.vo2 | Do they promise the same story your first episode delivers? | SUPPORTED | S102: Before you publish your next series, read your title, cover, and description as a stranger would, and ask whet | S102 second half as question. |
| s11.txt1 | Read it as a stranger would | FAITHFUL_PARAPHRASE | S102: Before you publish your next series, read your title, cover, and description as a stranger would, and ask whet | S102 compressed. |
| s11.txt2 | Same promise as Episode 1? | FAITHFUL_PARAPHRASE | S102: Before you publish your next series, read your title, cover, and description as a stranger would, and ask whet | S102 compressed. |
