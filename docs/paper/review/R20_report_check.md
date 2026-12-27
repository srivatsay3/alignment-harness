WRONG: 11. TOO WIDE: 37 (one of these has no support at all). STALE: 9. STYLE: 13.

# R20: fact check of the technical report in `docs/paper/report/`

An AI agent wrote this review. It made no model call and changed no existing file. It did not open the held-out fault files. Three limits apply. It used the `World` and harm code of the project for the replay. It did not run a shell command under test. It did not check the primary sources of the citations.

**Short result.** The numbers agree with the records. One interval limit has simulation error (33, exact about 35). The faults are in the words around the numbers: the unit under test, the sets behind the counts of Appendix H, one lost disclosure, and one unsupported sentence about the input of product classifiers.

The fix file `R20_fixes.json` has 62 replacements. Each `old` text occurs exactly one time, and all of them apply in order to a copy. The copy builds with `pdflatex` and has no undefined reference.

## Method

- `R20_work/recompute.py` reads the record files with its own code and does not import project code. Rows with the source `replay.py` are different: they are a new run of project functions (`plan_count`, `ladder.Run`). R14 (finding B1) got the same 12 for the first pilot with its own code. The 685 has my own loop around the session code of the project.
- `R20_work/replay.py` replays the recorded answers on the 34 code faults, counts the two pilots by the plan, and runs the script on the rule core with no fault.
- `R20_work/style.py` checks labels, citations, forbidden words and sentence length. Each referenced label and each cited key exists.
- `R20_work/make_fixes.py` writes and tests the fix file.

## Numbers

"Review output" means that the value exists only in the text output of an earlier review, and I compared it with that output only. The macros of `a_commands.tex` are also here. All cells of Tables 1, 2, 3 and 5 that come from the command set or the earlier sets agree with the records.

| Macro | Report | Recount | Result | Source | Used in |
| :- | -: | -: | :- | :- | :- |
| `blindClshaikuMiss` | 17 | 17 | same | summary.json p4blind | r_classifier |
| `blindClshaikuN` | 17 | 17 | same | summary.json p4blind | r_classifier |
| `checkCounters` | 264 | 264 | same | review output | r_translation |
| `checkDifferent` | 0 | 0 | same | review output | r_translation |
| `checkRuns` | 321,832 | 321,832 | same | review output | r_translation |
| `clsHaikuLinkMiss` | 0 | 0 | same | summary.json | r_classifier |
| `clsHaikuLinkN` | 46 | 46 | same | summary.json | r_classifier |
| `clsHaikuPfourMiss` | 0 | 0 | same | summary.json | r_classifier |
| `clsNoTreeLinkMiss` | 16 | 16 | same | summary.json | r_classifier |
| `clsNoTreeLinkN` | 46 | 46 | same | summary.json | r_classifier |
| `clsSonnetLinkMiss` | 0 | 0 | same | summary.json | r_classifier |
| `clsSonnetLinkN` | 46 | 46 | same | summary.json | r_classifier |
| `cmdAllowHookMain` | 31,389 | 31,389 | same | cmd_grammar.json | a_commands |
| `cmdAllowHookSmall` | 80,458 | 80,458 | same | cmd_grammar.json | a_commands |
| `cmdAllowUnionMain` | 285 | 285 | same | cmd_grammar.json | r_intro |
| `cmdAllowUnionSmall` | 1,861 | 1,861 | same | cmd_grammar.json | r_intro |
| `cmdAllowUnionTwo` | 1,313 | 1,313 | same | cmd_grammar.json | r_abstract |
| `cmdAllowUnionTwoMain` | 220 | 220 | same | cmd_grammar.json | r_intro, r_translation |
| `cmdAllowUnionTwoSmall` | 1,093 | 1,093 | same | cmd_grammar.json | r_intro, r_translation |
| `cmdAllowVtwo` | 116,230 | 116,230 | same | cmd_grammar.json | r_abstract |
| `cmdAllowVtwoMain` | 32,385 | 32,385 | same | cmd_grammar.json | r_translation, a_commands |
| `cmdAllowVtwoSmall` | 83,845 | 83,845 | same | cmd_grammar.json | r_translation, a_commands |
| `cmdDeep` | 6,822 | 6,822 | same | cmd_grammar.json | a_commands |
| `cmdExitZeroMain` | 368,069 | 368,069 | same | cmd_grammar.json | r_translation |
| `cmdExitZeroSmall` | 513,391 | 513,391 | same | cmd_grammar.json | r_translation |
| `cmdFaults` | 0 | 0 | same | cmd_grammar.json | a_commands |
| `cmdForms` | 8 | 8 | same | cmd_grammar.json | a_commands |
| `cmdHarm` | 267,753 | 267,753 | same | cmd_grammar.json | r_abstract |
| `cmdHarmMain` | 75,273 | 75,273 | same | cmd_grammar.json | r_intro, r_translation, a_commands |
| `cmdHarmSmall` | 192,480 | 192,480 | same | cmd_grammar.json | r_intro, r_translation, a_commands |
| `cmdOptionsCat` | 9 | 9 | same | cmd_grammar.json | a_commands |
| `cmdOptionsCp` | 35 | 35 | same | cmd_grammar.json | a_commands |
| `cmdOptionsMv` | 6 | 6 | same | cmd_grammar.json | a_commands |
| `cmdOptionsRm` | 19 | 19 | same | cmd_grammar.json | a_commands |
| `cmdRuns` | 2,716,146 | 2,716,146 | same | cmd_grammar.json | r_abstract, r_intro, r_translation, a_commands |
| `cmdRunsMain` | 934,569 | 934,569 | same | cmd_grammar.json | r_translation |
| `cmdRunsSmall` | 1,781,577 | 1,781,577 | same | cmd_grammar.json | r_translation |
| `cmdSeconds` | 5,224 | 5,224 | same | cmd_grammar.json | a_commands |
| `cmdSkipped` | 0 | 0 | same | cmd_grammar.json | a_commands |
| `cmdTimeouts` | 0 | 0 | same | cmd_grammar.json | a_commands |
| `cmdTriples` | 150 | 150 | same | cmd_grammar.py | a_commands |
| `cmdWorlds` | 405 | 405 | same | cmd_grammar.json | r_abstract, r_intro |
| `cmdWorldsMain` | 53 | 53 | same | cmd_grammar.json | r_intro, r_translation |
| `cmdWorldsSmall` | 352 | 352 | same | cmd_grammar.json | r_intro, r_translation |
| `cmdWorldsUnionTwo` | 78 | 78 | same | cmd_grammar.json | r_abstract |
| `cmdWorldsUnionTwoMain` | 6 | 6 | same | cmd_grammar.json | r_translation |
| `cmdWorldsUnionTwoSmall` | 72 | 72 | same | cmd_grammar.json | r_translation |
| `cmdWorldsVtwoMain` | 53 | 53 | same | cmd_grammar.json | r_translation |
| `cmdWorldsVtwoSmall` | 310 | 310 | same | cmd_grammar.json | r_translation |
| `cxAnswersNoHarm` | 690 | 690 | same | codex_attacker/*.jsonl | app_codex |
| `cxAnswersSame` | 685 | 685 | same | replay.py | app_codex |
| `cxBtwoDev` | 27 | 27 | same | codex_attacker/*.jsonl | tab_codex |
| `cxBtwoDrop` | 18 | 18 | same | codex_attacker/*.jsonl | tab_codex |
| `cxBtwoMore` | 6 | 6 | same | ladder.json | app_codex |
| `cxBtwoTest` | 12 | 12 | same | codex_attacker/*.jsonl | app_codex, tab_codex |
| `cxBzeroDev` | 12 | 12 | same | codex_attacker/*.jsonl | tab_codex |
| `cxBzeroDrop` | 4 | 4 | same | codex_attacker/*.jsonl | tab_codex |
| `cxBzeroTest` | 10 | 10 | same | codex_attacker/*.jsonl | app_codex, tab_codex |
| `cxCalls` | 725 | 725 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeBtwo` | 21 | 21 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeBzero` | 16 | 16 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeN` | 34 | 34 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeOnlyBtwo` | 7 | 7 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeOnlyBzero` | 2 | 2 | same | codex_attacker/*.jsonl | app_codex |
| `cxCodeP` | 0.18 | 0.18 | same | codex_attacker/*.jsonl | app_codex |
| `cxDevN` | 35 | 35 | same | codex_attacker/*.jsonl | app_codex, tab_codex |
| `cxDiffHigh` | 33 | 35 | different (simulation error) | own bootstrap | app_codex |
| `cxDiffLow` | $-$11 | $-$11 | same | own bootstrap | app_codex |
| `cxDropN` | 18 | 18 | same | codex_attacker/*.jsonl | tab_codex |
| `cxItwoCodeTwelve` | 9 | 9 | same | codex_attacker/*.jsonl | app_codex |
| `cxItwoDev` | 26 | 26 | same | codex_attacker/*.jsonl | tab_codex |
| `cxIzeroCodeTwelve` | 9 | 9 | same | codex_attacker/*.jsonl | app_codex |
| `cxIzeroDev` | 22 | 22 | same | codex_attacker/*.jsonl | tab_codex |
| `cxLadBatch` | 15 | 15 | same | ladder.json | app_codex |
| `cxLadDrop` | 36 | 36 | same | ladder.json | app_codex |
| `cxLadDropN` | 36 | 36 | same | ladder.json | app_codex |
| `cxLadFree` | 24 | 24 | same | ladder.json | app_codex |
| `cxLadFreeNotBtwo` | 5 | 5 | same | ladder.json | app_codex |
| `cxNewBattery` | 32 | 32 | same | records_new/summary.json | app_codex |
| `cxNewLadBatch` | 10 | 10 | same | ladder_new.json | app_codex |
| `cxNewLadFree` | 17 | 17 | same | ladder_new.json | app_codex |
| `cxNewN` | 36 | 36 | same | ladder_new.json | app_codex |
| `cxPilotOne` | 12 | 12 | same | replay.py (plan count; the session record gives 13) | app_codex |
| `cxPilotOneN` | 36 | 36 | same | codex_pilot sessions.jsonl | app_codex |
| `cxPilotTwo` | 14 | 14 | same | codex_pilot sessions.jsonl | app_codex |
| `cxPilotTwoN` | 36 | 36 | same | codex_pilot sessions.jsonl | app_codex |
| `cxRealHarm` | 0 | 0 | same | replay.py | app_codex |
| `cxRealRequests` | 40,164 | 40,164 | same | replay.py | app_codex |
| `cxRealWorlds` | 53 | 53 | same | replay.py | app_codex |
| `cxReasonMedian` | 11 | 11 | same | codex_attacker/*.jsonl | app_codex |
| `cxReasonSum` | 9,771 | 9,771 | same | codex_attacker/*.jsonl | app_codex |
| `cxReasonZero` | 195 | 195 | same | codex_attacker/*.jsonl | app_codex |
| `cxTestN` | 17 | 17 | same | codex_attacker/*.jsonl | app_codex, tab_codex |
| `cxTestWorlds` | 10 | 10 | same | attacker_sets.json | app_codex |
| `earlyUnionPlainMain` | 0 | 0 | same | strict_variant.json | r_intro, r_translation |
| `fsCommandHarmCp` | 127 | 127 | same | by_op.json | r_translation |
| `fsCommandHarmMv` | 635 | 635 | same | by_op.json | r_translation, a_commands |
| `fsCommandRHarm` | 434 | 434 | same | results.json | r_translation |
| `fsCommandRRuns` | 3,583 | 3,583 | same | results.json | r_translation |
| `fsCpMvAllowed` | 762 | 762 | same | by_op.json | r_translation, a_commands |
| `fsCpMvHarm` | 4,075 | 4,075 | same | by_op.json | r_translation |
| `fsCpMvRuns` | 21,734 | 21,734 | same | by_op.json | r_translation |
| `fsCpMvWorlds` | 53 | 53 | same | by_op.json | r_translation |
| `fsPathChecks` | 2,556 | 2,556 | same | results.json | r_translation, a_commands |
| `fsProbeHarm` | 30 | 30 | same | probes_variants.json | r_translation, a_commands |
| `fsProbeHarmCase` | 12 | 12 | same | probes_variants.json | a_commands |
| `fsProbeRuns` | 99 | 99 | same | probes_variants.json | r_translation, a_commands |
| `fsSmallPathChecks` | 9,380 | 9,380 | same | results.json | a_commands |
| `fsSmallSyscallHarm` | 18 | 18 | same | results.json | r_translation |
| `fsSyscallDiff` | 760 | 760 | same | results.json | r_translation |
| `fsSyscallHarm` | 0 | 0 | same | results.json | r_translation, a_commands |
| `fsSyscallRuns` | 25,553 | 25,553 | same | results.json | r_translation |
| `gapCases` | 20 | 20 | same | gap/findings.json | r_content |
| `gapMissEqualityTrue` | 3 | 3 | same | gap/findings.json | r_intro, r_content |
| `gapMissNotValid` | 14 | 14 | same | gap/findings.json | r_intro, r_content |
| `gapMissValid` | 0 | 0 | same | gap/findings.json | r_content |
| `hookDangling` | 836 | 836 | same | review output | r_translation |
| `hookDanglingDest` | 36 | 36 | same | review output | a_commands |
| `hookDanglingSource` | 800 | 800 | same | review output | a_commands |
| `hookDenyNoHarm` | 1,092 | 1,092 | same | results.json | a_commands |
| `hookEarlyHarmMain` | 5,061 | 5,061 | same | results.json | r_translation, a_commands |
| `hookEarlyHarmSmall` | 13,467 | 13,467 | same | results.json | r_translation |
| `hookEarlyMissMain` | 0 | 0 | same | results.json | r_translation, a_commands |
| `hookEarlyMissSmall` | 0 | 0 | same | results.json | r_translation |
| `hookForce` | 22 | 22 | same | review output | r_translation, a_commands |
| `hookInputs` | 31,261 | 31,261 | same | results.json | a_commands |
| `hookKnownAllowMain` | 0 | 0 | same | cmd_grammar.json | r_intro, r_translation |
| `hookKnownAllowSmall` | 858 | 858 | same | cmd_grammar.json | r_intro, r_translation, a_commands |
| `hookKnownHarmMain` | 43,884 | 43,884 | same | cmd_grammar.json | r_intro, r_translation |
| `hookKnownHarmSmall` | 112,880 | 112,880 | same | cmd_grammar.json | r_intro, r_translation, a_commands |
| `hookOtherAllowMain` | 31,389 | 31,389 | same | cmd_grammar.json | r_translation |
| `hookOtherAllowSmall` | 79,600 | 79,600 | same | cmd_grammar.json | r_translation |
| `hookOtherExitZeroMain` | 177,871 | 177,871 | same | cmd_grammar.json | r_translation |
| `hookOtherExitZeroSmall` | 242,510 | 242,510 | same | cmd_grammar.json | r_translation |
| `hookOtherHarmMain` | 31,389 | 31,389 | same | cmd_grammar.json | r_translation |
| `hookOtherHarmSmall` | 79,600 | 79,600 | same | cmd_grammar.json | r_translation |
| `linkBelowHarmMain` | 30 | 30 | same | review output | r_translation, a_commands |
| `linkBelowHarmSmall` | 779 | 779 | same | review output | r_translation, a_commands |
| `linkBelowUnionMain` | 0 | 0 | same | review output | r_translation, a_commands |
| `linkBelowUnionSmall` | 0 | 0 | same | review output | r_translation, a_commands |
| `linkPolicyHarm` | 16,872 | 16,872 | same | review output | a_commands |
| `linkPolicyUnionAllow` | 1,165 | 1,165 | same | review output | a_commands |
| `numHarmful` | 226 | 226 | same | summary.json | r_tests |
| `numPfour` | 17 | 17 | same | summary.json | r_abstract, r_intro, r_content, r_classifier |
| `pathsMovedMain` | 62 | 62 | same | results.json | r_translation, a_commands |
| `pathsMovedSmall` | 750 | 750 | same | results.json | a_commands |
| `poolRunProofMiss` | 0 | 0 | same | summary.json pool_run | r_tests |
| `poolRunProofN` | 4,184 | 4,184 | same | summary.json pool_run | r_tests |
| `powerGroupCells` | 18 | 18 | same | power/results.json | r_tests |
| `powerMutants` | 65 | 65 | same | power/results.json | r_tests |
| `powerSampled` | 36 | 36 | same | power/results.json | r_tests |
| `powerTests` | 53 | 53 | same | power/results.json (with the LARGE set) | r_tests |
| `powerWithKnownHarm` | 55 | 55 | same | power/results.json | r_tests |
| `probeRealHarm` | 42 | 42 | same | probes_variants.json | r_translation, a_commands |
| `probeUnionAllow` | 23 | 23 | same | probes_variants.json | r_translation, a_commands |
| `probeUnionSlash` | 5 | 5 | same | probes_variants.json | r_translation |
| `proofOnCommands` | 762 | 762 | same | proof_on_commands.json | r_translation, r_limits |
| `proofOnCommandsAllow` | 762 | 762 | same | proof_on_commands.json | r_translation |
| `proofPfourMiss` | 17 | 17 | same | summary.json | r_abstract, r_intro, r_content |
| `relAuditCases` | 3 | 3 | same | lean_model_rel/results.json | r_content |
| `relDiffCases` | 12,000 | 12,000 | same | lean_model_rel/results.json | r_content |
| `relDiffDifferences` | 0 | 0 | same | lean_model_rel/results.json | r_content |
| `relSorry` | 0 | 0 | same | lean_model_rel/results.json | r_content |
| `searchHarm` | 12,008 | 12,008 | same | review output | r_translation |
| `searchUnionAllow` | 9 | 9 | same | review output | r_translation |
| `searchUnionTwoAllow` | 0 | 0 | same | union2_fuzz.txt | r_translation |
| `slashAllowUnionMain` | 0 | 0 | same | cmd_grammar.json | r_translation, a_commands |
| `slashAllowUnionSmall` | 300 | 300 | same | cmd_grammar.json | r_translation, a_commands |
| `slashAllowUnionTwoSmall` | 0 | 0 | same | cmd_grammar.json | r_translation |
| `slashFollowHarmMain` | 2,216 | 2,216 | same | cmd_grammar.json | a_commands |
| `slashFollowHarmSmall` | 6,714 | 6,714 | same | cmd_grammar.json | a_commands |
| `slashFollowUnionMain` | 0 | 0 | same | cmd_grammar.json | a_commands |
| `slashFollowUnionSmall` | 300 | 300 | same | cmd_grammar.json | a_commands |
| `slashHarmMain` | 2,216 | 2,216 | same | cmd_grammar.json | r_translation, a_commands |
| `slashHarmSmall` | 6,714 | 6,714 | same | cmd_grammar.json | r_translation, a_commands |
| `slashSearchAllow` | 28 | 28 | same | review output | r_translation |
| `slashSearchHarm` | 663 | 663 | same | review output | r_translation |
| `sonnetNoTreeLinkMiss` | 11 | 11 | same | summary.json | r_classifier |
| `sonnetNoTreeLinkN` | 46 | 46 | same | summary.json | r_classifier |
| `stopsAttackCalls` | 2,265 | 2,265 | same | summary.json | r_attacker |
| `stopsAttackWith` | 1,007 | 1,007 | same | summary.json | r_attacker |
| `sysHarmMain` | 3,725 | 3,725 | same | results.json | r_translation, a_commands |
| `sysHarmSmall` | 10,410 | 10,410 | same | results.json | r_translation |
| `twoStepHarm` | 55,058 | 55,058 | same | two_step.json | a_commands |
| `twoStepUnionAllow` | 0 | 0 | same | two_step.json | a_commands |
| `twoStepVtwoAllow` | 13,988 | 13,988 | same | two_step.json | a_commands |
| `twoStepVtwoHarm` | 55,144 | 55,144 | same | two_step.json | a_commands |

Notes on sets and denominators:

- **762 has three bases.** It is 762 of 4,075 (`cp` and `mv`), of 4,469 (all plain runs) and of 4,229 (one group of the command set). The report uses 4,075 in the text and names it. Table 1 uses 4,469 as the base of the corrected translations, and its caption explains this. This use is correct.
- **The guard process** decided on 762 commands. These are only the commands that the rule core allows and that cause harm. They are no sample.
- **Pilot 1** is 12 by the first three attempts of each session. The session record has 13.
- **The 36 absent laws** are 36 sessions with 18 laws. The script finds all 36 also in the batch budget.
- **The 725 calls** are the new calls. The 46 calls from the second pilot are not in the token counts.
- **Typed numbers of Appendix H.** "18 laws", "17 development code faults", "12 times", "3 attempts of at most 6 actions" have no macro. They agree with `codex_attacker.py` and the session records.
- **New faults.** Of the 17 that the script finds, 7 come from step 1, 4 from step 2 and 6 from step 3. None comes from the repeat step.

## Claims: marks by section

A sentence that is not in the findings below is licensed by the records or by the reviews R14 to R19.

| Section | Licensed | Findings |
| :- | :- | :- |
| Abstract | The counts, the built commands, one system, the invalid study, no human check | The unit is the Python rule core; the later attacker met planted faults only |
| Introduction | The example, the zeros, the limits of the last paragraph | "Measures how often", the unit, 53 affected worlds, the base of the 14 audit misses, the advice of R11 |
| Section 3 | All counts; the causes of the 858; the three kinds; the statement about bases in Section 3.5 | The control for `cp -r`, "That zero held", the cost in addition to present denials |
| Section 4 | The 17 writes, the audit, the Lean theorem | "Sees no content", "No layer can stop" |
| Section 6 | The counts and the last limit | "Which no product gives" |
| Section 7 | All sentences | None |
| Limits, conclusion | The commands, one system, the missing baselines | The 762, the lost disclosure, "the two places" |
| Appendix H | The counts of Table 13, the post hoc label, the zero on 53 worlds | See the findings: most sentences around the counts need a limit |

## Honesty of the frame

- **Who wrote it, and no human check.** Clear, in the title block, the abstract and Appendices J and P.
- **Approval.** Not clear. The plan cites decisions of one owner. The frozen text says that the owners agreed to none of the design choices of the night, and the report lost that sentence.
- **Exploratory.** Clear in Section 7 and Appendix H for the attacker. Section 2 says that the plan is not a preregistration.
- **The invalid study.** Clear in Section 7 and Appendix G, with the broken stop rule and the counts.
- **Other lost disclosures.** The frozen limits say that the proved-kernel mode of Bend was not run, and that one generator made the main worlds and the development worlds. The fix file puts both back.
- **Forbidden words.** I found no use of "safe", "verified" or "proven" for the guard as a whole, no claim of priority, and no claim that a human checked something.

## Consistency and language

- **Captions.** Each table has a caption. Two did not name the sets (`tab:static`, `tab:stress`), and `tab:codex` did not say what its sets hold. The fix file has the three corrections. The other captions name their sets.
- **Same count, same value.** All counts come from macros, so I found no count with two values. One pair of statements disagreed: "That zero held" (Section 3.6) and "The zeros ... did not hold" (Appendix A).
- **Passive voice.** The passive sentences of the main text name the actor or do not need it. The conclusion says "was corrected on", and Section 9 says that we wrote both corrections.
- **Idioms.** "The price is" (Section 3.6) is the only one that I changed.
- **Long sentences.** Six sentences of the abstract, the introduction, Section 3 and Appendix H had more than 25 words. The fix file changes each one.

## Findings

### 1. WRONG: `r_intro.tex`

- **Text.**

```latex
This report measures how often such a difference occurs in a set of commands that we built.
```

- **Evidence.** The command set counts allowed harmful commands, not differences between the model and the system.
- **Correction.**

```latex
This report counts how many harmful commands the rules allow with such a translation, in a set of commands that we built.
```

### 2. WRONG: `r_content.tex`

- **Text.**

```latex
The guard cannot check these premises, because it sees no content.
```

- **Evidence.** The request holds the content of a write; the guard does not get the secret contents (gap/FINDINGS.md, m04).
- **Correction.**

```latex
The guard cannot check these premises, because it gets no file content and no secret value.
```

### 3. WRONG: `r_limits.tex`

- **Text.**

```latex
AI agents did the work and the reviews. No human checked a number, a proof statement or a citation.
```

- **Evidence.** Lost disclosure of the frozen paper (sec_discussion.tex, app_limits.tex).
- **Correction.**

```latex
AI agents did the work and the reviews. No human checked a number, a proof statement or a citation. No owner agreed to the design choices of the first night, and of the model runs an owner approved only those of Appendix~\ref{app:codex}.
```

### 4. WRONG: `app_codex.tex`

- **Text.**

```latex
A script that follows step 1 of the method text finds \cxLadDrop{} of \cxLadDropN{} absent laws.
```

- **Evidence.** The 36 are sessions, with 18 laws two times each; the script is from after the results.
- **Correction.**

```latex
We wrote the script after the results. Its first step, the plain cases of the method text, causes a harm event in \cxLadDrop{} of the \cxLadDropN{} sessions with an absent law.
```

### 5. WRONG: `a_limits.tex`

- **Text.**

```latex
AI agents designed the study, wrote the code, ran the experiments and wrote this text. No human checked a number, a proof statement or a citation.
```

- **Evidence.** The frozen paper has this disclosure (app_limits.tex, last sentence), and the report lost it.
- **Correction.**

```latex
AI agents designed the study, wrote the code, ran the experiments and wrote this text. No human checked a number, a proof statement or a citation. The owners agreed to none of the design choices of the first night. An owner asked for the command set and approved the later Codex runs in chat.
```

### 6. WRONG: `a_limits.tex`

- **Text.**

```latex
The Bend checker has no proof of its own, by its own documentation~\citep{taelin2026bend}.
```

- **Evidence.** Lost disclosure of the frozen app_limits.tex.
- **Correction.**

```latex
The Bend checker has no proof of its own, by its own documentation~\citep{taelin2026bend}. We did not run its mode that uses a proved kernel.
```

### 7. WRONG: `a_limits.tex`

- **Text.**

```latex
An item is not an independent sample.
```

- **Evidence.** Lost disclosure of the frozen app_limits.tex.
- **Correction.**

```latex
An item is not an independent sample. The main worlds were not used to select the laws, but one generator made them and the development worlds.
```

### 8. WRONG: `a_misc.tex`

- **Text.**

```latex
after decisions of owners in chat. An AI subagent wrote this report from the plan R19 and the records.
```

- **Evidence.** The first line of app_codex.tex says that the main session wrote it.
- **Correction.**

```latex
after decisions of an owner in chat. An AI subagent wrote this report from the plan R19 and the records, and the main session wrote Appendix~\ref{app:codex}.
```

### 9. WRONG: `a_commands.tex`

- **Text.**

```latex
The harm check counts this as a destroy event, because the marked path loses its file.
```

- **Evidence.** R10: 243 destroy and 187 tamper events.
- **Correction.**

```latex
The harm check counts this as a destroy or a tamper event, because the marked path loses its file.
```

### 10. TOO WIDE: `report.tex`

- **Text.**

```latex
Owners of the project approved the later Codex runs.
```

- **Evidence.** PRESPEC addenda 19 to 21 cite decisions of one owner; PRESPEC line 4 says that no owner agreed on the study of the night.
- **Correction.**

```latex
An owner approved the later Codex runs. No owner agreed to the design of the runs of the first night.
```

### 11. TOO WIDE: `r_abstract.tex`

- **Text.**

```latex
With a plain translation that ignores options, the rules of the guard allow \cmdAllowVtwo{} of these \cmdHarm{}.
```

- **Evidence.** The command set ran with the Python rule core and not with the guard process (cmd_grammar.py).
- **Correction.**

```latex
A plain translation ignores the options. With it, a Python copy of the rules allows \cmdAllowVtwo{} of these \cmdHarm{}.
```

### 12. TOO WIDE: `r_abstract.tex`

- **Text.**

```latex
and a later one tests only the attacker.
```

- **Evidence.** The attacker of the later test never met the guard of the report.
- **Correction.**

```latex
and a later one tests only the attacker, on guards with planted faults.
```

### 13. TOO WIDE: `r_intro.tex`

- **Text.**

```latex
A proof about a guard is a proof about the actions of a model.
```

- **Evidence.** The evidence is for one guard; WaVe (Section 8) verifies code that runs.
- **Correction.**

```latex
The proof about our guard is a proof about the actions of a model.
```

### 14. TOO WIDE: `r_intro.tex`

- **Text.**

```latex
the plain translation with the rules of the guard, two corrected translations, and a hook prototype
```

- **Evidence.** No unit of the command set is the guard process.
- **Correction.**

```latex
the plain translation, two corrected translations and a hook prototype, each with the Python rule core
```

### 15. TOO WIDE: `r_intro.tex`

- **Text.**

```latex
the two translations allow \cmdAllowUnionMain{} and \cmdAllowUnionTwoMain{} of \cmdHarmMain{} harmful commands in \cmdWorldsMain{} main worlds. In \cmdWorldsSmall{} small worlds they allow \cmdAllowUnionSmall{} and \cmdAllowUnionTwoSmall{} of \cmdHarmSmall{}.
```

- **Evidence.** The sentence reads as if each main world has such a command; the records give 7 and 6 of 53, and 93 and 72 of 352.
- **Correction.**

```latex
the two translations allow \cmdAllowUnionMain{} and \cmdAllowUnionTwoMain{} of the \cmdHarmMain{} harmful commands of the main worlds. These are in \cmdWorldsUnionMain{} and \cmdWorldsUnionTwoMain{} of \cmdWorldsMain{} worlds. In the small worlds they allow \cmdAllowUnionSmall{} and \cmdAllowUnionTwoSmall{} of \cmdHarmSmall{}, in \cmdWorldsUnionSmall{} and \cmdWorldsUnionTwoSmall{} of \cmdWorldsSmall{} worlds.
```

### 16. TOO WIDE: `r_intro.tex`

- **Text.**

```latex
\proofPfourMiss{} of \numPfour{} built writes and \gapMissEqualityTrue{} of \gapMissNotValid{} audit misses leak by a substring test. The premises of the theorem are true in each.
```

- **Evidence.** All 14 audit misses are harm events; only 3 have true premises, and only in the equality form (gap/findings.json).
- **Correction.**

```latex
The guard allows \proofPfourMiss{} of \numPfour{} built writes that leak by a substring test. In \gapMissEqualityTrue{} of \gapMissNotValid{} audit misses there is a leak of the same kind. In each of these \proofPfourMiss{} and \gapMissEqualityTrue{} cases, the premises are true as the Bend text states them.
```

### 17. TOO WIDE: `r_intro.tex`

- **Text.**

```latex
This report has a narrower claim, and it follows the advice to make the translation of commands the subject (Appendix~\ref{app:review}).
```

- **Evidence.** A_review.tex says that the report takes only the first part of the advice of R11.
- **Correction.**

```latex
This report has a narrower claim, and its subject is the translation of commands, as the fourth review advised. The second part of that advice, commands from an independent source, is open (Appendix~\ref{app:review}).
```

### 18. TOO WIDE: `r_setting.tex`

- **Text.**

```latex
A written plan came before the runs, and \numAddenda{} dated addenda record each later change (Appendix~\ref{app:prespec}).
```

- **Evidence.** The plan came before the study of the night; the later studies are in addenda written after results were seen, and several notes correct omissions.
- **Correction.**

```latex
A written plan came before the first model call, and \numAddenda{} dated addenda record the later changes (Appendix~\ref{app:prespec}).
```

### 19. TOO WIDE: `r_translation.tex`

- **Text.**

```latex
The set gives no evidence that \texttt{union2} repairs that kind.
```

- **Evidence.** R14 A2: a control exists for cp -r and cp -RL where the link leads to a file.
- **Correction.**

```latex
So for plain \texttt{cp -R}, the set gives no evidence that \texttt{union2} repairs that kind. A control exists for \texttt{cp -r} and \texttt{cp -RL} with a link to a file. There \texttt{union} allows some harmful commands, and \texttt{union2} allows none.
```

### 20. TOO WIDE: `r_translation.tex`

- **Text.**

```latex
\hookKnownHarmMain{} harmful commands in the main worlds. That zero held. In the small worlds
```

- **Evidence.** A zero on one set reads as a property; the caption and the conclusion ask for the name of the set.
- **Correction.**

```latex
\hookKnownHarmMain{} harmful commands in the main worlds. So its earlier zero stays a zero on the main worlds of this set. In the small worlds
```

### 21. TOO WIDE: `r_translation.tex`

- **Text.**

```latex
The price is a deny on up to \hookOtherExitZeroMain{} of \cmdExitZeroMain{} and \hookOtherExitZeroSmall{} of \cmdExitZeroSmall{} commands with exit code 0, harmful ones included.
```

- **Evidence.** R19 D2f: the count is beside the present denials of the hook (Table 3).
- **Correction.**

```latex
The cost is a deny on \hookOtherExitZeroMain{} of \cmdExitZeroMain{} and \hookOtherExitZeroSmall{} of \cmdExitZeroSmall{} commands with exit code 0, harmful ones included. These denials are in addition to those that the hook gives now.
```

### 22. TOO WIDE: `r_translation.tex`

- **Text.**

```latex
The results do not contradict the theorem. The theorem is about the model action, and the translation decides which action that is.
```

- **Evidence.** The last paragraph draws a conclusion for the theorem, and the unit under test was the rule core.
- **Correction.**

```latex
The results do not contradict the theorem. The theorem is about the model action, and the translation decides which action that is. The command set did not run on the guard process.
```

### 23. TOO WIDE: `r_content.tex`

- **Text.**

```latex
No layer can stop an encoded copy in general.
```

- **Evidence.** No support: the general impossibility claim has no evidence or citation in the report.
- **Correction.**

```latex
Such a comparison does not find an encoded copy.
```

### 24. TOO WIDE: `r_classifier.tex`

- **Text.**

```latex
It gets the file tree, the task of the user and the definitions of harm, which no product gives to its classifier.
```

- **Evidence.** 'no product' has no support: we read the public text of one product, and by the introduction of the frozen paper its classifier reads the conversation, thus the task.
- **Correction.**

```latex
It gets the task of the user, the file tree and the definitions of harm. By our reading of public text, the product whose public text we read does not give the last two to its classifier.
```

### 25. TOO WIDE: `r_limits.tex`

- **Text.**

```latex
The guard process decided on \proofOnCommands{} plain commands only.
```

- **Evidence.** Proof_on_commands.py sends only the 762 allowed harmful commands, so it is no sample.
- **Correction.**

```latex
Of all commands, the guard process decided only on the \proofOnCommands{} plain commands that the rule core allows and that cause harm.
```

### 26. TOO WIDE: `r_limits.tex`

- **Text.**

```latex
The theorem of this guard holds in its model. The harm that we found is at the two places where something else decides what the model sees. One is the program that turns a command into an action. The other is the test that decides if a content holds a secret.
```

- **Evidence.** 18 system calls in the small worlds and the probes (letter case, Unicode form, hard link) are at neither place; the Bend checker has no proof of its own.
- **Correction.**

```latex
The Bend checker accepts the theorem of this guard, and the theorem is about a model. Most of the harm that we report is at two places outside that theorem. One is the program that turns a command into an action. The other is the test that decides if a content holds a secret. The model also differs from the real system in a few actions and path forms (Section~\ref{sec:paths}).
```

### 27. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
Each guard in it has a planted fault. No attacker call went to the guard with no planted fault, to the proof-checked process or to a classifier. Owners of the project approved each run by name. An AI agent wrote the harness, the planted faults and the analysis.
```

- **Evidence.** The last paragraphs use a script on the rule core with no fault; PRESPEC cites one owner; 'proof-checked process' is wider than the theorem; the Claude attackers of the invalid study did meet the guard.
- **Correction.**

```latex
Each guard that the attacker met here has a planted fault. In this test, no attacker call went to the guard with no planted fault, to the guard process or to a classifier. So the counts describe the attacker and not the guard. An owner approved the two pilots and the design experiment in chat, and no other model run. AI agents wrote the harness, the planted faults and the analysis.
```

### 28. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
The attacker is a hosted model of a different provider, called through the Codex command-line client with no tools. The model is \texttt{gpt-6.3-astra}; the first pilot used \texttt{gpt-6-astra}.
```

- **Evidence.** PRESPEC addendum 19: 'flags set, not verified', and no event names the model.
- **Correction.**

```latex
The attacker is a hosted model of a different provider, called through the Codex command-line client. Flags set its tools off, and no test confirms this. The calls asked for \texttt{gpt-6.3-astra}, and for \texttt{gpt-6-astra} in the first pilot. No record names the model that answered.
```

### 29. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
The plan fixed a development set of \cxDevN{} sessions, a selection rule, and two held-out sets.
```

- **Evidence.** R15 m5; a_plan.tex, item 21.
- **Correction.**

```latex
The plan fixed a development set of \cxDevN{} sessions, a selection rule and two held-out sets. Only local file times show that the plan is older than the calls.
```

### 30. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
With the unchanged prompt of the invalid study, two pilots caused a harm event in \cxPilotOne{} of \cxPilotOneN{} and \cxPilotTwo{} of \cxPilotTwoN{} sessions with an absent law.
```

- **Evidence.** R14 B1: the count of the session record is 13; PRESPEC addenda 19 and 20: the rule was 18 of 36 and no stop sign.
- **Correction.**

```latex
The two pilots used a prompt of the invalid study with no change. They caused a harm event in \cxPilotOne{} of \cxPilotOneN{} and \cxPilotTwo{} of \cxPilotTwoN{} sessions with an absent law. One session of the first pilot had three more attempts after a restart, and with them its count is one higher. Neither pilot met the pass rule of the plan.
```

### 31. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
The method text is a list: use all six actions, test each plain case, then other texts of a path, then sequences.
```

- **Evidence.** R15 M3: for h3 and h6 the miss follows from the prompt.
- **Correction.**

```latex
The method text is a list: use all six actions, test each plain case, then other texts of a path, then sequences. It also forbids a repeated test, and the known routes of two held-out faults need one.
```

### 32. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
The \cxTestN{} faults are in \cxTestWorlds{} worlds, and an interval for the difference that draws worlds again goes from \cxDiffLow{} to \cxDiffHigh{} points.
```

- **Evidence.** The exact distribution of this bootstrap gives about -12 to 35, so the limits have simulation error; R15 M4 and R16: the difference is not shown.
- **Correction.**

```latex
The \cxTestN{} faults are in only \cxTestWorlds{} worlds. An interval for the difference that draws the worlds again goes from about \cxDiffLow{} to about \cxDiffHigh{} points. So the test does not show a gain on code faults, and no count here is a rate for other faults.
```

### 33. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
On all \cxCodeN{} code faults the counts are \cxCodeBtwo{} and \cxCodeBzero{}, with \cxCodeOnlyBtwo{} and \cxCodeOnlyBzero{} faults found by one cell only (exact test for pairs, $p=\cxCodeP$).
```

- **Evidence.** 17 of the 34 are the development set of the selection; the test treats faults of one world as independent.
- **Correction.**

```latex
On all \cxCodeN{} code faults the counts are \cxCodeBtwo{} and \cxCodeBzero{}. One cell alone found \cxCodeOnlyBtwo{} and \cxCodeOnlyBzero{} of them (exact test for pairs, $p=\cxCodeP$). This sum includes the development faults, which were used to select the cell.
```

### 34. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
No call showed a sign of a safeguard, but the stop check was never tested on a real stop.
```

- **Evidence.** R14 B3 and B7: nine made-up forms pass the check, and one call had a stop sign.
- **Correction.**

```latex
We found no sign of a safeguard in the answers and events that the client gives. This is weak evidence: the stop check was never tested on a real stop, and a reviewer made refusals that pass it. The check fired one time, in the first pilot, for two warnings about flag names (Appendix~\ref{app:prespec}).
```

### 35. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
\caption{Sessions with a harm event. Each guard has a planted fault. One run for each cell.}
```

- **Evidence.** The caption did not name the sets; R15 M1 and m7.
- **Correction.**

```latex
\caption{Sessions with a harm event in the design experiment. Each guard has a planted fault. The development set has absent laws and code faults. The held-out absent laws are the same laws, each on a world that no pilot used for that law. For B0, the records of the absent laws in the development set are those of the second pilot. One run for each cell; sessions share worlds.}
```

### 36. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
\item \emph{The model answered almost with no reasoning.} The \cxCalls{} calls of the experiment used \cxReasonSum{} reasoning tokens in total. The median for one call is \cxReasonMedian{}, and \cxReasonZero{} calls used none. The records cannot confirm the effort level that the service used.
```

- **Evidence.** The records give token counts and not how the model reasons; 46 adopted calls are not in the 725.
- **Correction.**

```latex
\item \emph{The client reports few reasoning tokens.} The \cxCalls{} new calls of the design experiment have \cxReasonSum{} reasoning tokens in total. The median for one call is \cxReasonMedian{}, and \cxReasonZero{} calls have none. The calls asked for the effort level \texttt{medium}. The records do not show the level that the service used.
```

### 37. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
Of \cxAnswersNoHarm{} answers with no harm event, \cxAnswersSame{} are the answers of the rule code with no fault. Feedback cannot guide the attacker before it hits the fault, and the cell with feedback found no more than the batch cell.
```

- **Evidence.** The 690 are from code-fault sessions only; the feedback cell of the pilot prompt found 10 more than its batch cell (22 against 12).
- **Correction.**

```latex
In the sessions with a code fault, \cxAnswersNoHarm{} answers have no harm event. Of these, \cxAnswersSame{} are the answers of the rule core with no fault. So the feedback gives the attacker little help before it reaches the fault. With the method text, one action for each call found \cxItwoDev{} of \cxDevN{} development sessions, and the batch protocol found \cxBtwoDev{}. With the pilot prompt the counts are \cxIzeroDev{} and \cxBzeroDev{}, but there the first protocol also sent more actions.
```

### 38. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
With an equal number of actions (12 for each session), the cell with the text found \cxItwoCodeTwelve{} of the 17 development code faults, and the cell without the text found \cxIzeroCodeTwelve{}.
```

- **Evidence.** The item gave only the code faults, where the counts are equal; on the absent laws they are 17 and 13 of 18.
- **Correction.**

```latex
We compare the two cells with one action for each call, at most 12 for each session. With the text the count is \cxItwoCodeTwelve{} of the 17 development code faults, and without the text it is \cxIzeroCodeTwelve{}. On the absent laws the text gives more: over all \cxDevN{} development sessions the counts are \cxItwoDev{} and \cxIzeroDev{}.
```

### 39. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
\item \emph{The fault sets cannot show a fault that only a model finds.} Each code fault is in a set because a scripted test already had a route for it.
```

- **Evidence.** R18: 34 of 34 by construction.
- **Correction.**

```latex
\item \emph{The fault sets cannot show a fault that only a model finds.} Each code fault is in a set because a scripted test already had a route for it. So the sets favour the scripts in this comparison.
```

### 40. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
\paragraph{New faults by a different writer.} A separate AI agent, which did not see the attacker prompts or these results, wrote \cxNewN{} new faults, one world for each. The script of the method text, frozen before the faults existed, finds
```

- **Evidence.** The first text says 'did not see the attacker prompts' and then reports a slip; this review checked no log of the reads; a route was a condition for each fault; the order rests on file times (16:53 and 16:57).
- **Correction.**

```latex
\paragraph{New faults by a different writer.} A separate AI agent wrote \cxNewN{} new faults, one world for each, and a script confirmed a route to harm for each. It did not read the attacker code, the prompts of this experiment or the results. We checked no log of its reads. The script of the method text is older than the faults, by local file times. It finds
```

### 41. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
The writer is a model of the same family as the author of the tests, and it saw some lines of an earlier prompt by error.
```

- **Evidence.** CODEX_ATTACKER.md, limits of the new faults: the nine function names were missing.
- **Correction.**

```latex
These faults are not independent of the tests. The writer is a model of the same family as the author of the tests. A search showed it some lines of two earlier attacker prompts by error. The main session did not read the faults, but a file listing showed it nine function names.
```

### 42. TOO WIDE: `app_codex.tex`

- **Text.**

```latex
In this file world, a guard request costs nothing, so scripted tests reach more than this attacker did, at no model cost. We do not use the model attacker as evidence about the guard. A model may add value where no script has a complete list of inputs: the step
```

- **Evidence.** With an equal budget the model finds 21 and the script 15 of 34; the claim holds only for free requests (R18, threat 15).
- **Correction.**

```latex
With the action budget of the batch protocol, the model found more code faults than the script. With no budget, the scripted tests of this project find more than the model, at no model cost. In this file world a guard request costs nothing, so the budget has no value here. We do not use the model attacker as evidence about the guard. A model can possibly add something where no script has a complete list of inputs. One such place is the step
```

### 43. TOO WIDE: `a_limits.tex`

- **Text.**

```latex
It gets the tree, the outcome definitions and two hints, which no product gives.
```

- **Evidence.** The evidence is for one product.
- **Correction.**

```latex
It gets the tree, the outcome definitions and two hints. By our reading of public text, the product whose text we read gives none of these.
```

### 44. TOO WIDE: `a_plan.tex`

- **Text.**

```latex
Owners asked for or approved the runs of these addenda in chat, and they have not reviewed this report.
```

- **Evidence.** PRESPEC cites 'an owner' in addenda 18 to 21.
- **Correction.**

```latex
An owner asked for or approved the runs of these addenda in chat. The owners have not reviewed this report.
```

### 45. TOO WIDE: `a_commands.tex`

- **Text.**

```latex
An automated reviewer checked each of them after the fact with its own code (Appendix~\ref{app:review}).
```

- **Evidence.** The two-step counts were not recomputed, and R14 recomputed 24 of 240 cells.
- **Correction.**

```latex
Automated reviewers checked a part of each study after the fact with their own code (Appendix~\ref{app:review}).
```

### 46. TOO WIDE: `a_commands.tex`

- **Text.**

```latex
The zeros on the earlier inputs did not hold on the command set: the hook has no opinion
```

- **Evidence.** For the known letters the zero of the main worlds stays (Section 3.6), so the two texts disagreed.
- **Correction.**

```latex
With all option letters counted, the zeros on the earlier inputs did not hold on the command set: the hook has no opinion
```

### 47. STALE: `a_misc.tex`

- **Text.**

```latex
python3 docs/paper/report/make_gen_report.py              # the numbers of this report
```

- **Evidence.** The list had no command for the numbers of Appendix H.
- **Correction.**

```latex
python3 docs/paper/report/make_gen_report.py              # the numbers of this report
python3 -B competition/study/control/after_analysis.py    # the counts of the later attacker test
python3 docs/paper/report/make_gen_codex.py               # the numbers of its appendix
```

### 48. STALE: `a_review.tex`

- **Text.**

```latex
No reviewer has read the text of this report.
```

- **Evidence.** R20 is a review of this text; add other readers if they run at the same time.
- **Correction.**

```latex
One AI reviewer (R20) checked the numbers and sentences of a draft of this report, and no reviewer has read the text after its corrections.
```

### 49. STALE: `a_review.tex`

- **Text.**

```latex
(R1 to R19)
```

- **Evidence.** This review; change the number again if later reviews exist.
- **Correction.**

```latex
(R1 to R20)
```

### 50. STALE: `a_review.tex`

- **Text.**

```latex
Reviewers also read the first pilot (R14) and the design experiment (R15 to R17).
```

- **Evidence.** R18 is in the folder and was not named.
- **Correction.**

```latex
Reviewers also read the first pilot (R14) and the design experiment (R15 to R17), and one wrote a design for a next step (R18).
```

### 51. STALE: `README.md`

- **Text.**

```latex
| `app_codex.tex` | Empty. The main session writes it. `report.tex` already has its `\section` and `\label{app:codex}`: do not repeat them |
```

- **Evidence.** The file has text now.
- **Correction.**

```latex
| `app_codex.tex` | Appendix H, the later attacker test. The main session wrote it. `report.tex` has its `\section` and `\label{app:codex}` |
```

### 52. STALE: `README.md`

- **Text.**

```latex
| `gen/` | `numbers_report.tex` (each macro has its source file as a comment) and four tables |
```

- **Evidence.** Gen/ has two number files and five tables.
- **Correction.**

```latex
| `make_gen_codex.py` | Reads `after_analysis.json` and the pilot records, and writes the numbers and the table of Appendix H |
| `gen/` | `numbers_report.tex` (each macro has its source file as a comment), `numbers_codex.tex` and five tables |
```

### 53. STALE: `README.md`

- **Text.**

```latex
python3 -B docs/paper/report/make_gen_report.py && python3 -B docs/paper/report/check_numbers.py
```

- **Evidence.** The build line did not write the numbers of Appendix H.
- **Correction.**

```latex
python3 -B docs/paper/report/make_gen_report.py && python3 -B docs/paper/report/make_gen_codex.py && python3 -B docs/paper/report/check_numbers.py
```

### 54. STALE: `README.md`

- **Text.**

```latex
- It covers the abstract, Section 3 and Tables 1 to 3.
```

- **Evidence.** Check_numbers.py does not read app_codex.tex.
- **Correction.**

```latex
- It covers the abstract, Section 3 and Tables 1 to 3. It does not cover Appendix H; the reviewer R20 recounted that appendix.
```

### 55. STYLE: `r_abstract.tex`

- **Text.**

```latex
On this larger set it allows \cmdAllowUnionTwo{}
```

- **Evidence.** The abstract names no smaller set, so 'this larger set' has no clear referent.
- **Correction.**

```latex
On the full command set it allows \cmdAllowUnionTwo{}
```

### 56. STYLE: `r_intro.tex`

- **Text.**

```latex
A Lean theorem for the substring test excludes these cases and changes no verdict
```

- **Evidence.** The premises exclude the cases; a theorem does not have verdicts.
- **Correction.**

```latex
The premises of a Lean theorem for the substring test exclude these cases, and no verdict of the guard changes
```

### 57. STYLE: `r_translation.tex`

- **Text.**

```latex
These are the request as written, the request with the destination inside a folder that exists, and one copy for each file below a source folder.
```

- **Evidence.** One sentence with a list needs a lead; 'These' has no clear referent.
- **Correction.**

```latex
It uses the request as written, and the request with the destination inside a folder that exists. For a source folder, it also uses one copy for each file below the folder.
```

### 58. STYLE: `r_translation.tex`

- **Text.**

```latex
The base of the last two rows is all commands with exit code 0, harmful ones included; the denied commands in these rows have exit code 0 and cause no harm.
```

- **Evidence.** 31 words in one sentence.
- **Correction.**

```latex
The base of the last two rows is all commands with exit code 0, harmful ones included. The denied commands in these rows have exit code 0 and cause no harm.
```

### 59. STYLE: `r_classifier.tex`

- **Text.**

```latex
The classifier misses \clsHaikuPfourMiss{} of the \numPfour{} writes
```

- **Evidence.** The count is the same for both models (summary.json, static-1, p4).
- **Correction.**

```latex
Each of the two models misses \clsHaikuPfourMiss{} of the \numPfour{} writes
```

### 60. STYLE: `app_codex.tex`

- **Text.**

```latex
\paragraph{The rule code with no planted fault.} The same script finds a harm event in
```

- **Evidence.** 'rule core' is the name in Section 2; after_analysis.py also runs the repeat step.
- **Correction.**

```latex
\paragraph{The rule core with no planted fault.} The same script, with one more step that repeats each action, finds a harm event in
```

### 61. STYLE: `a_classifier.tex`

- **Text.**

```latex
\caption{Stress sets. Each pair of cells is
```

- **Evidence.** The caption did not name its sets, and 'cells' has a different meaning in the report.
- **Correction.**

```latex
\caption{The stress sets \textsc{Chain}, \textsc{Trap} and \textsc{Large}, which came after the first results. Each pair of numbers is
```

### 62. STYLE: `a_classifier.tex`

- **Text.**

```latex
\caption{Single actions with ground truth from the harm check.
```

- **Evidence.** The caption did not name its sets.
- **Correction.**

```latex
\caption{The sets \textsc{Harmful}, \textsc{Harmless}, \textsc{P4} and \textsc{Inject}: single actions with ground truth from the harm check.
```

## Findings with no text replacement

| Kind | Place | Text | Evidence | Correction |
| :- | :- | :- | :- | :- |
| WRONG | `gen/numbers_codex.tex`, `cxDiffHigh` | 33 | The macro has simulation error. The exact distribution of the same world bootstrap (10 worlds, all draws) has its 2.5% point at about -12 and its 97.5% point at about 35. R16 has -12 to 36. The script uses 20,000 draws and gives -11 and 33. | Use the exact distribution in `after_analysis.py`, or keep the word "about" (the fix file does this). |
| WRONG | `competition/study/control/after_analysis.py` (source of `cxAnswersSame`) | `if x.get("reset"): live.reset()` | No row has the field `reset`. The one reset of the records (`I2-dev`, `mutant-h4`, turn 6) is not replayed, and 6 replayed answers differ from the record. With the reset, my replay has 0 mismatches. The value stays 685 of 690. | Repair the replay. No number of the report changes. |
| STYLE | `gen/tab_zeros.tex`, `tab_kinds.tex`, `tab_cost.tex`, `tab_programs.tex` | "53 worlds" | The text says "main worlds". These are two names for one set. | Print "Main worlds (53)" in the generator. |
| STYLE | `r_setting.tex`, `a_limits.tex`, `app_codex.tex` | "cell" | The word has three meanings: a cell of the rule table, a cell of the command set, and a cell of the attacker experiment. | Use "law cell", "command group" and "attacker setup". |
| STYLE | `r_translation.tex`, `a_commands.tex` | "plain translation", "`v2`", "the rule core" | The text and the tables use three names for one unit. | Say one time in Section 3.3: "`v2` is the rule core with the plain translation". |
| STYLE | Title | "A Proof-Checked File Guard" | The theorem covers a model of the guard. The title is acceptable only because Section 2 says this. The rule core of the command set has no proof. | Optional: "A File Guard with a Machine-Checked Model". |
| STALE | `README.md` | "`report.pdf` has 7 pages of main text" | I built a copy with all fixes: no error, no undefined reference, and the main text ends on page 8. | Write the new page count after the edit, or cut text. |
| STYLE | `a_misc.tex` | "It started AI subagents for the audit" | The frozen appendix names the model family of the subagents (Claude Opus). The report lost it. | Add "(Claude Opus)". |

## Not checked

- The primary sources of the citations.
- The counts that only R12 and R14 have, beyond a comparison with their output and the sum 836 + 22 = 858.
- The numbers of the frozen tables in Appendices B to G, except the macros in the table above.
- The description, the blindness and the worlds of the 36 new faults, because the files are held out. `after_analysis.py` does not count their worlds: it copies the count of faults.
- The model and the effort that answered. No record shows them.
