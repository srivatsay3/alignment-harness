# N1. Related-work scan and novelty of six candidate contributions

Date of the scan: 2026-12-27. An AI agent did the scan and wrote this file.

## How to read this file

- The scan used about 43 web searches and then opened pages. It is not a systematic review. "Found none" means only that these searches found none.
- Each citation has a check mark in brackets:
  - [text]: I read the paper or its main part, through a page reader that can make errors, or by text extraction.
  - [abstract]: I read the abstract page or project page only.
  - [record]: I saw only the bibliographic record (Crossref or publisher). The description comes from a search excerpt or from background knowledge. Check it before you cite it.
- Many of the closest works are arXiv preprints of 2026. Most have no peer review that I could confirm. Some are only weeks old, so a new search before submission is necessary.
- DBLP, HAL and Springer refused or failed the page requests. I did not try to get past the bot checks.
- Numbers of this project come from the brief. I did not recompute them, except the rates. The rates assume that 267,753 is the denominator for all three counts: 116,230 is 43.4%, 61,092 is 22.8% and 1,313 is 0.49%. The drop of 97.9% assumes that the 1,313 passes are part of the 61,092. The brief does not state these two points, so check them before you copy a sentence from this file.

## Summary table

| Candidate | Verdict | The part that can still be new |
|---|---|---|
| C1 Layer measurement | new in this setting | Counts for one guard with a proof, by trust layer, on a mechanical command set, with a factorial split |
| C2 Command-level theorem | new in this setting (strongest, but only if it is done) | Mechanised semantics of cp, mv, rm with links, plus conformance to real runs, plus a lift of a guard theorem |
| C3 Small-scope completeness | incremental | A bounded exhaustive result for shell commands with links. The method is known |
| C4 Invisible defence | new in this setting (the measurement; the plain lemma alone is known in substance) | The measured size of the effect, and a corollary that joins it to C2 |
| C5 System-call guard | incremental (as a comparison; the design is known) | One proved rule core at both levels on the same commands |
| C6 Content equality | known | One measured example for a guard with a proof |

## C1. Harmful commands counted by layer of the trust base

### Closest work

1. **ParseGap: Testing What Coding Agents Authorize and What Shells Execute.** Jieyu Li. arXiv 2611.29546, November 2026. https://arxiv.org/abs/2611.29546 [text]
   - What it did: it runs each command through an unmodified checker of a coding agent and through real Bash in a container. It observes process starts and file changes. It labels each violation with one or more boundaries: parse (D1), utility (D2), confinement (D3). It lists 17 root causes over eight agents. It has 4,174 active attack cases.
   - Difference: none of the checkers in the test has a proved harm theorem. The labels name the place of a disagreement. They do not separate "model theorem", "compiled guard", "translation" and "unproved rule change". It has no factorial split in the part that I read.
2. **An Empirical Study on the Correctness of Formally Verified Distributed Systems.** P. Fonseca, K. Zhang, X. Wang, A. Krishnamurthy. EuroSys 2017, pp. 328-343. https://doi.org/10.1145/3064176.3064183 [text]
   - What it did: it studied three verified systems and found 16 bugs. It sorted them by part of the trust base: 11 in the shim layer, the rest in specifications and verification tools. It found no protocol bug in the verified systems.
   - Difference: it counts bugs that people found. C1 counts harmful inputs that pass, with a known denominator.
3. **Tether: Verified Stateful Policy Engine for System-Level Monitoring of Agents.** M. A. Sistla, A. Solko-Breslin, S. Jha, A. Kanade, K. Dj Dvijotham. arXiv 2611.25599, November 2026. https://arxiv.org/abs/2611.25599 [text]
   - What it did: a policy monitor in Lean 4 over abstract actions, with system-call tracing as the translation. It says that its guarantees hold modulo the map from system calls to abstract actions, which it calls the semantic contract. It tests that map with a fuzzer and a red team.
   - Difference: it reports fixes to the translation, and attack success over three iterations. I found no table that counts passes by layer.
4. **guardscope: Measuring Which Actions Runtime Controls Check in LLM Agent Systems.** K. Toyoda, A. Leung, Bhuvaneswari U. arXiv 2611.15223, November 2026. https://arxiv.org/abs/2611.15223 [text]
   - What it did: it measures which actions a control checks, for 15 action paths and eight designs. It compares the decision records with kernel observations.
   - Difference: it measures coverage of a control, not harm that passes. The paper says so itself.
5. **Who Guards the Guard? Measuring and Enforcing Execution Integrity of AI Coding-Agent Security Controls.** X. Xiao. arXiv 2612.22175, December 2026. https://arxiv.org/abs/2612.22175 [text]
   - What it did: it sorts failures into three layers: the guard itself, the mediation by the host, and the tool policy.
   - Difference: the guards are scripts, not proved guards, and the layers are different.
6. **The Trusted Computing Base of the CompCert Verified Compiler.** D. Monniaux, S. Boulmé. ESOP 2022, pp. 204-233. https://arxiv.org/abs/2201.10280 [abstract]
   - What it did: it analyses where errors in the trusted parts of a verified compiler can still give wrong code. The older Csmith study (X. Yang, Y. Chen, E. Eide, J. Regehr, PLDI 2011, https://doi.org/10.1145/1993498.1993532 [record]) is the well-known random test of this kind.
   - Difference: a compiler, not a guard, and no count of harmful inputs by layer.

Also relevant: **CARE** (Y. Liu et al., arXiv 2607.21642, 2026, https://arxiv.org/abs/2607.21642 [text]) gives an ablation by layer of a command checker without a proof. **One Goal, Many Commands** (C. Chen, Z. Lin, arXiv 2606.15549, 2026, https://arxiv.org/abs/2606.15549 [text]) runs command variants in a sandbox and finds that 69.0 to 98.6% of the deny lists that target an operation have at least one bypass.

### Verdict: new in this setting

The idea "sort the failures of a verified system by the part of the trust base" is from 2017 or earlier. The idea "run the command and compare with the verdict" is in ParseGap. I found no work that does both for one guard with a machine-checked theorem, with a denominator and a factorial split. The scale (2.7 million commands) helps, but scale is not novelty.

### Strongest objection

"The percentages describe your generator, not the guard. A different grammar gives a different ranking of the layers. The plain translation is also your own weak baseline." To answer this, report the counts by command class and by cause, show that the order of the layers is stable when the weights of the grammar change, and test at least one translation that other people wrote.

## C2. A mechanised command-level theorem with tested semantics

### Closest work

1. **Analysing installation scenarios of Debian packages (CoLiS).** B. Becker, N. Jeannerod, C. Marché, Y. Régis-Gianas, M. Sighireanu, R. Treinen. TACAS 2020, pp. 235-253. https://doi.org/10.1007/978-3-030-45237-7_14 [text, from a mirror of the open-access text]. Journal version: STTT 24, 2022, pp. 717-733, https://doi.org/10.1007/s10009-022-00671-1 [record]
   - What it did: it gives formal specifications of most Unix commands that the Debian scripts call, in a logic of feature trees. It runs scripts symbolically against them. The symbolic interpreter has a machine-checked over-approximation property in Why3. The translation from shell to its own language is tested, not proved.
   - Difference: in the 2020 paper, path resolution does not handle symbolic links, and the paper names links as future work. I could not read the 2021 thesis or the 2022 journal paper, and they can change this point. I found no proof about a guard. The mirror text describes no test of the command specifications against real commands, but a search excerpt says that a project report does use tests of the specifications. The project also has a public repository "colis-model" for "Model-based and specification based testing" (https://github.com/colis-anr [project page]). So do not claim that CoLiS has no such tests. Read the STTT paper and the report "Specification of UNIX Utilities" (2019, https://hal.inria.fr/hal-02321691, not verified, the page refused access) before you make a claim here.
2. **SibylFS: formal specification and oracle-based testing for POSIX and real-world file systems.** T. Ridge, D. Sheets, T. Tuerk, A. Giugliano, A. Madhavapeddy, P. Sewell. SOSP 2015, pp. 38-53. https://doi.org/10.1145/2815400.2815411 [abstract, plus public course notes]
   - What it did: a formal model of the file-system calls that acts as a test oracle, with more than 21,000 tests on about 40 configurations. The model has a part for path resolution.
   - Difference: it covers system calls, not cp, mv and rm with their options. It has no guard theorem. It is the model to follow for "formal and tested against real runs".
3. **Executable Formal Semantics for the POSIX Shell (Smoosh).** M. Greenberg, A. J. Blatt. PACMPL 4 (POPL), 2020. https://doi.org/10.1145/3371111 , https://arxiv.org/abs/1907.05308 [abstract]
   - What it did: a mechanised, executable small-step semantics of the shell language, tested with three test suites against seven other shells.
   - Difference: it is about the shell language. I did not find a semantics of cp, mv or rm in the pages that I read.
4. **A Formally Proved, Complete Algorithm for Path Resolution with Symbolic Links.** R. Chen, M. Clochard, C. Marché. Journal of Formalized Reasoning 10(1), 2017, pp. 51-66. https://jfr.unibo.it/article/view/6767 [abstract]
   - What it did: a formal specification of path resolution with links, and a proof that an algorithm terminates and is correct and complete.
   - Difference: only path resolution. No commands, no tests against a real system in the abstract.
5. **Containment Verification: AI Safety Guarantees Independent of Alignment.** R. Moon, L. R. Varshney. arXiv 2605.09045, 2026 (also listed at ICML 2026). https://arxiv.org/abs/2605.09045 [text]
   - What it did: a soundness theorem in Dafny that moves a boundary property from an abstract model to a concrete system by a refinement relation. It assumes that every external effect goes through the modelled interface.
   - Difference: it assumes the step that C2 wants to prove. Its read rule is a prefix test on the path string.
6. **Tether** (see C1). Its fuzzer compares a reference trace with the inferred trace of a real shell command. The relation is: the observed decision is no more permissive than the reference, and the reference taint is not above the observed taint.
   - Difference: Tether tests this relation. C2 would prove a relation of the same kind for some commands. The condition of this project is close to this contract, so the condition itself is not new.

Also relevant: **ParseGap** has a containment theorem for a small set of read utilities, with a proof on paper. It takes the utility behaviour as an assumption that it checks by experiment, and cp, mv and rm are not in the set. **Caruca** (E. Lamprou et al., arXiv 2510.14279, 2025, https://arxiv.org/abs/2510.14279 [text]) mines file-system pre- and postconditions of 60 commands from real runs. Its environments have no symbolic links. **Rehearsal** (R. Shambaugh, A. Weiss, A. Guha, PLDI 2016, https://arxiv.org/abs/1509.05100 [abstract]) gives a formal semantics for Puppet and checks determinacy with an SMT solver; a search excerpt says that it models manifests as programs in a small language of file-system operations. I did not verify which operations it has. **ModelPlex** (S. Mitsch, A. Platzer, FMSD 49(1), 2016, pp. 33-74, https://doi.org/10.1007/s10703-016-0241-z [text of the conference version]) proves monitors that check at run time that the real system still complies with the verified model. **How We Built Cedar** (C. Disselkoen et al., arXiv 2407.01688, 2024, https://arxiv.org/abs/2407.01688 [abstract]) uses a proved model plus random differential tests against production code.

### Verdict: new in this setting, and the strongest candidate if it is completed

Each part exists: tested formal file-system models, specifications of Unix commands, proofs of path resolution, refinement theorems for agent guards. Five searches for a mechanised semantics of cp, mv or rm in Lean, Coq or Isabelle, or for a lift of a guard theorem to shell commands, found none. The combination with symbolic links fills a gap that the 2020 CoLiS paper names as future work.

### Strongest objection

"This is a standard simulation condition. The hard part is the real cp, mv and rm, and you only test that part. So the theorem is again about a model, one level lower." The answer must be explicit: the theorem is relative to the command semantics, the conformance test supports that semantics on a stated domain, and the remaining trust is listed. A second objection: "no races". The model takes check and action as one step.

## C3. Small-scope completeness by exhaustive enumeration

### Closest work

1. **Finding Crash-Consistency Bugs with Bounded Black-Box Crash Testing (B3, CrashMonkey, ACE).** J. Mohan, A. Martinez, S. Ponnapalli, P. Raju, V. Chidambaram. OSDI 2018, pp. 33-50. https://www.usenix.org/conference/osdi18/presentation/mohan [abstract]
   - What it did: it generates all file-system workloads inside given bounds and runs them on real file systems. It takes its bounds from a study of real bugs: most need three or fewer operations. It found 24 of 26 known bugs and 10 new ones, and one bug in the verified file system FSCQ (https://arxiv.org/abs/1810.02904).
   - Difference: crash consistency, not commands behind a guard. The method "exhaustive inside a bound, on the real system" is the same.
2. **SibylFS** (see C2). Public course notes say that its test generator aims at each system call with each combination of arguments, reduced by manual equivalence classes, with 98% coverage of the model.
   - Difference: system calls, not commands. No guard.
3. **Korat: Automated Testing Based on Java Predicates.** C. Boyapati, S. Khurshid, D. Marinov. ISSTA 2002, pp. 123-133. https://doi.org/10.1145/566172.566191 [record]
   - What it did (from background knowledge): it generates all non-isomorphic inputs up to a size bound for a program with a predicate that says which inputs are valid.
   - Difference: Java data structures. It is the usual source for bounded exhaustive tests.
4. **Scalable Parametric Verification of Secure Systems: How to Verify Reference Monitors without Worrying about Data Structure Size.** J. Franklin, S. Chaki, A. Datta, A. Seshadri. IEEE S&P 2010, pp. 365-379. https://doi.org/10.1109/SP.2010.29 [abstract]
   - What it did: small model theorems. They prove that a check of a reference monitor with one table entry is enough for tables of any size.
   - Difference: this is a real completeness theorem. C3 without such a theorem is an exhaustive test inside a bound.
5. **ParseGap** (see C1). It has a grammar suite of 420 combinations (405 active) and 17 root causes.
   - Difference: the paper does not claim that the suite exhausts a grammar or that the list of causes is complete. C3 would claim both inside a bound.

### Verdict: incremental

Bounded exhaustive tests on real file systems are known since at least 2018. The application to shell commands with links behind a guard is new as far as four searches show. The taxonomy that covers each passing command is a useful result, but reviewers will see it as a stronger experiment, not as a new method.

A small model theorem would change this verdict. Example: if a command of the grammar breaks the condition on some tree, then it breaks it on a tree with at most k nodes. Then the finite run gives a result for all trees, at least inside the command semantics of C2. This is my suggestion. It is not proved and it can be false.

### Strongest objection

"Why is the bound enough?" Without a cut-off theorem or a saturation curve, "completeness" is only a word for the size of the test. B3 at least takes its bounds from a study of real bugs.

## C4. A defence that the verified model cannot show

### Closest work

1. **Coverage Metrics for Temporal Logic Model Checking.** H. Chockler, O. Kupferman, M. Y. Vardi. TACAS 2001, pp. 528-542. https://doi.org/10.1007/3-540-45319-9_36 [abstract]. See also "Coverage Metrics for Formal Verification", CHARME 2003, https://doi.org/10.1007/978-3-540-39724-3_11 [record]
   - What it did: it changes the system and asks if the proved property still holds. A part that can change with no effect on the result is "not covered" by the specification.
   - Difference: this is the general form of "the theorem cannot see the change". It does not say that such a part can have value in the real system, and it does not measure that value.
2. **ModelPlex** (see C2), and **Safe Reinforcement Learning via Formal Methods.** N. Fulton, A. Platzer. AAAI 2018, pp. 6485-6492. https://logic.kastel.kit.edu/publications/dblp_conf_aaai_fultonp18/ [record; abstract from a search excerpt]
   - What it did: a check whose value lies in the case where reality leaves the model. The authors state that each model deviates from the real world.
   - Difference: the ModelPlex monitor is derived from the model and is proved. The defence of C4 has no proof. C4 gives counts.
3. **Defense-in-Depth Runtime Safety in Move.** V. Gao, W. Grieskamp, V. Kashyap, G. Mitenkov, T. Zhang, R. Zhou, A. Cappa, M. Ilardi. arXiv 2606.18064, 2026. https://arxiv.org/abs/2606.18064 [text]
   - What it did: run-time checks that repeat the invariants of a static verifier. Several proof-of-concept exploits passed the verifier and the run-time checks caught them.
   - Difference: it gives no proof that the checks are redundant when the verifier is right, and no rate. This is the closest work in spirit.
4. **An Empirical Study on the Correctness of Formally Verified Distributed Systems** (see C1). It shows that failures sit at the interface with unverified parts.
   - Difference: it does not look at a defence that the proof cannot justify.
5. **The Existence of Refinement Mappings.** M. Abadi, L. Lamport. LICS 1988; Theoretical Computer Science, 1991, pp. 253-284. https://doi.org/10.1016/0304-3975(91)90224-P [abstract of the 1988 version]
   - Why it matters: from background knowledge, this theory treats a step that does not change the state as invisible to a property. An action that fails in the model is such a step. A reviewer from formal methods will see the plain lemma as this fact. The abstract page does not mention it, so check the paper before you cite it for this point.
6. **What Can Be Enforced? A Theory of Certified Runtime Safety for Tool-Using Agents.** S. Ray. arXiv 2607.22868, 2026. https://arxiv.org/abs/2607.22868 [text, first part]
   - What it did: a theory of which policies a gate before execution can enforce, and at which cost of false blocks. It builds on **Enforceable Security Policies**, F. B. Schneider, ACM TISSEC 3(1), 2000, pp. 30-50, https://doi.org/10.1145/353323.353382 [abstract].
   - Difference: I found no result there about two guards that a model-level theorem cannot tell apart.

### Verdict: new in this setting (for the measured observation; the plain lemma is known in substance)

If the lemma says only "two guards with the same outcomes in the model satisfy the same outcome properties", it is true by definition. Three searches found no paper that proves such an equality for a guard and then measures a large real effect of the change (61,092 to 1,313 passes, a drop of 97.9%). That pair is the new part.

Two ways to make the lemma worth a statement:

- An exact characterisation: a stricter guard has the same outcomes in the model for each state if and only if each extra denial is on an action that leaves the model state unchanged. Then "which changes are invisible" has a full answer. Check that the model outcome does not include the verdict itself. This is my suggestion and it is not proved.
- A corollary that joins C4 to C2: if the condition on the translation holds for a command, and the premises of the guard theorem hold, then the original guard already stops all harm of that command. So each harmful pass that only the changed rule stops is a witness that the condition or a premise fails. This gives the invisible defence a meaning: its benefit is limited by the number of commands where model and reality differ, and it is a detector of that difference. This corollary is my suggestion. It is not proved. For a command with more than one request, take care with the state in which the guard sees each request.

### Strongest objection

"The lemma is a tautology, and the effect is an artefact of a poor model. Put failed actions and their real effects in the model, and the benefit becomes visible and provable." The paper must accept the second half. The claim is about this model and about outcome properties. It is not about all models.

A second objection: "A guard that denies everything also removes all harmful passes." The false denials of the changed rule must stand next to the 1,313.

## C5. A guard at the system-call level

### Closest work

1. **Tether** (see C1). A proved policy core with its input from system-call tracing. This is already "a proved guard near the system-call level" for coding agents.
2. **ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses.** Y. Zheng, T. Wu, Q. Fu, T. Yu, W. Mao, T. Ma, D. Williams, W. Wang, A. Quinn. arXiv 2606.25189, 2026. https://arxiv.org/abs/2606.25189 [text]
   - What it did: kernel enforcement with eBPF. On the same 190 traces it finds 77.2% of the violations, against 34 to 40% for three baselines at the tool level. No formal proof.
   - Difference: the baselines are not the same rules at a different level. No proof, and no focus on links.
3. **AgentBouncer: Defending Software Engineering Agents via Dynamic System-Call Mediation.** P. Joos, M. Pradel. arXiv 2611.30621, 2026. https://arxiv.org/abs/2611.30621 [text]
   - What it did: it stops system calls before the kernel runs them, with a rule cache and a model as arbiter. Attack success goes from 99.41% to 10.59% on 340 attacks.
   - Difference: no proof. In the part that I read, no comparison with the same rules at the command level.
4. **Names Are Not Objects: Object-Bound Confinement for Compromised AI Coding Agents.** D. Commey. arXiv 2610.14488, 2026. https://arxiv.org/abs/2610.14488 [text]
   - What it did: it resolves each name to the real object before the decision and checks the identity at use. A read-only allow list fails on 83 of 91 attacks, a sandbox only for commands fails on 73, and the full system contains 89 with an ideal reviewer. It also checks that its two enforcement points agree on 52 cases.
   - Difference: no proof. It already makes the argument "decide after path resolution".
5. **Compositional Exploits in Autonomous Coding Agents: Attack Mechanics and Ephemeral Defense.** D. Shah, N. Kathrotia. arXiv 2611.19764, 2026. https://arxiv.org/abs/2611.19764 [text]
   - What it did: Landlock and seccomp at the system-call boundary, with an ablation that keeps only a regular-expression filter at the tool level. On one attack class the filter alone did not lower attack success (57.1% to 63.3%), and the full system reached 0%.
   - Difference: no proof.
6. **Traps and Pitfalls: Practical Problems in System Call Interposition Based Security Tools.** T. Garfinkel. NDSS 2003. https://www.ndss-symposium.org/ndss2003/traps-and-pitfalls-practical-problems-system-call-interposition-based-security-tools/ [record; description from a search excerpt]
   - What it did: it lists errors that let a program get around tools that intercept system calls. It is the standard reason to doubt that the step at this level is "near to the identity".

Also relevant: **WaVe: a verifiably secure WebAssembly sandboxing runtime** (E. Johnson et al., IEEE S&P 2023, pp. 2940-2955, https://doi.org/10.1109/SP46215.2023.10179357 [record]) verifies a runtime that mediates file access.

### Verdict: incremental (as a comparison; the design itself is known)

At least five agent systems of 2026 enforce or observe at this level, and three of them compare it with a tool-level filter. The part that remains is a controlled comparison: the same proved rule core at both levels, on the same commands, with real outcomes. Three searches found no such comparison.

### Strongest objection

"This is what each sandbox does. Why keep the command-level guard at all?" The paper must say what the command level still gives, for example a decision before any partial effect of a command. The words "near to the identity" need proof too: relative paths, directory handles, open flags, rename and link semantics, and races remain.

## C6. A premise that uses equality of whole contents

### Closest work

1. **IronSpec: Increasing the Reliability of Formal Specifications.** E. Goldweber, W. Yu, S. A. Vakil Ghahani, M. Kapritsos. OSDI 2024, pp. 875-891. https://www.usenix.org/conference/osdi24/presentation/goldweber [abstract]
   - What it did: it tests specifications of verified systems, with sanity checks, proofs about the specification, and mutations. It found ten specification bugs in six real verified systems.
   - Difference: other systems. The idea "test the specification of a verified program" is there.
2. **Explicit Secrecy: A Policy for Taint Tracking.** D. Schoepe, M. Balliu, B. C. Pierce, A. Sabelfeld. IEEE EuroS&P 2016, pp. 15-30. https://doi.org/10.1109/EuroSP.2016.14 [abstract]
   - What it did: it defines what taint tracking guarantees, as a semantic property of explicit flows. Its introduction compares this with weak secrecy and noninterference.
   - Difference: a flow property of this kind, not equality of contents, is the known repair of the premise.
3. **Tether** (see C1). It tracks flows and marks a write as tainted if the process read a secret before, also if the bytes are independent.
   - Difference: Tether closes the hole of C6 by over-approximation and pays with false alarms (4.7% on benign trajectories).
4. **Ghost in the Agent: Redefining Information Flow Tracking for LLM Agents.** Y. Cai, W. Tang, C. Wen, S. Qin. arXiv 2604.23374, 2026. https://arxiv.org/abs/2604.23374 [text]
   - What it did: it argues that exact or lexical match fails when a model rewrites text, and adds semantic and causal evidence.
   - Difference: no proved guard. It already makes the general point.
5. **Names Are Not Objects** (see C5). The two attacks that pass its full system appear, from its tables, to be a secret in base64 and a secret split over two requests.

### Verdict: known

That equality of contents is too weak for secrecy is old knowledge in information flow. The test of a specification is in IronSpec. The example is a good limitation of this guard and should stay in the paper as a limitation.

### Strongest objection

"You wrote a weak premise and then showed that it is weak."

## What this scan did not settle

- The two later CoLiS texts (STTT 2022 and the report on Unix utilities) are not verified in content. They decide the exact wording of C2. A person must read them.
- Shseer, a static analyser for shell scripts that finds file-system bugs, appears in the Caruca paper. I did not find its own page. Check it for C2.
- FSCQ (H. Chen et al., SOSP 2015, https://doi.org/10.1145/2815400.2815402 [record]), DFSCQ (H. Chen et al., SOSP 2017, https://doi.org/10.1145/3132747.3132776 [record]), AtomFS (M. Zou et al., SOSP 2019, https://doi.org/10.1145/3341301.3359644 [record]) and Cogent (S. Amani et al., ASPLOS 2016 in SIGPLAN Notices, https://doi.org/10.1145/2954679.2872404 [record]) verify file-system implementations. They are background for C2, not close competitors. I found no verified record for Yggdrasil in this scan.
- Ntzik and Gardner, "Reasoning about the POSIX file system: local update and global pathnames", OOPSLA 2015, pp. 201-220, https://doi.org/10.1145/2814270.2814306 [record], is a program logic for file-system clients. Read it for C2.
- Morbig (Y. Régis-Gianas, N. Jeannerod, R. Treinen, SLE 2018, pp. 29-41, https://doi.org/10.1145/3276604.3276615 [record]) is a parser for POSIX shell. One search for a shell semantics in the K framework found none. One search for file-system models in Alloy or Z found none. The Isabelle theory HOL/Unix leaves out symbolic links, according to a search excerpt.
- Translation validation (A. Pnueli, M. Siegel, E. Singerman, TACAS 1998, pp. 151-166, https://doi.org/10.1007/BFb0054170 [record]) checks each run of a translator in place of a proof for all runs. It is a fallback for C2: check the condition for each command at run time. **RefinementGuard** (A. V. Singh, F. Ye, Y. Wang, arXiv 2611.23611, 2026, https://arxiv.org/abs/2611.23611 [text]) uses this idea for agent tools, with tests and no deductive proof.
- Policy systems without a close overlap: Progent (T. Shi et al., arXiv 2504.11703), CaMeL (E. Debenedetti et al., arXiv 2503.18813), AgentSpec (H. Wang, C. M. Poskitt, J. Sun, arXiv 2503.18666, ICSE 2026), Conseca (L. Tsai, E. Bagdasarian, arXiv 2501.17070, HotOS 2025) and VeriGuard (L. Miculicich et al., arXiv 2510.05156). I read only the abstracts [abstract]. ShieldAgent and GuardAgent: I saw only search excerpts.
- seL4 states its assumptions on a public page (https://sel4.systems/Verification/assumptions.html [text]). It is a good model for the list of trusted parts.
- Capsicum, the macOS sandbox, and the older TOCTOU papers: I did not check them again in this scan.
- No search in this scan: Invariant guardrails, the AgentDojo defences as a group, the primary sources for seccomp, Landlock and eBPF LSM, and the literature on complete mediation.

## Which candidates together give the strongest claim

**Main recommendation: C2, C4 and C1 as one argument.**

1. C1 gives the fact: with a proved guard, 43.4% of the harmful commands pass with a plain translation, 22.8% with a fixed list of requests, and 0.49% after an unproved rule change.
2. C4 gives the puzzle: the change that removes most of the remaining passes changes no outcome in the model. The corollary turns this into a statement about the condition on the translation.
3. C2 gives the repair: a proved translation for a stated set of commands and trees, relative to a semantics that agrees with the recorded runs.

The argument is: measure the gap, explain why the model cannot show it, close it for a stated fragment. I found no paper that does these three steps for one guard.

- **C3 supports C2.** Use the exhaustive run as the conformance test of the command semantics, and look for a small model theorem. Do not sell it alone.
- **C5 is a good experiment for one section**, if the same rule core runs at both levels. Do not sell it as a design.
- **C6 is a limitation.**

If C2 is not complete in time, C1 with C4 is the honest paper. It is then a measurement paper with a small theorem, and the claim must be smaller.

A viable first step for C2: take one command form with few options (for example `rm` with no option, then `cp` with one source and one target), prove the condition for that form, and report the share of the 2.7 million runs that the fragment covers. A small proved fragment with a stated share is better than a large informal claim.

### Wording to avoid

Avoid these claims, because earlier work already makes them or contradicts them:

- "The first formally verified guard for coding agents", or "the first Lean-verified agent guard". Tether and LeanGuard (S. Sankar et al., arXiv 2611.02332, 2026, https://arxiv.org/abs/2611.02332 [text]) exist. A public repository with a Lean policy for coding-agent tool calls also exists (https://github.com/singularityhacker/lean-guard [project page]).
- "The first deductive verification of an agent framework". Containment Verification makes this claim.
- "The first evaluation of a formal monitor on coding agents". Tether makes this claim.
- "The first comparison of what an agent guard authorises with what the shell runs". ParseGap does this.
- "The first to show that the proof gap lies in the translation or the interface". Fonseca et al. show the general point, and Tether names its semantic contract.
- "We introduce a faithfulness (or refinement) condition". Write "we use a simulation condition of the usual kind, and we state it for shell commands".
- "The first formal semantics of Unix utilities" or "of file-system commands". CoLiS has specifications, and Rehearsal has a small language of file-system operations. If the check of the STTT paper agrees, write "the first that we know of with symbolic links and a machine-checked link to a guard theorem".
- "The first formal treatment of path resolution with links". Chen, Clochard and Marché have it.
- "The first system-call guard for agents", or "we show that checks after path resolution are better". See C5.

Avoid these words, because the evidence does not support them:

- "No theorem about the model can show its benefit." This is too strong. A theorem about verdicts, or about a richer model, can show it. Write "no property of the outcomes in this model distinguishes the two guards".
- "Complete" or "covers all harmful commands" without the grammar, the tree bound and the platform in the same sentence. Write "exhaustive for the grammar G on trees with at most n nodes, on the tested platform".
- "End-to-end verified" or "verified for shell commands", while the command semantics is only tested.
- "Removes 98% of harmful commands" without the denominator. Write "of the 61,092 harmful commands in our generated set that pass the fixed-list translation, 1,313 still pass". Do not turn a share of a generated set into a rate for real agents.
- "The unproved rule is safer" without its false denials.
- "Near to the identity" for the system-call translation without a proof or a measurement.
- Any wording that presents C2, C3 or C5 as done before the work is done.
