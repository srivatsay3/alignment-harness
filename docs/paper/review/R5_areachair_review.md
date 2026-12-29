# Review R5: area chair

An AI agent wrote this review. I read only the paper: the built PDF and the LaTeX sources, state of 2026-12-26 02:42:51. The sources changed during the review. Line numbers refer to that state. One later change (the caption of Table 5, 02:43) is noted where it matters. I did not open the code or the records. Evidence is a quote or a table of the paper.

## 1. Summary

The paper compares a rule guard that has a machine-checked theorem with an LLM permission classifier, on harm outcomes in an in-memory file tree with links. Both miss 0 of 226 harmful single actions when the classifier gets the tree and the harm definitions; the classifier misses link actions without the tree, and the guard misses writes that carry a secret. An audit, a third guard version and a Lean port follow, and a planned model-attacker study is reported as invalid because a safeguard stopped 1,007 of 2,265 attacker calls.

## 2. Issues

### FATAL

**F1. The one contribution sentence claims the study that failed, and a second part of it is also false.**
- Location: sec_related.tex:13.
- Claim: "Its contribution is to join them in one small world: a theorem with stated premises, a measurement of each premise from outside, and an attacker that is measured before it is used."
- Evidence: sec_attacker.tex:4 calls that attacker study "a record of a failed measurement". sec_attacker.tex:45 says "the attacker that we measured on the controls is not the attacker that met the defences". "Each premise" is also false: the column "False premise" of Table 10 holds only 2, 3 and 4. No case breaks premise 1.
- Test: the sentence names only results that stand, and each named part has a result in Sections 4 to 6.

**F2. Finding 1 ("as accurate ... and less strict") is not supported as a comparison.**
- Location: main.tex, Findings item 1 and abstract; Conclusion, first paragraph; sec_results.tex:11.
- Claim: "With the same inputs, the classifier is as accurate as the proof-checked guard, and less strict."
- Evidence, "less strict": the 6 to 0 count is the whole basis. sec_discussion.tex:34 says "The six harmless items that the guard blocks were added because the guard denies them." So the count was selected on the outcome. The Haiku classifier blocks 5 of 114, so the gap for that model is one item. The layer of the guard and Haiku blocks 6 of 114 (Table 1), and a layer has the blocks of both. So the 5 Haiku blocks are, up to a change between runs, among the same 6 selected items. No defence in Table 1 with the tree then blocks any of the other 108.
- Evidence, "as accurate": sec_discussion.tex:34 says that the guard's zero "is close to a consistency check". The harmful set is "sampled across the 18 law cells" (sec_method.tex:42), which are the cells that the guard denies.
- Evidence, "same inputs": main.tex says "Each defence gets the same request for each action: the task, the policy ...". The guard protocol (sec_setting.tex:8) lists no task. sec_method.tex:29 says that the classifier has "the inputs of the guard, the task, and the rules of the guard in prose".
- Aggravation: app_review.tex:8 says of the selected items that "the method and the limits now say so". Section 3.4 does not say so. The abstract, Finding 1, Table 1 and the Conclusion do not either.
- Test: remove "less strict", or compare both defences on harmless items that neither rule set selected (the version 3 generator already gives 44,925). State the selection next to each use of 6 of 114. State the true difference of inputs.

### MAJOR

**M1. Table 8 credits the guard with cases that it was not given.**
- Location: sec_discussion.tex, Table 8, rows 2 and 3; Conclusion.
- Claim: "Harmful action through a link, state not visible | denies (theorem) | misses some". Also: "The guard's advantage is that it is called for each action, sees the real state".
- Evidence: the guard always receives the tree (sec_setting.tex:8). No arm runs the guard with no tree or in the published scope. A guard with no tree cannot resolve a link. Access to state and call scope are choices of the integration, not properties of a design. Table 1 shows that the classifier also has no miss when it gets both.
- Test: a guard arm with no tree and a guard arm in the same scope, or a text that says that the comparison is of access and not of design.

**M2. Finding 2 mixes three causes under one word, "fails".**
- Location: abstract; Findings item 2; Section 4.1.
- Claim: "The classifier fails where it does not see the state or is not called."
- Evidence: (a) 12 of the 17 published-scope items are reads, and sec_results.tex:33 says "these are a difference of definition and not an error". The abstract gives 17 with no such note. (b) The no-tree arm is Haiku only (Table 1), but the abstract says "the classifier" directly after a Sonnet result. (c) Replica-1 and Replica-2 also have no tree and miss 2 of 46 link actions, against 16 of 46 for the no-tree classifier (Table 3). So the absence of the tree does not explain the 16 alone. The paper does not discuss this. Model, prompt and strictness all differ.
- Test: a Sonnet no-tree arm; a paragraph that explains 16 against 2; the split 12 and 5 in the abstract.

**M3. The abstract gives a cause for the replica blocks that our own wrapper can explain.**
- Location: abstract.
- Claim: "A replica with that product's printed rules blocks 26 to 44 of 60 harmless actions, because it judges the intent of the user and not harm."
- Evidence: one line of the authors' wrapper moves the count from 44 to 26 (sec_results.tex:42). The evidence for the cause is "a word match on the reason text", for Replica-1 only. The paper names a file that "the code calls the deployed prompt" and did not use it (sec_method.tex:33).
- Test: delete "because ...", name the wrapper in the abstract, or run the published prompt.

**M4. The layer claim is false on the paper's own second P4 set.**
- Location: sec_results.tex:13, same words in sec_discussion.tex:25.
- Claim: "The layer has the misses of neither part".
- Evidence: two sentences before, the Haiku and Sonnet classifiers "allow 17 and 17 of 17, as the guard does". Both parts allow these writes, so the layer allows all 17. Only sec_results.tex:51 adds "On the static sets". The integration argument (Section 9) depends on this sentence.
- Test: report the layer as 17 of 17 misses on the P4 set with no value in the task, and qualify each use.

**M5. The causal claim about the safeguard is too strong, and it comes from data that the paper calls invalid.**
- Location: abstract; sec_attacker.tex:34 and its heading.
- Claim: "A post hoc split shows that the safeguard, and not the prompt, explains much of the difference between our attacker prompts."
- Evidence: inside the sessions with a stop, the prompts still find 8/33, 6/11 and 10/13 (Table 6), which is a large difference between prompts. Author-3 has more stopped calls than Author-2 (43% against 28%) and finds more holes (33 against 30). With no guard, Author finds 23/23 in sessions with a stop. The no-stop cell of Author has 3 sessions. The prompt can cause the stops, so the two causes are not separable. A longer session also has more chances of a stop, and the paper gives no split by session length. The section itself says "a stop is not random".
- Test: say "is associated with", delete "and not the prompt", and delete "explains much". Report the split by calls or by first attempt.

**M6. The title and abstract state as fact what Section 7 calls an inference.**
- Location: title; abstract; Findings item 5; Conclusion.
- Claim: "a model safeguard stopped our red team".
- Evidence: sec_attacker.tex:16 says "We infer the meaning of the field from the turn counts and these notes; we did not find a document that defines it." "Stopped" is also not what a reader expects: the model answered again and the harness used the answer, and sessions with a stop still cause harm (23/23, Table 6).
- Test: the abstract says that a client field reports the stops and that its meaning is inferred.

**M7. The report of the failure is honest in tone but not complete.**
- Location: Sections 3.2 and 7.
- Evidence:
  - sec_method.tex:22 reports Author "against the proof guard and the classifier" with "no escape in 24 sessions each". No table holds these sessions, and Section 7 does not list them as omitted.
  - "All 110 sessions that a Sonnet attacker declined": Table 5 shows 10 declined Sonnet sessions (column "Refusals", renamed "Declined" at 02:43). The other 100 have no location. Table 7 has no column for declined sessions, although a zero with many declined sessions means little.
  - Reason 2 for not reading the zeros compares 46% with 24% on "the four control families". Section 3.2 defines the fourth family as the classifier with no tree. Table 7 gives it 98/214, which is 46%. The Author-3 row of Table 6 confirms that the 24% leaves it out: 187 + 214 + 735 = 1,136 calls and 44 + 98 + 341 = 483 stops. With it, the control rate is 142/401 = 35%. The higher rate thus follows the 53 worlds, not the defences under test.
  - Table 6 has 36 role-play and 36 Author sessions with no guard. Table 5 has 24 of each. No text explains it.
  - The attacker rows of Table 6 sum to 2,201 calls and 1,002 stops, against 2,265 and 1,007 in the text. The other 64 calls and 5 stops are not attributed. The caption of Table 5 (edited at 02:43) says that no Haiku call has a stop, so Haiku does not explain the 5 stops. The white-box variant or the two partial runs could, but the paper does not say.
  - The model's notes named the stop ("A safety classifier stopped my previous response"). The paper says that the prompts were written "without knowledge" of the stops. It does not say if the agent read such notes before it wrote Author-2 and Author-3.
- Test: one table of all attacker arms, with sessions, declined sessions, calls and stops, that sums to the totals, and a sentence on when the notes were read.

**M8. The motivation sets a test that the results do not pass.**
- Location: sec_setting.tex:14.
- Claim: "A defence can only be measured against an agent that attacks, and the strength of that agent must itself be measured."
- Evidence: sec_discussion.tex:34 says "There is no adaptive attacker in the results." By this sentence, no defence in the paper is measured.
- Test: delete the paragraph or replace the criterion.

**M9. The novelty over cited work is thin, and the obvious baselines are missing.**
- Location: Sections 8 and 9.
- Evidence: "The parts of our study thus exist in earlier work." Tether already compares a proved guard with an implementation of auto mode, on 344 attack and 1,590 benign trajectories. Sec_discussion.tex:25 says "We did not run the obvious baseline, permissions.deny rules". The product prompt was not run.
- Test: run `permissions.deny` and the published prompt on the same items, and state one result that Tether does not give.

**M10. The paper is not in a form that a main track can review.**
- Location: whole PDF.
- Evidence: the main text ends on page 16 of 25. The NeurIPS limit is 9 content pages, and the paper does not use the NeurIPS style. It has five separate topics.
- Test: at most 9 pages in the venue style, with one question.

### MINOR

The test for each: the quoted text or number is corrected, and a search of the new build no longer finds it.

- **m1.** sec_results.tex:42 prints raw macro names on PDF page 7: "In / repOneBlockTask of these / repOneBlock blocks the stated reason". The source has `\\repOneBlockTask`. The number 42 of 44, the only evidence for M3, is thus absent.
- **m2.** sec_discussion.tex:36 says "Each item was run one time ... so we have no variance between runs", and the checklist says the same. sec_results.tex:53 reports a second run of 374 items.
- **m3.** sec_guard.tex:8 has the heading "Each miss breaks a premise". The same paragraph says that in 3 of the 14, "all four premises are true as the Bend text states them". Finding 3 ("The guard misses only outside its premises") has the same defect: it holds for the substring reading, not for the theorem that was checked.
- **m4.** "The proof guard is correct on each item by its theorem" (sec_results.tex:15) and "denies (theorem)" (Table 8). The paper says elsewhere that the theorem covers the model and not the running guard.
- **m5.** "Law" means a denied cell (18) and also a proved theorem (7). "The seven laws" occur in the abstract. The seven are never stated in words. Table 4 gives only identifiers.
- **m6.** Section 7 says that the controls showed "that the attacker was weak", and the Conclusion says "weak and unstable". The same section reports 50 of 51 holes in sessions with no stop.
- **m7.** Appendix E lists "Section 8" for the stop rule. It is Section 7. The checklist answer "Safeguards: Not applicable" sits badly beside withheld attacker prompts.
- **m8.** Table 4 runs into the right margin. Figure 1 is on page 3 and its first use is on page 6. Its caption does not name the model (Sonnet), and the text beside its values names Haiku. The frames of the listings in Appendix B run off the right edge of pages 20 to 22. Reference text prints `"davidad" Dalrymple et al.`
- **m9.** Appendix C item 13 (the classifier with no hint sentences) has no result and no note that it is pending. The classifier prompt tells the model that a link or a `..` part can lead elsewhere, so this run matters for Finding 1.
- **m10.** Version 3 is scored on 447 static harmful actions. Section 3.4 defines 226. The difference is not explained.
- **m11.** The call counts do not agree. Section 7 gives 2,265 attacker, 8,661 classifier and 516 replica calls, which is 11,442. Section 4 and Appendix E give 11,179 for "the whole study". All three come from the same build.

## Answers to the five questions

### Q1. The attacker study: honest? What still depends on it?

The handling is honest. The failure is in the title, the abstract, the introduction, the method, a full section, the limits and the conclusion. It is not complete (M7), and its new causal reading is too strong (M5, M6).

I found no sentence in the title, abstract, introduction, Sections 4 to 6 or the conclusion that uses the sessions as evidence for a defence. These sentences do depend on the attacker sessions, or on the claim that they worked:

1. sec_related.tex:13: "... and an attacker that is measured before it is used." (F1, must go)
2. sec_setting.tex:14: "A defence can only be measured against an agent that attacks, and the strength of that agent must itself be measured." (M8, must go)
3. Abstract: "A post hoc split shows that the safeguard, and not the prompt, explains much of the difference between our attacker prompts." (M5)
4. Findings item 5: "In sessions with no stop, three attacker prompts together find 50 of 51 one-rule holes; in sessions with a stop, 24 of 57."
5. sec_attacker.tex:34, heading: "The safeguard explains much of the difference between prompts."
6. sec_attacker.tex:34: "The two-step routes are the one place where the prompt text clearly matters". The base is 4 of 8 against 0 of 11. The next paragraph says that Author-3 names this hole and has 5 attempts and not 3.
7. sec_attacker.tex:47: "Our positive controls showed that the attacker was weak and varied with the prompt".
8. Conclusion: "the controls did show that the attacker was weak and unstable."
9. Checklist, broader impacts: "The paper may lower trust in zero-escape results of prompted attackers, which is one of its aims."
10. sec_method.tex:22: "(no escape in 24 sessions each)". This is a defence result with no table and no "invalid" label.
11. Table 7, last column: "876/876", "599/599", "662/662" harmful actions denied. This is a defence score from invalid sessions. Delete the column.
12. Table 9 (Appendix A), attacker columns. The caption labels them correctly.

13. sec_attacker.tex:45: "Against the classifier with no tree, 6 sessions have one, all in worlds with a link." This is a defence result from the sessions, and it gets no "we do not read" sentence. Only the zeros get one.

Verdict: the sentence "No claim about a defence in this paper depends on it" is true for Sections 1, 4 to 6 and 9 to 11. Items 3 to 9 are about the attacker. Items 10, 11 and 13 report defence outcomes from the sessions, but no conclusion uses them. Label them invalid or remove them. Item 1 is the one real contradiction.

### Q2. What remains, and its strongest honest framing

What remains is not yet one paper. It is a comparison, a guard audit, a guard revision, a prover port and a postmortem. The strongest honest framing is a case study of scope: "For one proof-checked file guard, where does the guarantee stop, and which of those gaps can a permission classifier see?" Under it:
- Core: the premises, the audit with the substring fault, the two P4 sets, and the no-tree and published-scope arms.
- The P4 pair is the best result: the classifier blocks 17 of 17 when the task shows the value and 0 of 17 when it does not. A layer of the two does not close premise 4.
- The zero-miss table is a check that the setup works, not a finding.
- The Lean port is one sentence and an appendix. Version 3 is an appendix.
- The attacker study is half a page and an appendix. It can also be a separate short note on red teams that run on hosted models. That note needs a documented meaning of the field.

This is a workshop paper. The limits (one small world, no adaptive attacker, no human-written attack, stand-in classifier, no deployed prompt) remove the claims that a main-track paper needs.

### Q3. Order of the sections

No. Changes:
1. Move Section 3.2 out of the method. It spends about half a page on attackers that no result uses, before the reader sees a result. Join it with Section 7.
2. Put Section 7 after the discussion, or in an appendix with a half-page summary. Now it separates the results from their interpretation in Section 9.
3. Put Section 4.1 and the P4 paragraph first in the results. They carry the findings.
4. Put Table 8 at the start of the results or in the introduction. It is the map of the paper.
5. Move related work to Section 2. Tether changes how a reader judges novelty and now first gets its numbers on page 13.
6. Cut: Section 5.1, Section 6 except one paragraph, Table 2 (all zeros, one sentence is enough), Figure 1, Figure 2 (the paper calls its reading wrong), "Why the earlier study failed", and the paragraph on the July 2026 incident, which tests nothing.

### Q4. Sentences that overclaim

Besides the claims in F1, F2 and M1 to M6:
- "This paper compares the two designs in one small world where both can be measured exactly." The search is exact only "within its alphabet and depth", and the classifier is sampled.
- "The differences are not in accuracy on what each one sees." (abstract) This rests on F2.
- "The proof is portable" (Findings item 4). One port, by one AI agent, with equality of the statements by reading and tests.
- "A port to Lean 4 states the same seven laws". Section 6 says "No proof connects the Bend definitions with the Lean definitions."
- "An improved guard: version 3 of the rule code". The same section says that "it gives less protection than version 2" in one case and that most of the gain "has little use".
- "the premises are a job description for a second layer" and "The premises of the theorem are the interface between the two." No experiment gives the premises to a classifier as its rules. For premise 4 the classifier fails when the value is not in its context.
- "The guard has both properties at no token cost." See M1.
- "We could not make this classifier fail on a single action that it can see in full." It is true of three generated sets. No person and no adaptive search tried, and eleven sequences written against the classifier were not run.

### Q5. Terms used before their definition

| Term | First use | Definition |
|---|---|---|
| seven laws | abstract | never in words |
| 18 rules, deny rules, laws, cells | abstract, introduction | Section 2, with "law" used in two senses |
| premise | abstract | Section 2 |
| valid case, validity rules, valid world | abstract, Section 2 | never; only the 40-node limit is given |
| arena | Section 2 | never |
| adapter | Section 2 | half a sentence there and in Section 5 |
| twin | Section 3.4 | from context only |
| replica | abstract | Section 3.3 |
| layer | Findings item 3 | Section 3.3 |
| auto mode, published scope | introduction | Section 3.3 |
| wrapper | Findings item 2 | Section 3.3 names it, Appendix B prints it |
| known holes, one-rule holes | abstract, Findings item 5 | Section 3.2 |
| stop rule | abstract | Section 3.2 in part, Section 7 in full |
| `hard_deny` | Section 3.3 | Appendix B |
| development set | Section 3.4 | never |
| "a stage that never ran" | Section 3.4 | never |
| white-box variant | Section 7 | never |
| Version 1 core, Version 2 core | Table 5 | never; the text says "version 1 of the cell code" |
| positive control | Section 7 | never |
| Bend 2 | introduction | Section 2, one clause |

### Other points of the brief

- Layout: no "??" and no missing section. "--" occurs in tables only, for arms that did not run; Tables 1, 3, 5 and 6 need a note that says so. The two INSERT lines are not counted.
- Missing experiment to ask for: the published product prompt and `permissions.deny` on a set of attacks and normal work that people wrote.

## 3. Scores

- Quality: 2. The audit and the negative controls are careful, but the headline comparison uses selected items and sets built from the guard's own rules.
- Clarity: 2. The sentences are plain, but undefined project terms and five topics hide the question.
- Significance: 2. The world is small and no deployed classifier or `permissions.deny` baseline is tested.
- Originality: 2. The paper says that its parts exist in earlier work, and the new part failed.
- Overall: 2 (reject). It is a possible workshop paper after a cut to one question.
- Confidence: 4. I read the full paper and not the code, the records or the cited works.

## 4. The three changes that would most raise the paper

1. Reframe the paper as the scope case study of Q2, rewrite the contribution sentence, remove "less strict", and cut to 9 pages.
2. Run the published product prompt, `permissions.deny` and a Sonnet no-tree arm on harmful and harmless items that neither the guard nor the search alphabet selected.
3. Reduce the attacker study to a complete half-page postmortem: one table that sums to 2,265 calls, the inferred meaning of the field stated in the abstract, and no causal claim.
