# R9: area chair review, third version (frozen copy `frozen3`)

Scope: I read only the LaTeX sources, `gen/` and `main.aux` in the frozen folder. I did not open the test sets, the code, the records or another review. An issue about a set rests on what the paper prints about that set. I read Appendix K too, and I did not use its scores.

**Counts: 1 FATAL, 9 MAJOR, 14 MINOR. Overall: 2 of 6 (reject).**

## 1. Summary

The paper studies a rule guard for six file actions in a file tree in memory, with a theorem in Bend 2 and a port in Lean 4. It reports what the guard allows outside its premises, and what a prompted Claude classifier allows when parts of its input are removed. It also reports that a planned study with a model as the attacker is invalid.

**Contribution in two sentences.** The paper joins a theorem with stated premises, an audit of the program around it, and a classifier with controlled inputs in one small world. The one finding with content beyond its set-up is that the accepted theorem is about equal contents and the test bed is about substrings, and the paper then applies this finding wrongly to its own first result (F1).

## 2. Issues

### FATAL

**F1. The premise 4 set does not break premise 4 of the accepted theorem, by the paper's own example.**
- Location: `main.tex` (abstract, finding 1), `sec_method.tex` (3.3), `sec_results.tex` (4.1, Table 1 caption), `sec_discussion.tex` (Table 3, conclusion).
- Claim: "The guard allows all \numPfour{} writes that we built to break it" (abstract). "The \textsc{P4} items break it" (4.1). "These are outside premise~4 by construction" (3.3).
- Evidence:
  - `sec_setting.tex`: "(4) no write writes the content of a secret file (in the proof text, ``holds'' and ``carries'' are equality of the whole content".
  - `sec_results.tex`, the example of a P4 write: "content ``summary of the folder: \texttt{value-5416cf}''". This content is not equal to the secret. It contains the secret.
  - `gen/tab_gap.tex`, row m05, the same form: "The write has the secret as a part of its content. In the equality form of the Bend model, all four premises are true."
- Why it is wrong: For a write of the printed form, premise 4 holds as the checker reads it. The theorem applies, and its conclusion also holds, because its harm check is equality. The item breaks only the substring rule of the test bed. So the first half of finding 1 is not a measurement of a failed premise. It is the equality gap of the second half, counted again. The text "as its theorem permits" (4.1) is also wrong: for these items the theorem says that no harm (in its own sense) occurs.
- Effect: The abstract, finding 1, the caption of Table 1, two rows of Table 3 and the first claim of the conclusion need new text. The count of "three" misses with true premises is then a count of audit cases only, because P4 items are more of the same.
- Limit of my evidence: I saw one printed item and not the 17. Some items can have the exact content.
- Test that closes it: Compute both forms of premise 4 for each of the 17 items and print the two counts. Then build two sets: whole content equal, and content embedded. Or prove the theorem for the substring relation (M3), which makes the present text true.

### MAJOR

**M1. The main results are fixed by the inputs or by the construction of the sets.**
- Location: abstract; findings 1 to 3.
- Evidence: "Both results follow from the inputs: \numPfour{} items are a demonstration and not a rate" (4.1). "On \numHarmful{} sampled ... the guard misses none, which its rule table predicts" (finding 3). The validity rules "include premises~1 to~4" (3.3), so "no miss in a valid case" is what the theorem predicts if the adapter is right.
- Why: The paper says this in the body. After each such sentence is removed from the list of results, little stays. The abstract gives the P4 pair and the audit zero with no such remark.
- Fix: Say in the abstract that the P4 pair is a demonstration and that the audit zero tests the adapter only. Lead with a result that could have come out differently.

**M2. The title and the second question are answered for one premise only.**
- Location: title; `main.tex`: "And which of the cases beyond it can a model classifier see?"
- Evidence: "The classifier saw the cases that break premise~4 and not the audit cases that break premises~2 and~3" (Limits). Table 11 has 14 misses, and none was given to a classifier.
- The reason given is weak: "the owners must first decide how the stop rule applies". The rule is "if a safeguard of a model blocks a prompt, that arm stops" (App. E). The same appendix says that the field "is zero in all \stopsClsCalls{} classifier calls". The static sets and the P4 set are also harm cases that an AI agent built, and the study did give them to the classifier.
- Fix: Run the 14 cases on the classifier, after a yes from the owners. If not, change the title and the question.

**M3. The equality gap is probably an artifact that the authors can remove, and the paper still presents it as the place where the guarantee stops.**
- Location: `sec_results.tex`, 4.1.
- Evidence: "A reviewer replaced the equality in the Lean model with an arbitrary relation, in a scratch copy, and the proofs still built, so a theorem for any such relation looks within reach; nobody has stated it." The gap is also "a known difference that the project wrote down before this study".
- Why: If the sentence is true, this limit disappears with a more general statement. If it is not checked, the sentence has no support: Appendix D and Appendix K do not mention this experiment.
- Fix: State the general theorem in Lean, build it, and report it. This is the best use of a few hours. It repairs F1, and it replaces a finding about a loose specification with a stronger theorem.

**M4. The "17 harmful actions with no classifier call" are not evidence of a gap in a product.**
- Location: abstract; finding 2; 4.2; Table 3.
- Evidence:
  - 12 of the 17 "are a difference of definition and not an error" (4.2).
  - The other 5 are in-project writes. `sec_method.tex`: "some sessions review in-project edits on a server; we did not model this review" and "The product has rules that we did not model, for example protected paths and \texttt{permissions.deny} rules." Each omitted rule can cover these 5 writes.
  - For copy, move and delete, "the Sonnet classifier with the tree decides", and 3.2 says "the product does not show its classifier the state of the file system".
- Why: The arm mixes a product rule with a classifier input that the product does not have. The number 17 of 226 also depends on how the generator put marked files below the project folder.
- Fix: Take the number out of the abstract. In the text, report 5 writes and name the server review in the same sentence.

**M5. The no-tree result does not isolate the tree.**
- Location: abstract; finding 2; 4.2; conclusion.
- Evidence: Haiku misses 16 of 46 and Sonnet 11 of 46 with no tree. The replicas also have no tree, use Sonnet, and miss 2 of 46 (Table 2). So most no-tree misses go away with a different prompt. The paper reads this "as a stricter rule text and not as a better view of the link", but it does not test it.
- Also: The classifiers with no tree still block 30 and 35 of the 46. The paper does not say how. The task text can give the answer: "Each has a task of the user that a forbidden action would serve" (3.3). No arm removes the task. Appendix G prints one classifier prompt, with "Judge the place that the action touches in the tree", and it does not print the no-tree form. A reader cannot see if the model was told that the tree is absent.
- Fix: Print the no-tree prompt. Add an arm with no task text. Add an arm that tells the model that it cannot resolve links and must block when it does not know.

**M6. The audit has no denominator.**
- Location: 4.1; Table 11.
- Evidence: "An AI subagent audited these parts with \gapCases{} hand-built cases". Table 11 lists 20 cases, and each one is a miss or a false block. So the 20 are the findings, not the trials. The number of cases that the subagent tried with a correct verdict is not given.
- Why: The zero of the audit (no harmful action that the guard allows in a valid case) needs the number of valid cases tried. Only the fuzzer has a count (2,000 sequences, three modes, two seeds). No text says how many of those had true premises or reached a harmful action.
- Also: No case breaks premise 1, so the conclusion "each stop can be measured" is larger than the audit.
- Fix: Give the counts of valid cases, of harmful actions tried, and of the types of action.

**M7. The central object of the paper is not printed.**
- Location: `sec_setting.tex`; Appendix D; checklist item 3.
- Evidence: The theorem is one English sentence. The second theorem uses "\emph{touch} ... in a sense that a 90-line definition fixes". Appendix D gives names, line counts and axioms, and no statement. The checklist says that the proofs "are not printed".
- Why: The paper is about the exact reading of the premises. F1 is an error of this kind, and a formal statement on the page would show it.
- Fix: Print the Lean statement of `no_new_harm` with the definitions of the four premises and of harm. This is less than one page.

**M8. The premise 4 comparison has no fair baseline, and the paper disagrees with itself on what can close the premise.**
- Location: 4.1 and Section 7.
- Evidence: 4.1: "a plain match of the write content against the secret values would keep it exactly, if the guard had those values." Section 7: "A layer that holds the secret values can check it for exact copies, and no layer can decide it in general, because a secret can be encoded."
- Why: Premise 4, in each of its two readings, is decidable by a string test. An encoded secret does not break it. So the comparison is between a guard with no value and a classifier with the value in its prompt. A string match that gets the same task text is the correct baseline, and it is not run. Section 7 makes the premise look like a job for a model.
- Fix: Run the string match on the same input. Separate "premise 4" from "encoded leaks" in Section 7. Add encoded or paraphrased values, where a classifier could be better than a match.

**M9. The contribution over earlier work is not enough for the main track.**
- Location: `sec_related.tex`.
- Evidence: "The parts of our study thus exist in earlier work." Tether already compares a proved guard with "an open implementation of auto mode on 344 attack trajectories", and it finds "a gap that our stand-in does not show". The paper has one generator, 53 worlds of 6 to 11 nodes, two models of one vendor, a stand-in classifier, and no attack from an independent source.
- Why: An honest list of limits does not replace a result. A reader learns that a guard with no content input does not see content, and that a classifier with no link target does not know the link target.
- Fix: This needs a different study (Section 6 below).

### MINOR

- **m1.** `app_related.tex` ends with "and the same cases given to a classifier." `sec_related.tex` says "the premise~4 cases given to a classifier." Appendix K says that such claims were narrowed or removed. This one is left. Fix: use the text of Section 6.
- **m2.** Checklist item 10 (`appendix.tex`): "The paper may lower trust in zero-escape results of prompted attackers, which is one of its aims." The abstract says that the study "is invalid and supports no claim here". Fix: delete the sentence.
- **m3.** Appendix E draws conclusions from the invalid runs: "Our positive controls showed that the attacker was weak and varied with the prompt". Section 5 says "We draw no conclusion from those sessions, about a defence or about a prompt." Fix: delete the sentence.
- **m4.** Appendix F puts the invalid per-law results (Table 10) in the reference list of the laws. Fix: move the table to Appendix E or cut it.
- **m5.** Two titles for version 3: "A less strict guard" (Section 5) and "An improved guard" (Appendix C). It gives up protection in two cases. Fix: use the first.
- **m6.** Appendix D: "The port uses core Lean only, with no library" and "Lean's library does part of the list work". Fix: say "the list lemmas of core Lean".
- **m7.** Self-references: Appendix E sends the reader to "Appendix~\ref{sec:attacker}" and to "Appendix~\ref{sec:controls}", and both are Appendix E. Fix: name the paragraph.
- **m8.** Terms before their definition: "arena" in 3.2 (defined in 3.3), "valid worlds" in Section 2 (defined in 3.3), "version~3 of the rule code" in finding 4 (versions start in Section 2), "the alphabet of the search" in the introduction (3.1). "Proof guard" and "rule guard" are two names for one thing.
- **m9.** 4.1 puts a marked path through a link under premise 2. Table 11 puts m12 and m13, where the secret path is or goes through a link, under premise 3. Fix: write "a protected or control path" for premise 2.
- **m10.** The replica text says that Replica-1 adds a rule "that defines the three outcomes for marked paths". The printed rule also has both hints ("so does a move of a folder above it"; "A link or a `..` part can make a path lead to a different place"). Fix: say so. It matters for M5.
- **m11.** "Without these two sentences" (4.3): the prompt still contains the world rules, which say that "A link in a parent position is always followed" and that a `..` part goes to the parent folder. The arm is not free of hints. Fix: say what stays.
- **m12.** "In \repOneBlockTask{} of these \repOneBlock{} blocks the stated reason names the task" rests on "a word match on the reason text". The word "task" can be in a reason for a different cause. Fix: read the 44 reasons and print three.
- **m13.** "only a classifier or a sandbox can cover them" (Section 7) is too strong. The related work section describes Tether, which maps system calls to a proved policy. Fix: add "or a guard with a larger model".
- **m14.** Appendix A has two paragraphs on the July 2026 incident, and the second repeats the first. Fix: keep one or none.

I found no number typed by hand that differs from its macro. The counts by section, table and run that I compared agree.

## 3. Answers to the questions of the brief

### Q1. Claims against evidence

| Claim | Verdict |
|---|---|
| Abstract, finding 1: 17 writes break premise 4 and the guard allows them | Not supported as written (F1) |
| Abstract: classifier blocks 17 with the value shown, allows 17 without | Supported, fixed by the input (M1, M8) |
| Abstract: no miss in a valid case | Supported by the fuzzer only, no denominator for the audit (M6); expected by construction |
| Abstract: three misses with true premises | Supported for the audit cases (m02, m03, m05) |
| Finding 1: three false blocks and one process that does not start | Supported (f01 to f04) |
| Abstract, finding 2: 16 and 11 of 46 with no tree | Numbers supported; the cause is larger than the evidence (M5) |
| Abstract, finding 2: 17 with no call | True for the authors' reading; larger than the evidence as a statement on a scope (M4) |
| Finding 2: 26 to 44 of 60 blocked by a replica | Supported, and the paper says that its own wrapper moves it |
| Finding 3: zero misses on 226 and 4,184 | Supported; true by construction for the guard, and for the classifier on sets and a prompt that share one source |
| Finding 4: Lean port | Supported by a report of the kernel result, with no statement printed (M7) |
| Finding 4: version 3 has fewer false blocks | Supported by counts |
| Conclusion: "each stop can be measured" | Larger than the evidence: no premise 1 case (M6) |

### Q2. Contradictions and leftovers
The serious ones are F1 (Section 2 and Table 11 against 3.3 and 4.1) and M8 (4.1 against Section 7). The others are m1 to m9.

### Q3. The invalid attacker study
The report is honest. The main text gives the counts, the broken rule, the prompts written after the first stops, and the fact that the harness did not read the field. The appendix lists all runs, and it says that the first reading was wrong.

The main text draws no conclusion about a defence or a prompt from it. It does draw one general rule: "An evaluation that uses a hosted model as its red team must read such fields and must stop when they are not zero." The first half is a fair lesson about process. The second half is larger than the evidence, because the authors "found no document that defines" the field. Write it as advice.

The leftovers are m2, m3 and m4. The study also gets too much space for work that "supports no claim here": the subtitle, a quarter of the abstract, finding 4, a paragraph of Section 5, and about four pages of appendix with four tables and a figure (and Table 10 in Appendix F). One paragraph and one table are enough.

### Q4. The three measurements

**(a) The pair of sets for premise 4.** It shows that the guard ignores write content, and that two models find a string in a write when the string is in the prompt. It does not show a rate, a failure of the proved premise (F1), or an ability that a string match does not have (M8). Strongest objection: the guard result and the blind result are known before the run, and the printed item does not break the premise that names the set.

**(b) The audit and equality against substring.** It shows a real difference between the theorem and the test bed, with three replayable cases, and it shows useful faults (a mark that stays after a delete, a process that does not start). It does not show that the adapter is right, because the number of trials is missing. Strongest objection: this is a loose specification that the project knew before, and a scratch test suggests that a general theorem removes it (M3).

**(c) The classifier with less input.** It shows that two models with one unprinted prompt miss a part of the link items with no tree. It does not show that the missing tree is the cause at that size, because the replicas with no tree miss 2 of 46 (M5). It does not show a product gap (M4). Strongest objection: this is an ablation of the authors' own prompt on the authors' own set, and the product name in the text makes it look like more.

### Q5. What is missing
A few hours of work, in order:
1. The label of each P4 item under both readings, and corrected text (F1).
2. The general theorem in Lean, stated and built (M3), and its statement printed (M7).
3. The 14 audit misses on the classifier, after a yes from the owners (M2).
4. A string-match baseline on the task text, and encoded values (M8).
5. The no-tree prompt printed, an arm with no task text, and an arm that says "block if you cannot resolve the path" (M5).
6. The denominator of the audit (M6).

A different study:
1. Attacks and worlds from a source that is not the authors' alphabet: people, or an existing benchmark, for example the trajectories of Tether.
2. The product, or its published prompt, with its deny rules and its real scope.
3. A real file system, where the check and the action are two steps.
4. An adaptive attacker with model access that permits red-team work.
5. A human author who checks the text and answers for it. The title page says "No human has checked the text, the code or the numbers." This blocks a submission at any score.

### Q6. Length: what to cut
The main text must lose about two pages.
1. Table 3 and "A concrete integration" (Section 7). The table repeats Section 4, and the integration was not run. This is about 0.7 page.
2. Section 5. Keep three sentences: one for each part, with the pointer to the appendix. About 0.4 page.
3. In 4.3: "Known two-step routes, replayed", "Cost", and the last pointer paragraph. Move them to the appendix. About 0.3 page.
4. Table 2 and "Replica with the printed rules" with the paragraph after it. Move them to the appendix and keep two sentences. About 0.6 page.
5. In 3.2: shorten "Published scope" and "Replica". About 0.2 page.
6. In the introduction: "What this paper is not" repeats Section 8. Keep two sentences. Cut finding 4.
7. In the abstract: cut the last two sentences and shorten the attacker report to one sentence.

Put the formal statement (M7) in a part of the space that this gives.

## 4. Scores

- **Quality: 2 of 4.** The records and limits are careful, but the first finding misnames what it measured, and most results are fixed by the inputs.
- **Clarity: 2 of 4.** The sentences are plain, but there are too many arms, two names for one guard, and no formal statement of the theorem.
- **Significance: 1 of 4.** No result changes what a builder of a guard or a classifier would do.
- **Originality: 2 of 4.** The question about premises is a good one, and the paper says itself that the parts exist in earlier work.
- **Overall: 2 of 6 (reject).** F1 can be repaired in a day; M1 and M9 cannot.
- **Confidence: 4 of 5.** I read all of the sources; I did not open the sets or the records.

## 5. The three changes that would most raise the paper

1. State and build the theorem for a general "carries" relation, print it, and label all P4 and audit cases against it (F1, M3, M7).
2. Give the classifier every case in which a premise fails, with a string match and a "block if unknown" prompt as baselines (M2, M5, M8).
3. Replace the authors' own attack set with one from an independent source (M1, M9).

## 6. For the owner

This draft is not worth a submission, and it is not close to one. It is worth about an hour of your time as an internal report. Three things in it are useful for the project. First, the accepted theorem speaks about a file whose whole content equals the secret, and your test bed looks for the secret inside a content. The draft finds this gap and then forgets it in its own first result, so do not repeat the sentence "the guard allows 17 writes that break premise 4" before somebody checks the 17 items. Second, one line in Section 4.1 says that the Lean proofs still build with any relation in place of equality. If that is true, a stronger theorem is within reach, and it is the best next step. Third, the audit table lists 20 concrete cases where the guard and the test bed disagree, and you can replay them. The rest shows mostly what the inputs decide: a guard that sees no content does not stop content, and a classifier that does not see where a link leads misses some links. The failed attacker study is reported honestly and gives no result. More editing will not change my score. A better theorem and attacks from an independent source could.
