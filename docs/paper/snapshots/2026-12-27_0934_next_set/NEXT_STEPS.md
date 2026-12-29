# Next steps after the run on the guard process

Written on 2026-12-27 by the main session (an AI agent). It replaces the version of 2026-12-26; the part about runs with a model is kept from that version. The owners have not reviewed it. It is a proposal. No step in it is approved, and no step with a model call starts without a decision of an owner by name.

Sources: `competition/study/integration/guardproc/RESULTS.md` (sections 1 to 9), `competition/lean_model_strict/RESULTS.md`, and the reader reports `docs/paper/review/R21_guardproc.md` (recount), `R22_claims.md`, `R23_referee.md`, `R24_next_steps.md`, `R25_probes_recount.md`, `R26_factorial_recount.md`, `R27_gate_reader.md`, `R28_after_gate.md`, `R29_class_recount.md`. The related work scan is `N1_related_work_scan.md`. The technical report `docs/paper/report/report.pdf` has the same numbers.

## The state in nine facts

1. **The guard process (the compiled Bend program behind its adapter) gives the verdicts of the Python rule core on each request that we sent.** 666,824 requests of the command set, 77,700 of the 12 new worlds and 73,365 probe requests: 0 differences. After the adapter, the Bend program got 100,851 different inputs for the 666,824.
2. **The count of allowed harmful commands, by layer** (405 worlds, 267,753 harmful commands; 12 new worlds, 24,299):

   | Unit | Verdicts from | 405 worlds | 12 new worlds |
   | :- | :- | -: | -: |
   | Plain translation (a control) | guard process | 116,230 | 11,344 |
   | Plain translation | changed core | 69,110 | 6,396 |
   | Each request of a fixed list of forms | guard process | 61,092 | 4,959 |
   | Each request form, with probe requests | guard process | 1,313 | 293 |
   | `union2`: each request form | changed core | 1,313 | 293 |

3. **For an action of the correct form, the changed core differs from the rule core in one rule. In the Lean port it changes no outcome.** It also gives cells to an action that fails in the model, and it denies such an action only if one of these cells is one of the 18 deny cells. In the AI-written Lean port, Lean accepts proofs that it denies each action that the rule core denies, that each other action that it denies fails, and that a run with either core gives the same outcome. The verdicts differ. So a proof for it adds no statement about harm in the model, and no proof supports the step from 61,092 to 1,313. A test, and no proof, links the Lean text to the Python text. One AI reader (R27) read the Lean statements and not the proofs.
4. **On this set, probe requests to the guard process give the same count as the changed core. Outside the set they do not.** A unit that asks more requests for the paths of a copy or a move (probe requests) denies each command that `union2` denies and 3,522 more, none of them harmful. Its count is the stored count of `union2`, 1,313, because in the small worlds only the 3,522 commands ran again. A full run on the 53 main worlds and the 12 new worlds gave equal counts. It has 43,766 false blocks against 42,326. It still uses the Python path resolver to choose its requests. The author made this unit after the results, on the same worlds. A reviewer (R25) then built requests that the changed core denies and the probe unit allows, in five classes: a marked folder, a marked path with no node, the root of the tree, a folder at the free name of the probe, and a request with one path. One of them is a real command in our worlds: `rm -r` on the root of the tree is harmful in 305 of 417 worlds, and the changed core denies it in the 305. The reviewer got an allow from a live guard process for the delete of the root in each world.
5. **What is still open is in the choice of the requests and in the path resolution.** The 1,313 are three kinds, and each needs a link to a folder. Outside the grammar, stored rows of the gate study show more: `union2` allows 921 of 10,305 harmful commands, and 772 of them have a name with a changed letter case. That is a difference of path resolution between the model and the system, and not an absent request form.
6. **Neither part of `union2` gives its result alone.** Of the 116,230 harmful commands that the plain translation allows (405 worlds), 52,284 get a deny only from the two parts together. Only the forms deny 15,513, only the changed core denies 7,495, each single part denies 39,625, and 1,313 pass. On the 12 new worlds the five counts are 4,378, 1,725, 288, 4,660 and 293 of 11,344. So the result of `union2` does not come from the request forms alone, and not from the changed core alone.
7. **Nearly each harmful command that passes has a model action that fails, and so do most allowed commands.** A failed action changes nothing in the model, so the theorem says nothing about it. Of the 116,230 harmful commands that the plain translation allows (405 worlds), 115,445 (99.3%) have a failed model action, and 785 have none (624 `mv`, 161 `rm -r`). On the 12 new worlds: 11,252 of 11,344. The base: the plain translation allows 2,319,669 commands, and 1,663,727 of them (71.7%) have a failed model action. The harmful share is 6.9% with a failed action and 0.12% with none. For the 655,942 commands that the plain translation allows with no failed action, the model tree is the real tree in 311,404, and 0 of those are harmful. That zero follows from the theorem if the harm check reads only the tree, so it is a check of the chain and not a new result. This run had a plan before the run (Amendment 2 of `PLAN_FACTORIAL.md`); the base is an analysis after the run (`vacuity_base.py`). The same author wrote it, and no reviewer counted it again.
8. **A next set, frozen before a change of the translation, gives the count for letter case, a miss that was known from the gate rows (fact 5).** 1,698,252 commands in the 417 worlds (`competition/study/integration/nextset/RESULTS.md`). The guard process and the rule core give the same verdict for each of 1,084,693 requests. In the 405 worlds, `union2` allows 56,786 of 281,624 harmful commands, and 56,464 of them have a name in upper-case letters. Four changes of the path text that keep its place change no verdict and no harm count (0 of 737,547 commands). With the root as the source, the forms with the rule core allow each of 3,085 harmful commands, and the probe unit allows 296. Of the 30 predictions with a count in the plan, 15 failed: 14 of the 20 for upper-case names (the units deny a part of these commands, also the plain translation for an upper-case destination), and 1 for the root (the forms do not deny a recursive copy of the root). The run does not give the cause.
9. **The limits did not change.** One author wrote the commands, the units and the harm check. One system. No person checked a number or a statement.

## What this changes in the plan

- Items 3 and 4 of the earlier list are done (the two baselines, and each request to the guard process).
- A Bend text and a Bend proof for the changed core have a narrow value. Fact 3 says that the theorem would say nothing new about harm in the model. The value would be only that the program that decides comes from a checked source, in place of a Python copy. Fact 4 says that probes are not a general replacement.
- Neither repair contains the other. On the 744,524 stored requests the probe unit denies 11,792 requests that the changed core allows (each is a move of a path to the same place). In a random search of the reviewer R25 with no limit on the worlds, the changed core denies 59,753 of 500,000 requests that the probe unit allows, and the probe unit denies 9,082 that the changed core allows.
- Both repairs act on one cause: a model action that fails where the command does not. Neither acts on the second cause: a path that the model and the system resolve to different places. A name with a changed letter case passes `union2` (772 allowed harmful commands in the stored gate rows). No run gave these rows to the probe unit.
- The main uncertainty is now the source of the commands, and after that the missing review by a person. More runs on the same grammar and the same worlds move numbers and change no decision.

## Decisions for the owners

| # | Question | Options, and what each leads to | Advice of the agent |
| -: | :- | :- | :- |
| 1 | Does a person review the work before any version leaves the project? | (a) One owner reads the Bend statement `NoNewHarm` with its premises, the 67 lines of `competition/lean_model_strict/LawsStrict.lean` with the model files that they use (`Model/Strict.lean` and three more), and Table 4 of the report against `RESULTS.md`, and runs one sample of commands. About 3 to 5 hours (estimate). (b) No review: the report keeps "no human has checked it" and stays internal. | (a) |
| 2 | What is the aim: a report about a limit, or a hook that people use? | Report: stop the corrections, do the review, release the report with the layers table. Hook: a third correction with a next set that is frozen before the change, the cost on commands of real use, and a second system. | Report first. The evidence supports a statement about a limit. It does not support a product. |
| 3 | Which design for the part with no proof? | (a) Probes: each verdict from the guard process, but weaker than the changed core for a marked folder, a marked path with no node and the root. (b) Changed core in Python, as `union2` has it now: it denies the classes of R25 that the probe requests allow, and it is one more program in the trust base. (c) A Bend text of the changed core, with the proof that it denies each action that the rule core denies: days of work and a new binary; the Lean port has such a proof in Lean. | A report gives both units and needs no choice. For a hook: (b) or (c), and not (a) alone. |
| 4 | May the agent get commands from an independent source? | (a) Read local session logs of a coding agent and keep only the shapes of `cp`, `mv`, `rm` and `cat` commands. This reads private logs, so it needs a permission by name. (b) One public data set of agent commands: one download, which also needs a permission. (c) Neither: the limit "the commands are our own" stays. | (a) or (b). This is the only cheap step on the main uncertainty. |
| 5 | Does the agent commit the records and plans of 2026-12-26 and 2026-12-27? | Yes: the order of plan and run gets evidence that is better than file times. The four paths of the new faults (`competition/study/power/mutants_new.py`, `MUTANTS_NEW.md`, `new_work/`, `records_new/`) must stay out of a public push. No: the records exist on one computer only. | Yes, as a local commit. A push is a second decision. |
| 6 | Does the project get a Linux system? | Yes: the command set runs with the GNU programs (about 2 hours of run time, and 4 to 8 agent hours for the port to the GNU options, estimate of R24). No: the report keeps "one system". | Only if the aim is a hook. |
| 7 | Is the number of model calls zero for now? | Yes: no Codex call and no Claude attacker call. No: the owners name the run and the largest number of calls. | Yes. No planned step needs a model. |
| 8 | Does the main text keep Sections 5, 6 and 7 (the tests, the classifier, the attacker study)? | Keep: the report stays a record of all parts. Move to the appendices, as the referee review R23 advised: the main text has one claim. | Move, if the aim is a report about the translation. The agent did not do it, because it removes text of the owners' earlier plan. |
| 9 | Do the owners agree on the text of the laws and of `NoNewHarm`? | The co-owner has not agreed to a law text. Each result here is for the text as it is. | The owners decide. The agent has no advice. |
| 10 | How does the stop rule apply to the held attack sequences and audit cases? | Run them on the guard or the classifier, or keep them held. | Keep them held until the owners decide. |
| 11 | Is a command on the root of the tree in the scope of the report? | Yes: the report states the misses on the root. No: the report states the limit. The next set has the root as a path: with the root as the source, 3,085 commands are harmful in the 405 worlds, the forms with the rule core allow each one, the probe unit allows 296 (`rm -r`), and `union2` allows 0. | Yes. The counts are in the report now, in the appendix on the guard process. |
| 12 | What happens to the incomplete text in pull request 3, and which branch gets a local commit of the new records? | The last section of this file lists the incomplete text. The branch now is `codex-pilot`, the branch of that pull request. | A new branch from `codex-pilot` for the records. The agent does not change the pull request without an instruction. |

## Work with no model call, in order of value

| # | Work | What it decides | Cost (estimate) | State |
| -: | :- | :- | :- | :- |
| 1 | The review by a person (decision 1) | Whether any version leaves the project | 3 to 5 hours of a person | Open. Needs an owner. |
| 2 | Commands from an independent source (decision 4): count the shapes, then run the units on the shapes that the grammar does not have | Whether the counts say anything about real use; which forms a next set must have | 2 to 4 agent hours | Open. Needs a permission. |
| 3 | A local commit of the records (decision 5) | The order of each plan and its run | Minutes | Open. Needs an instruction. |
| 4 | A next set that is frozen before a change of the translation | A correction can then be tested on a set that is frozen before the correction | Done: 1,698,252 commands, 73 minutes of run time | **Done on 2026-12-27** (`competition/study/integration/nextset/`, `PLAN.md`, `FREEZE.txt`, `RESULTS.md`). It has letter case, a `.` part, a second slash, a path through a folder or a link and back, and the root as a path. `union2` allows 56,786 of 281,624 harmful commands in the 405 worlds, and 56,464 of them have a name in upper-case letters. Not in the set, with the reason in the plan: `--` and the position of an option word, worlds with a marked folder, a marked path with no node, two folders of the same name, sequences. The same author wrote it, and no reviewer counted it again. |
| 5 | A third correction of the choice of the requests, for the three kinds with a link to a folder, for letter case and for the root, tested on the set of item 4 | Whether a unit has a zero on a set that was frozen before the correction | 2 to 4 agent hours | Open. The set of item 4 now exists, and it must not change. The correction for letter case needs a decision: the model can ignore the case, or the translation can deny a name that differs from a node only in case. Needs decision 2. |
| 6 | The split of the harmful commands by harm kind (leak, destroy, tamper) and by different operation | A reader asked how many of the 267,753 are one operation with a different path text | One more run of the command set, about 2 hours | Open |
| 7 | Sequences of two commands. The gate rows have one case: `cp -Rl` makes hard links, and a second command of the grammar then destroys a protected file | Whether a unit that decides one command at a time has a gap of its own | 3 to 5 agent hours | Open |
| 8 | Linux (decision 6) | One system only so far | 2 hours of run time, and a machine | Open |
| 9 | Add `..`, a `/` at the end and names that start with a different name to the alphabet of the exhaustive search of the model | 2 of the 4 new planted faults that no test finds are of the path class | 1 to 2 agent hours | Open (from the earlier list) |
| 10 | Repair the stop check of the Codex client and test it on a made-up refusal event | The check was never tested on a real stop | 1 agent hour | Open (from the earlier list). Only before a later model run. |

Done since the earlier list: the two baselines; each request to the guard process; the changed core on the plain request; the Lean statements for the changed core; the probe unit and its limit; a base for the rate of false blocks; a recount of the first run (R21), of the probe unit (R25) and of the run of the changed core on the plain request (R26) by AI reviewers; two reads of the corrected text (R27, R28); a full recount of the split of the two parts (R29); a scan of related work (N1); the next set, frozen before a change of the translation (item 4); the split of the harmful commands by a failed model action, with the comparison of the model tree and the real tree.

## Things not to do

- Do not write a Bend text or a Bend proof of the changed core before the owners decide the aim (decisions 2 and 3).
- Do not present the probe unit as a replacement of the changed core. It has the same count on one set, and a reviewer built requests where it is weaker.
- Do not correct `union2` and then run it on the command set or the 12 new worlds. Both sets are known to the author, so a zero there is known before the run.
- Do not make more worlds with the same generator. They are not independent of the grammar.
- Do not add a longer deny list before decision 4. Its cost on commands of real use is not known, and its zero is from after the results.
- Do not run a model attacker on the rule code, and do not let a model write test commands before a corrected translation and a gate that counts behaviours (see the next section).

## How to increase the novelty (reasoning of 2026-12-27)

An AI agent wrote this section. An owner asked for it. The related work scan is `docs/paper/review/N1_related_work_scan.md` (about 43 searches, not systematic).
The agent opened the pages of the four closest papers. For the other papers it has only the scan.

### What the closest work already has

- **Tether** (arXiv 2611.25599, November 2026). A policy engine in Lean 4 over abstract actions. The paper says that its guarantees hold "modulo" the map from system calls to abstract actions, and it tests that map with a fuzzer. It has no count by layer and no formal text of `cp`, `mv` or `rm`.
- **ParseGap** (arXiv 2611.29546, November 2026). It runs each command through the checker of a coding agent and through real Bash, and it counts the differences by boundary, with a base. No checker under test has a machine-checked theorem. Its own gate has a proof on paper for a set of read programs.
- **Containment Verification** (arXiv 2605.09045). A refinement proof in Dafny. It assumes that each effect goes through the interface of the model.
- **CoLiS** (TACAS 2020). Formal texts of many Unix commands. In the 2020 paper, path resolution has no symbolic links. The agent did not read the 2021 thesis and the 2022 journal paper.

So this statement is not new at the end of 2026: "a proved guard has a gap at the step from a command to a model action".
Three things are open in what the agent read: a count of that gap by layer with a base, a statement of where a theorem of this kind says nothing, and a machine-checked proof that closes the gap for some commands.

### The directions, in order

The agent ranked each direction by three tests. A machine can check it with no person. It needs no model call and no second system. The closest work does not have it.

| # | Direction | What is new | What the records already show | Cost (estimate) | Largest risk |
| -: | :- | :- | :- | :- | :- |
| 1 | **The region where the theorem says nothing.** A failed action changes nothing in the model, so the theorem is true there with no content. Count the harmful commands that pass by "the model action fails" and "the model action works". | A number for the empty region of a proved guard, and an exact case split of each pass: the action fails, the paths lead to different places, or the action works with a different effect. | Each of the 93,852 requests that only the changed core denies is a failed action (0 exceptions). In the Lean port, `OnlyFailedMore` and `SameOutcome` have a proof. A run of 2026-12-27 gives the count (`competition/study/integration/guardproc/RESULTS.md`, section 9.6): of the 116,230 harmful commands that the plain translation allows, 115,445 (99.3%) have a failed model action. Of the 61,092 that pass the fixed list of forms, 59,572 have only forms that fail in the model. For 311,404 commands the model tree is the real tree after the command, and 0 of them are harmful. | The run is done. A general lemma in Lean: 2 to 4 agent hours. | A reader can call the lemma obvious. The value is the count and the case split, and the wording must say so. |
| 2 | **A lift of the theorem for some commands.** Write the effect of `rm`, `mv` to a new name and `cp` of a file in Lean, as steps of the model. Prove that a stated translation gives, for each harm event of the command, a request that works in the model and has that event. Test the Lean text of the commands against real runs. | Tether tests this contract and Containment Verification assumes it. No paper that the agent read proves it for `cp`, `mv` or `rm` with links. | As system calls, the rule core allows 0 of 3,725 harmful actions in the main worlds, and 18 of 10,410 in the small worlds. The 18 have one cause: a rename of a folder onto an empty folder, which fails in the model. So the model is near to the system at that level. | 1 to 2 nights of agent work in Lean. A person must read the statements. | It is a theorem about one more model. The answer is the test against real runs and a list of what stays in the trust base. Read the later CoLiS papers before a claim. |
| 3 | **A translation with only proved verdicts.** Expand a command into steps that work in the model (the destination inside a folder, one copy for each file), and ask the guard process for each step on the tree after the earlier steps. No changed core. | A design that follows from 1 and 2: the unit meets the condition by construction for the commands of direction 2. | The four largest reasons for a failed action are type differences that an expansion removes: a move into a folder that exists (32,328 requests), a destination inside the source (32,868), a copy of a folder (14,481), a copy into a folder (9,171). The next set (`competition/study/integration/nextset/`) is frozen before this change. | 3 to 5 agent hours, and one run. | The model has no action that makes a folder. This is a third correction, so it needs decision 2. |
| 4 | **The same rules at two levels.** One table: the same worlds and the same rule core, as system calls and as commands. | Other work has guards at the system-call level. Only "the same proved rules at both levels" is open. | The records exist (`competition/study/integration/RESULTS.md`, part A): 0 and 18 harmful actions pass as system calls. As commands with no option, 762 and 906 pass. | 1 agent hour. No run. | Small. It supports direction 2 and is not a claim alone. |
| 5 | **The count by layer, made harder to attack.** Give the layers for each program and each cause, and show that the order of the layers does not depend on the weights of the grammar. | New in this setting, and already done in part. | By program, `cp -R` has 85,522 of the 116,230 passes of the plain translation, and `mv` has 722 of the 1,313 that pass `union2`. The forms alone are better than the changed core alone in 93 of 150 cells, and worse in 19. | 1 to 2 agent hours. No run. | "The percent describes your generator." Only commands from an independent source answer that (decision 4). |

What the two runs of 2026-12-27 add to this ranking:

- Direction 1 now has its numbers: the passes are nearly all in the region where the theorem has no content. For the plain translation: 115,445 with a failed action, 785 with no failed action and different trees, 0 with equal trees. The number needs its base in the same sentence: 71.7% of all allowed commands also have a failed action. The stronger form is the harmful share, 6.9% with a failed action and 0.12% with none.
- The zero for equal trees (0 of 311,404) is a check of the chain from the theorem to the run. It follows from the theorem if the harm check reads only the tree, so it is not a claim of its own. Direction 2 would give a statement before the run, for the commands where a proof of equal trees is possible.
- The 785 show where a lift must look: they are `mv` commands (624) and `rm -r` commands (161), and no `cp` command. The 1,313 that pass `union2` are 722 `mv`, 430 `cp -R` and 161 `rm -r` commands. The run does not give the kind of each of the 785, and it does not show that they are a part of the 1,313.
- The next set shows a miss that no direction above has: the model compares names letter by letter, and this file system ignores the case. So the statement of direction 2 needs the name equality of the file system as a parameter. Name collisions from letter case are a known class of fault for copy tools and for version control, so the report must not call the class new. What is open here is only the count for a proved guard. The agent states this from memory and did not open a source for it in this run.
- A design that follows from fact 7 is not usable as it is: deny a command if a model action of it fails. The stored records give its cost. It denies 317,617 of the 637,067 commands with exit code 0 and no harm, where the plain translation denies 17,401. So the model fails for about half of the harmless commands that work, and direction 3 (steps that work in the model) is the way to make the region with content larger.

Not worth more work now: an exhaustive run on small trees as a result of its own (the method is known), the content test of a write (known, keep it as a limit), a longer deny list, and a model attacker.

### One claim for the paper

With directions 1, 2 and 5 the report can make this claim, and each part has a machine check:

"A harm theorem about a model says nothing about a command whose model action fails. In our set, 99.3% of the harmful commands that pass the plain translation are of this kind (115,445 of 116,230), against 71.7% of all commands that it allows. In a Lean port, no property of the outcomes can show a defence there. For a stated set of commands, a translation with no failed action lifts the theorem to the command, and a test on real runs supports the command text."

With no Lean work (directions 1, 4 and 5 only), the claim is smaller: a count of the empty region, by layer, with its case split. The records for this smaller claim exist now.

### Words that the report must not use

- "The first proved guard for coding agents", and "the first formal text of Unix programs". Other work has these.
- "We introduce a condition." The condition is a simulation condition, and Tether has a contract of the same kind.
- "No theorem about the model can show its benefit." Write: "no property of the outcomes in this model".
- A decrease with no base and no count of false blocks.

## Runs with a model, each needs a new decision

| Run | Calls | Credits (estimate) | Decision that it changes | Advice |
| :- | -: | -: | :- | :- |
| T1. A model writes test commands for the translation. Scripts run and score them. Plan: `R18_design.md` section 5.2 | 72, cap 100 | 100 to 200 | Keep a model as a writer of tests, or remove model attackers from the project | **Not now: the gate failed.** If the owners want it later: correct the translation first (item 5), add option words, `--`, `x/../x` and letter case to the grammar, add worlds with two folders of the same name, and measure the gate again by different behaviours. It would be the first time that commands of a model run on a real disk, so an owner must agree to that point by name. |
| E1. One call with `--effort high` and one with `medium` on the same prompt | 2 | below 10 | Whether the effort flag changes the reasoning at all. A fact for the plan of T1 | Not now. No planned run needs the answer. |
| B2 again on the held-out sets, three times | about 170 | about 90 | The variation between runs | No. The question that it answers is closed by the facts above. |
| B2 on the guard with no fault | at most 159 | about 85 | Nothing: a zero adds no evidence to the scripted tests and the proof | No. |
| A new prompt in the arena (repeats allowed, links as operands, each test from the start tree) | about 70 for each cell | about 40 | The count on old faults would go up, by changes that follow from misses that we saw | No. The 36 new faults leave 4 for a model. |

The credits use the rates of the pricing page and the tokens of today: about 0.5 credits for a batch call of B2. A call of T1 has the source text of the translation in its prompt and 30 commands in its answer, so it costs more. The estimate for T1 is not measured.

The gate has its answer, and it is a fail. So the Codex work of the project can end with the result of today, and no call is necessary. One more result of the gate needs no model: on 12 new worlds, `union2` with no change allows 293 of 24,299 harmful commands, in the three known kinds. The known gap of the translation is there again on new worlds.

## What the paper can say

- "With a plain translation, the guard process allows 116,230 of 267,753 harmful commands of a set that we built. With each request of a fixed list of forms, it allows 61,092. With the same forms and a changed copy of the rules, 1,313 pass, in 78 of 405 worlds. On this set, more requests for the paths of a copy or a move give the same 1,313 with no changed copy. Outside the set, each unit denies requests that the other allows." With the limits: the commands, the units and the worlds are our own; the best two units are from after the failures that they repair; one system.
- "The guard process and a Python copy of its rules give the same verdict on each of 817,889 requests." With the limits: these are the requests that our translations make; the Bend program got fewer different inputs; it is a test.
- "In an AI-written Lean port, the changed copy of the rules denies each action that the rules deny, and it changes no outcome in that port. The verdicts differ." With the limits: no Bend text, tests link the port to the guard, no person read the statements.
- "We measured a model attacker on planted faults. Each of these faults was one that our scripted tests also find, so we do not use the attacker as evidence about the guard."
- "Scripted tests with no model find 32 of 36 faults that a separate AI agent wrote." With the limits: the writer is a model of the same family; it read the old faults and the results of the old tests; each fault had to have a short route that a script confirmed; and it saw lines of two earlier prompts by error.
- Not: that the guard is safe. Not: a rate of real use. Not: that the probe unit or `union2` works on a different set of commands. Not: that a model attacker could not break the guard.

## Text in pull request 3 that is now incomplete

Nothing in the pull request is wrong by the records. These parts do not have the later analysis, and they are not pushed:

- `README.md`, section "Results": it gives the pass by the rule of the plan and no conclusion about the use of the attacker.
- `CODEX_ATTACKER.md`: the working copy has the new section "Analysis after the run". The pull request has the text before it.
- The new files of this session are not in git: `ladder.py`, `ladder_new.py`, `strong_new.py`, `after_analysis.py` and their JSON files, `NEXT_STEPS.md`, `competition/study/power/mutants_new.py` with its check and records, `competition/study/power/run_power_new.py`, all of `docs/paper/` (the report and each review), all of `competition/study/integration/` and `competition/lean_model_strict/`.

Caution for a push: `mutants_new.py`, `MUTANTS_NEW.md`, `new_work/` and `records_new/` describe the new faults. If they become public before a model test on them, a later model can know them.
