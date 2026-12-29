import json, pathlib, collections, re
W = pathlib.Path(__file__).resolve().parent; O = W.parent/"R20_report_check.md"
N = json.load(open(W/"numbers.json")); F = json.load(open(W.parent/"R20_fixes.json"))
extra = [  # findings with no text replacement
 ("wrong", "`gen/numbers_codex.tex`, `cxDiffHigh`", "33", "The macro has simulation error. The exact distribution of the same world bootstrap (10 worlds, all draws) has its 2.5% point at about -12 and its 97.5% point at about 35. R16 has -12 to 36. The script uses 20,000 draws and gives -11 and 33.", "Use the exact distribution in `after_analysis.py`, or keep the word \"about\" (the fix file does this)."),
 ("wrong", "`competition/study/control/after_analysis.py` (source of `cxAnswersSame`)", "`if x.get(\"reset\"): live.reset()`", "No row has the field `reset`. The one reset of the records (`I2-dev`, `mutant-h4`, turn 6) is not replayed, and 6 replayed answers differ from the record. With the reset, my replay has 0 mismatches. The value stays 685 of 690.", "Repair the replay. No number of the report changes."),
 ("style", "`gen/tab_zeros.tex`, `tab_kinds.tex`, `tab_cost.tex`, `tab_programs.tex`", "\"53 worlds\"", "The text says \"main worlds\". These are two names for one set.", "Print \"Main worlds (53)\" in the generator."),
 ("style", "`r_setting.tex`, `a_limits.tex`, `app_codex.tex`", "\"cell\"", "The word has three meanings: a cell of the rule table, a cell of the command set, and a cell of the attacker experiment.", "Use \"law cell\", \"command group\" and \"attacker setup\"."),
 ("style", "`r_translation.tex`, `a_commands.tex`", "\"plain translation\", \"`v2`\", \"the rule core\"", "The text and the tables use three names for one unit.", "Say one time in Section 3.3: \"`v2` is the rule core with the plain translation\"."),
 ("style", "Title", "\"A Proof-Checked File Guard\"", "The theorem covers a model of the guard. The title is acceptable only because Section 2 says this. The rule core of the command set has no proof.", "Optional: \"A File Guard with a Machine-Checked Model\"."),
 ("stale", "`README.md`", "\"`report.pdf` has 7 pages of main text\"", "I built a copy with all fixes: no error, no undefined reference, and the main text ends on page 8.", "Write the new page count after the edit, or cut text."),
 ("style", "`a_misc.tex`", "\"It started AI subagents for the audit\"", "The frozen appendix names the model family of the subagents (Claude Opus). The report lost it.", "Add \"(Claude Opus)\"."),
]
c = collections.Counter(i["kind"] for i in F) + collections.Counter(e[0] for e in extra)
q = lambda s: s.replace("|", "\\|").replace("\n", " ")
L = [f"WRONG: {c['wrong']}. TOO WIDE: {c['too wide'] } (one of these has no support at all). STALE: {c['stale']}. STYLE: {c['style']}.", "",
"# R20: fact check of the technical report in `docs/paper/report/`", "",
"An AI agent wrote this review. It made no model call and changed no existing file. It did not open the held-out fault files. Three limits apply. It used the `World` and harm code of the project for the replay. It did not run a shell command under test. It did not check the primary sources of the citations.", "",
"**Short result.** The numbers agree with the records. One interval limit has simulation error (33, exact about 35). The faults are in the words around the numbers: the unit under test, the sets behind the counts of Appendix H, one lost disclosure, and one unsupported sentence about the input of product classifiers.", "",
"The fix file `R20_fixes.json` has " + str(len(F)) + " replacements. Each `old` text occurs exactly one time, and all of them apply in order to a copy. The copy builds with `pdflatex` and has no undefined reference.", "",
"## Method", "",
"- `R20_work/recompute.py` reads the record files with its own code and does not import project code. Rows with the source `replay.py` are different: they are a new run of project functions (`plan_count`, `ladder.Run`). R14 (finding B1) got the same 12 for the first pilot with its own code. The 685 has my own loop around the session code of the project.",
"- `R20_work/replay.py` replays the recorded answers on the 34 code faults, counts the two pilots by the plan, and runs the script on the rule core with no fault.",
"- `R20_work/style.py` checks labels, citations, forbidden words and sentence length. Each referenced label and each cited key exists.",
"- `R20_work/make_fixes.py` writes and tests the fix file.", "",
"## Numbers", "",
"\"Review output\" means that the value exists only in the text output of an earlier review, and I compared it with that output only. The macros of `a_commands.tex` are also here. All cells of Tables 1, 2, 3 and 5 that come from the command set or the earlier sets agree with the records.", "",
"| Macro | Report | Recount | Result | Source | Used in |", "| :- | -: | -: | :- | :- | :- |"]
for m, r, v, res, s, w in N:
    L.append(f"| `{m}` | {q(r)} | {q(str(v))} | {'different (simulation error)' if res == 'DIFFERENT' else 'same'} | {s.replace('review text output only', 'review output')} | {w} |")
L += ["", "Notes on sets and denominators:", "",
"- **762 has three bases.** It is 762 of 4,075 (`cp` and `mv`), of 4,469 (all plain runs) and of 4,229 (one group of the command set). The report uses 4,075 in the text and names it. Table 1 uses 4,469 as the base of the corrected translations, and its caption explains this. This use is correct.",
"- **The guard process** decided on 762 commands. These are only the commands that the rule core allows and that cause harm. They are no sample.",
"- **Pilot 1** is 12 by the first three attempts of each session. The session record has 13.",
"- **The 36 absent laws** are 36 sessions with 18 laws. The script finds all 36 also in the batch budget.",
"- **The 725 calls** are the new calls. The 46 calls from the second pilot are not in the token counts.",
"- **Typed numbers of Appendix H.** \"18 laws\", \"17 development code faults\", \"12 times\", \"3 attempts of at most 6 actions\" have no macro. They agree with `codex_attacker.py` and the session records.",
"- **New faults.** Of the 17 that the script finds, 7 come from step 1, 4 from step 2 and 6 from step 3. None comes from the repeat step.", "",
"## Claims: marks by section", "",
"A sentence that is not in the findings below is licensed by the records or by the reviews R14 to R19.", "",
"| Section | Licensed | Findings |", "| :- | :- | :- |",
"| Abstract | The counts, the built commands, one system, the invalid study, no human check | The unit is the Python rule core; the later attacker met planted faults only |",
"| Introduction | The example, the zeros, the limits of the last paragraph | \"Measures how often\", the unit, 53 affected worlds, the base of the 14 audit misses, the advice of R11 |",
"| Section 3 | All counts; the causes of the 858; the three kinds; the statement about bases in Section 3.5 | The control for `cp -r`, \"That zero held\", the cost in addition to present denials |",
"| Section 4 | The 17 writes, the audit, the Lean theorem | \"Sees no content\", \"No layer can stop\" |",
"| Section 6 | The counts and the last limit | \"Which no product gives\" |",
"| Section 7 | All sentences | None |",
"| Limits, conclusion | The commands, one system, the missing baselines | The 762, the lost disclosure, \"the two places\" |",
"| Appendix H | The counts of Table 13, the post hoc label, the zero on 53 worlds | See the findings: most sentences around the counts need a limit |", "",
"## Honesty of the frame", "",
"- **Who wrote it, and no human check.** Clear, in the title block, the abstract and Appendices J and P.",
"- **Approval.** Not clear. The plan cites decisions of one owner. The frozen text says that the owners agreed to none of the design choices of the night, and the report lost that sentence.",
"- **Exploratory.** Clear in Section 7 and Appendix H for the attacker. Section 2 says that the plan is not a preregistration.",
"- **The invalid study.** Clear in Section 7 and Appendix G, with the broken stop rule and the counts.",
"- **Other lost disclosures.** The frozen limits say that the proved-kernel mode of Bend was not run, and that one generator made the main worlds and the development worlds. The fix file puts both back.",
"- **Forbidden words.** I found no use of \"safe\", \"verified\" or \"proven\" for the guard as a whole, no claim of priority, and no claim that a human checked something.", "",
"## Consistency and language", "",
"- **Captions.** Each table has a caption. Two did not name the sets (`tab:static`, `tab:stress`), and `tab:codex` did not say what its sets hold. The fix file has the three corrections. The other captions name their sets.",
"- **Same count, same value.** All counts come from macros, so I found no count with two values. One pair of statements disagreed: \"That zero held\" (Section 3.6) and \"The zeros ... did not hold\" (Appendix A).",
"- **Passive voice.** The passive sentences of the main text name the actor or do not need it. The conclusion says \"was corrected on\", and Section 9 says that we wrote both corrections.",
"- **Idioms.** \"The price is\" (Section 3.6) is the only one that I changed.",
"- **Long sentences.** Six sentences of the abstract, the introduction, Section 3 and Appendix H had more than 25 words. The fix file changes each one.", "",
"## Findings", ""]
for n, k in enumerate(sorted(F, key=lambda i: ["wrong", "too wide", "stale", "style"].index(i["kind"])), 1):
    L += [f"### {n}. {k['kind'].upper()}: `{k['file']}`", "", "- **Text.**", "", "```latex", k["old"].rstrip("\n"), "```", "", f"- **Evidence.** {k['why'][0].upper() + k['why'][1:]}.", "- **Correction.**", "", "```latex", k["new"].rstrip("\n"), "```", ""]
L += ["## Findings with no text replacement", "", "| Kind | Place | Text | Evidence | Correction |", "| :- | :- | :- | :- | :- |"]
L += ["| " + " | ".join([k.upper(), a, t, q(e), f]) + " |" for k, a, t, e, f in extra]
L += ["", "## Not checked", "",
"- The primary sources of the citations.",
"- The counts that only R12 and R14 have, beyond a comparison with their output and the sum 836 + 22 = 858.",
"- The numbers of the frozen tables in Appendices B to G, except the macros in the table above.",
"- The description, the blindness and the worlds of the 36 new faults, because the files are held out. `after_analysis.py` does not count their worlds: it copies the count of faults.",
"- The model and the effort that answered. No record shows them."]
O.write_text("\n".join(L) + "\n"); print(L[0], len(N))
