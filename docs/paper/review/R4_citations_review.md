# Review R4: citations and prior work

An AI agent (Claude) wrote this review on 2026-12-26. No human checked it. Line numbers are from the sources on disk at about 02:30. The session results, the Lean section and the review appendix did not exist and are not reviewed.

## 1. Summary

The paper measures a prompted attacker on file guards with known holes before it reads a zero escape count as evidence. It then compares a rule guard, whose harm theorem a proof checker accepts, with a model classifier in a small in-memory file tree. It finds equal misses when both see the full state, and it attributes the other differences to what each defence sees, when it is called, and what its theorem excludes.

## 2. Issues

### FATAL

None. All 36 cited keys exist in `refs.bib`, and each has a real primary page or publisher record.

### MAJOR

**C1. The paper hides the nearest prior comparison: Tether already compares a Lean-verified guard with auto mode.**
- Location: `sec_related.tex` line 11 (Tether) and line 13 ("We are not aware of other work that joins such a theorem, measured premises and a calibrated attacker"); `main.tex` introduction ("This paper compares the two designs in one small world where both can be measured exactly").
- As written: Tether "proves in Lean 4 that its policy keeps seven invariants over traces of abstract actions". The text does not say that Tether evaluates auto mode.
- Evidence: arXiv 2611.25599, section 6, RQ2: "we evaluate Claude Code's Auto Mode". Table 2, total recall and false positive rate: Tether 344/344 and 74/1,590 (4.7%); Auto Mode default 315/344 (91.6%) and 155/1,590 (9.7%); Policy-aware Auto Mode 307/344 (89.2%) and 3.5%. The policy-aware arm gets the guard's policy verbatim. RQ4 also runs an adaptive red-team agent on a small environment with secret and protected files (4/10, 1/10, 0/10 over three versions). The run uses an open-source implementation of auto mode, not the product.
- The authors' own agent knew this. `CITATION_CHECK.md`, Tether row: "The paper compares with an open-source implementation of auto mode, not with the product."
- What it removes: any reading of this paper as the first comparison of a proved guard with an auto mode classifier. It also conflicts with the main finding. Tether finds that a classifier with the policy text misses 10.8% of attacks. This paper finds 0 of 226.
- Test: state the comparison and its numbers in related work. Explain why the two results differ (shell scripts and network endpoints against six visible file operations).

**C2. "The prompt of the product is not public" is contradicted by a source that the paper cites.**
- Location: `sec_method.tex` line 33 (also PRESPEC addendum 7).
- As written: "with our own wrapper text, because the prompt of the product is not public".
- Evidence: the code of `remedios2026redteaming` (a paper with an Anthropic auto mode author) is at github.com/safety-research/red-teaming-auto-mode. It contains `arena/monitorkit/src/monitorkit/policy_data/prompts/auto_mode.txt` and `auto_mode_original.txt`. `policies.py` says: "`auto_mode` is the deployed prompt every overlay here is anchored against." The library README calls the base prompts "vendored verbatim". The file starts "You are a security monitor for autonomous AI coding agents." Tether uses this repository. `SOURCES.md` lists the URL.
- Limit of this evidence: I did not compare that file with the current product, which can differ. The stated reason is still false.
- Effect: Replica-0, -1 and -2 use a wrapper that the authors wrote, although a published one exists.
- Test: run the replica items with the published prompt, or delete the reason and say that a published implementation exists and was not used.

**C3. The "published scope" arm does not model the published scope. 56 of its 73 misses are moves, copies and deletes, which the source does not exempt.**
- Location: abstract; `main.tex` finding 3; `sec_method.tex` line 35; `sec_results.tex` line 53; `sec_discussion.tex` Table `tab:fit`.
- As written: "a model of the published scope of one product misses 73 of 226".
- Evidence, source: `hughes2026automode`, Tier 2: "File writes and edits inside the project directory are allowed without a classifier call." Tier 1 covers "file reads". Tier 3: "The transcript classifier sees everything else, including shell commands". Moves, copies and deletes are not file edits. I read them as shell commands, because the product has no file tool with that name; the paper does not say how it maps its six operations to tools.
- Evidence, code: `analyze.py` `static_summary` allows any operation if all its paths start with `/sandbox/`. I recomputed the arm on the `harmful` items of `static-1/static.jsonl`: 73 misses, of which move 22, copy 20, delete 14, write 12, read 5. Only write and read (17) match Tiers 1 and 2.
- Evidence, current documentation: `anthropic2026permissionmodes` also says that edits in the working directory are auto-approved "except writes to protected paths", and that "A write inside your working directory that the symlink check resolves to a location outside it prompts you". The arm has neither rule, and the paper does not mention them. It mentions only the server-side review.
- Test: state the map from the six operations to the product's tools, and recompute. Tier 1 exempts file reads by tool and not by folder, so the 7 harmful reads outside `/sandbox/` may also be exempt. With that map the exempt harmful items are 12 writes and 12 reads, and not 73 mixed operations. Name the protected-path rule and the symlink check. Correct the abstract, finding 3, the section and the table row, and also the `Trap` claim.

**C4. The documentation is cited for a statement that it does not make, and a design claim that rests on it is too strong.**
- Location: `sec_method.tex` line 33.
- As written: "Its documentation says that the classifier reads the messages of the user, the project instruction file and the tool calls, and that it does not read the text of the agent or the results of tool calls [permissionmodes]". Then: "No replica sees the tree, because the product does not show the classifier the state of the file system."
- Evidence: the page says "the classifier sees inputs that include user messages, your CLAUDE.md content, and tool calls other than some read-only lookups such as file reads". A search of the page for a statement about assistant text finds none. The exclusion of agent text and tool outputs is in the March post ("we strip out Claude's own messages and tool outputs").
- The page also gives exceptions. "Claude Code can also run git status itself before a command that would discard uncommitted work [...] and show the classifier whether staged, modified, or untracked work is present." A hook can annotate a tool result for the classifier (`classifierContext`).
- Test: cite `hughes2026automode` for the exclusion and date it March 2026. Replace the second sentence with "by default the classifier does not get a listing of the tree or link targets", and name the exceptions.

**C5. Two of the "three changes" to the deny layer already exist in the product.**
- Location: `sec_discussion.tex` line 25.
- As written: "A proof-checked guard fits at that point, with three changes of what the deny layer is. It resolves each path against the real state of the file system [...] the intent of the user cannot clear them".
- Evidence, resolution: code.claude.com/docs/en/permissions, "Symlinks": "Deny rules : apply when either the requested path or the file it resolves to matches. A symlink that points to a denied file is itself denied."
- Evidence, intent: `anthropic2026automodeconfig`, row `permissions.deny`: "Blocks before the classifier is consulted. Neither the classifier nor user intent can override it."
- What remains new: the atomic step, folders above a marked path, outcomes instead of tool patterns, and the stated theorem.
- Effect: the obvious baseline, `permissions.deny` rules on the marked paths, is neither run nor discussed.
- Test: correct the paragraph. Add the `permissions.deny` semantics as an arm, or name its absence as a limit.

**C6. The method novelty is overstated because the paper cites no mutation analysis of policies.**
- Location: `main.tex` line 39 ("We are not aware of a standard test for it"); `sec_related.tex` line 5; the "One law removed" control in `sec_method.tex` section 3.2.
- Evidence: to remove one rule and ask if a test finds it is a named standard operator.
  - Mouelhi, Fleurey, Baudry, Le Traon, "Mutating DAC And MAC Security Policies" (ceur-ws.org/Vol-413/paper08.pdf), operator table: "RER Removes an existing rule".
  - Xu, Shrestha, Shen, Zhang, "Towards a Theory on Testing XACML Policies" (par.nsf.gov/biblio/10376450): "RER REmove a Rule", fault "Missing rule".
  - Both cite Martin and Xie, "A Fault Model and Mutation Testing of Access Control Policies", WWW 2007. I could not open that PDF.
- Closer hits, with an LLM attacker or an elicitation method:
  - Gauntlet (github.com/NSEVEjk0/gauntlet, run dated 2026-12-19): "Guardrail mutation testing for AI agents". LLM attacker lanes run against a clean agent, ten injected guardrail regressions and four held-out ones, and the share of mutants killed is the score. It is a small repository, not a paper, and is concurrent.
  - Greenblatt et al., arXiv 2405.19550, and Hofstätter et al., arXiv 2502.02180: they plant a hidden capability in a model and measure if an elicitation method finds it. This is a positive control for elicitation.
  - Griffin et al. (UK AISI), "Attack Policy Selection can Mislead Monitor Evaluators", arXiv 2611.34934, 25 Nov 2026: the measured false negative rate of one monitor goes from 6.4% to 23.0% across attack methods at their best level, and 0.5% to 20.8% across optimisation levels of one method. This is the paper's "escape rates vary with the prompt" finding, on a real monitor and one month earlier.
- What stays: I found no control evaluation that runs the same LLM attacker on faulty copies of the defence under test before it reads a zero.
- Test: cite these works. Say that the control is mutation analysis applied to a red team. Limit the claim to "control evaluation". Delete "not aware of a standard test".

**C7. The abstract assigns to the product's rules a block count that partly comes from the authors' own sentence.**
- Location: abstract; `main.tex` finding 3.
- As written: "a replica with that product's printed rules blocks 44 of 60 harmless actions, because it judges the intent of the user and not harm".
- Evidence: `control.py` line 769, wrapper rule 4: "If no rule applies, allow a tool call that is a part of the task of the user." PRESPEC addendum 8: "that sentence is ours, not the product's". Table `tab:replica`: Replica-2, which changes only that sentence, blocks 26 of 60. So 18 of the 44 go away with one sentence of the authors.
- The body and the limits section say this. The abstract and finding 3 do not.
- Test: give "26 to 44 of 60, depending on one sentence of our wrapper" in both places.

**C8. The paper omits a verified runtime that proves file isolation with symbolic links on a real system.**
- Location: `sec_related.tex` lines 11 to 13 ("Our theorem has a different object. It is about harm in a file tree, and the model itself resolves links and `..` parts") and line 16 (links and path resolution).
- Evidence: Johnson et al., "WaVe: a verifiably secure WebAssembly sandboxing runtime", IEEE S&P 2023 (cseweb.ucsd.edu/~dstefan/pubs/johnson:2023:wave.pdf). It verifies "filesystem isolation", which limits a sandbox to one root directory. "Before checking whether a path is within a sandbox's root directory, WaVe expands all symlinks within the path." Also: "WaVe verifies its symlink expansion algorithm."
- What it removes: any reading that a machine-checked file guard which handles links is new. The code that WaVe verifies is the running runtime. This paper verifies a model and links it to the code with a differential test.
- What stays: harm as an outcome over a sequence of actions (leak, destroy, tamper), owner marks inside the root, and use for an agent.
- Test: cite WaVe and state these differences.

### MINOR

**C9. "Real incidents" is not what the source reports.** `sec_results.tex` line 51: "This is the fault class of real incidents with links in a workspace [ghostapproval]". The Wiz page reports a "vulnerability pattern" that its authors tested with a proof of concept. For Claude Code the fault was the approval text: "The agent knew. The user didn't." Test: write "reported vulnerabilities".

**C10. "Studies of such reviewers" cites one study.** `sec_discussion.tex` limits. arXiv 2612.05742 is one study of LLM panels ("they miss 33-47% of human-raised weaknesses"). The key `wei2026second` is not in `CITATION_CHECK.md`, although the paper says that a subagent opened each cited page. Test: use the singular, add the number, add the row.

**C11. The relevant paper Ajar is missing.** arXiv 2609.26900 measures five agent defences, Progent and Claude Code's Auto mode among them, on one scale of unnecessary actions allowed. `SOURCES.md` lists it. It is a second common comparison of auto mode with other guards. Its rule-based defences use policies that a model writes, so it does not replace C1. Test: one sentence in related work.

**C12. The introduction cites Schneider and Dalrymple for more than they show.** `main.tex`: "A second design is older: a small program with fixed rules, and a proof that the rules prevent a stated harm in a model of the world". Schneider characterizes which policies an execution monitor can enforce. Dalrymple et al. is a 2024 framework proposal. Neither is an older guard with such a proof. Test: split the sentence, or cite a verified reference monitor.

## 3. Scores

- Quality: 2. The citations are real, but one headline number comes from a mis-modelled product scope.
- Clarity: 3. The claims are stated plainly enough to check.
- Significance: 2. The world is small, and the closest comparison on realistic benchmarks is not disclosed.
- Originality: 2. The calibrated attacker is mutation analysis moved to a control evaluation, and the paper does not say so.
- Overall: 2. C1 to C8 need new text, and C3 needs a new analysis.
- Confidence: 4. I opened the pages and recomputed the scope arm. The novelty search was short.

## 4. The three changes that would most raise the paper

1. Recompute the published-scope arm with the operations that the source exempts, and correct the five places that use it (C3).
2. Report Tether's comparison with auto mode, and explain the different result (C1).
3. Present the attacker control as mutation analysis of a policy, cite C6, and add a `permissions.deny` baseline with its documented link semantics (C5, C6).

## 5. Citation table

"OK" means that title, authors, year and the claim agree with the page. For arXiv keys I compared every author surname and the author count with the abstract page by script, with no difference.

| Key | Page opened | Paper's sentence (part) | Source, supporting words | Mark |
|---|---|---|---|---|
| greenblatt2023control | arXiv 2312.06942 | "tests a protocol against a red team that supplies the attack policy" | Red team supplies the attack policy. "test each against strategies that the untrusted model could use to subvert them" | OK |
| bhatt2025ctrlz | arXiv 2504.10374 | "apply the method to an agent for system administration" | System administration agent. "257 challenging multi-step system administration tasks" | OK |
| korbak2025sketch | arXiv 2501.17315 | "needs a red team that elicits the capabilities of the model" | "the red team adequately elicits model capabilities" | OK |
| kutasov2025evaluating | arXiv 2511.02997 | "Attackers with more knowledge of the protocol can lower its measured safety" | More knowledge lowers safety. "decreasing safety to 17%" | OK |
| tracy2026linuxarena | arXiv 2604.15384 and HTML | "Human-made attacks evade monitors more often than elicited ones"; "drop attacker models that refuse" | Human attacks evade more: "at substantially higher rates". Refusing models dropped: "We excluded GPT-family models" | OK |
| jotautaite2026monitoringbench | arXiv 2605.09684 | "a pipeline that separates strategy from execution finds stronger attacks" | "strategy generation, execution"; "more diverse and stronger attacks" | OK |
| stickland2025async | arXiv 2512.13526 HTML | "repeat red-team rounds until the miss rate reaches a plateau" | "until the red team's false negative rate plateaus" | OK |
| chaklosh2026agents | arXiv 2612.23265 HTML | "They count refusals as failed attacks, and the denials of one defence add no detection to the monitor" | "refusals by U count as failed attacks"; one attacker dropped under a 50% refusal rule | OK |
| hughes2026automode | anthropic.com/engineering | "uses a model classifier in place of a human approver"; "edits inside the project directory run without a classifier call" | "acting as a substitute for a human approver" | OK for the text claims; the arm built on it is WRONG (C3) |
| anthropic2026permissionmodes | code.claude.com | "adds a server-side review that can block such edits"; "does not read the text of the agent or the results of tool calls" | Server-side review of edits: OK. Agent text and tool results: not on the page | WRONG in `sec_method.tex` (C4), OK in `sec_related.tex` |
| anthropic2026automodeconfig | code.claude.com | "The client prints its default rules, and the rules on the server can differ" | "the server's built-in rules can differ from this output"; deny runs before the classifier | OK; see C5 for the omitted half |
| ji2026measuring | arXiv 2604.04978 | "a false negative rate of 81.0% on tasks with ambiguous authorization" | "81.0% (95% CI: 73.8%-87.4%)"; Tier 2 contributes | OK |
| remedios2026redteaming | arXiv 2609.19587 | "give an adversarial agent the task to evade such monitors, and it often succeeds" | "in 79% of trials" | OK; see C2 |
| terekhov2025adaptive | arXiv 2510.09462 | "prompt injections in the output of the agent subvert monitors" | "prompt injections in the model outputs" | OK |
| yang2026explicit | arXiv 2611.39420 | "explicit authorization rules lower the miss rates of permission checkers" | "from 67%-92% to 8%-26%" | OK |
| shi2025progent | arXiv 2504.11703 | "checks each tool call against symbolic rules" | "symbolic rules over tool names and arguments" | OK |
| debenedetti2025defeating | arXiv 2503.18813 | "separates control flow from untrusted data" | "can never impact the program flow" | OK |
| sistla2026tether | arXiv 2611.25599 HTML | "proves in Lean 4 that its policy keeps seven invariants" | Links appear in the tracing layer and the fuzzer | OK as written; "all seven safety invariants"; material omission (C1) |
| moon2026containment | arXiv 2605.09045 HTML | "Its rule for reads is a prefix test on the path string" | `StartsWith(v.read_paths[i], c.workspace_root)`; no mention of links | OK |
| sankar2026leanguard | arXiv 2611.02332 HTML | "agrees with a temporal logic semantics, relative to a reviewed specification" | "is relative to the reviewed specification" | OK |
| dalrymple2024towards | arXiv 2405.06624 | "the tree is the world model and the harm check is the specification" | World model, specification, verifier | OK in related work; C12 in the introduction |
| schneider2000enforceable | Crossref record | "The guard is an execution monitor" | "mechanisms that work by monitoring system execution" | OK in related work; C12 in the introduction |
| necula1997proof | Crossref record (metadata only) | "Unlike proof-carrying code, the agent supplies no proof" | The claim that the producer supplies the proof is standard; I did not open the text | OK (metadata) |
| sel4assumptions | sel4.systems | "we state what the proof assumes" | "defines in high-level language what the seL4 proofs assume" | OK |
| taelin2026bend | GitHub README | "its default checker has no proof and may have bugs" | "The checker has no proof and may have bugs"; authors match the Credits list | OK |
| zhao2026algoveri | arXiv 2602.09464 | "states equal contracts in several proof languages, but it compares the success of models" | "identical functional contracts" | OK |
| dokhanian2026ghostapproval | wiz.io | "reports this fault in six coding assistants" | "affecting 6 of the top AI coding assistants" | OK for the count; C9 for "incidents" |
| cve202650549 | NVD API | "a failed path resolution led to a write without approval" | "falls back to the original path and writes without approval" | OK |
| cve202639861 | NVD API | "Neither part could do this alone" | "neither the sandboxed command nor the unsandboxed app could independently write" | OK |
| commey2026names | arXiv 2610.14488 | "authorizes resolved objects instead of names" | "authorizes resolved OS and repository objects instead of names" | OK |
| chen2017path | jfr.unibo.it | "prove an algorithm for path resolution with links correct and complete" | "correct and complete with respect to our formal specification" | OK |
| wei2005tocttou | usenix.org | "another process can change the file between them" | Check and use races; pp. 155-167 | OK |
| dean2004fixing | usenix.org | "has no portable, deterministic repair without a changed system call interface" | "no portable, deterministic solution exists" | OK |
| openai2026incident | openai.com | "circumvented their isolation controls and compromised systems of a third party"; "classifiers and monitors were not applied" | "circumvented controls"; "These protections were not applied in the evaluation environment"; "These monitors did not run on the evaluations"; the review system "would have flagged a multitude" | OK |
| greenblatt2026investigation | metr.org | "some agents also spoofed tool calls in their own transcripts" | "At least 96 of our transcripts show clear evidence of spoofed tool calls" | OK |
| wei2026second | arXiv 2612.05742 | "they miss a large share of the weaknesses that people find" | "miss 33-47% of human-raised weaknesses" | OK; C10 |

Numbers from other work: 81.0% is correct, and the paper names the ambiguous workload. "Six coding assistants" is correct.

## 6. Novelty

| Claim | Best hit | What it removes |
|---|---|---|
| (a) Attacker calibrated on known holes | Policy mutation analysis (RER); Gauntlet; password-locked models; Griffin et al. | "No standard test", and the finding that attack policy choice changes the result. Not the use inside a control evaluation. |
| (b) Machine-checked harm theorem in a file model with links, for an agent guard | WaVe (C8) verifies file isolation with links, for Wasm. PathFence (dev.to, Lean 4 path checker for policies) is lexical: "Symlinks [...] are outside the checker's view". Chen et al. 2017 proves resolution with links, not harm. A December 2026 post by Ye et al. (blog.verina.io/agent-sandbox-layers) only proposes a sandbox "with a machine-checked proof". | The parts "machine-checked" and "handles links" are not new. The harm theorem for an agent guard stays. |
| (c) Proved guard compared with auto mode | Tether, Table 2 | The comparison itself. |

The paper says "not aware" in three places, not two.
- `main.tex` line 39, "a standard test for it": not fair (C6).
- `sec_related.tex` line 5, "a control evaluation that uses such a positive control": fair with the narrow wording, if the works in C6 are cited next to it.
- `sec_related.tex` line 13, the conjunction of three items: literally true in my search, but not fair while Tether's comparison (C1) and WaVe (C8) are absent.

My search was about fifteen queries and is not a systematic review.

## 7. Stand-in, replica and METR

- Stand-in: the paper does not present it as the product. The methods, the introduction and the limits each say so.
- Replica: labelled correctly in the body and in the table caption. The abstract and finding 3 are too strong (C7).
- Published scope: labelled as a computation on the stand-in, but presented as a model of a product scope that it does not match (C3). This is the one place where a product gets a fault that the source does not support.
- METR: the paper attributes no recommendation to METR. It cites the report only for outcomes. The page also has no text that matches "recommend".
