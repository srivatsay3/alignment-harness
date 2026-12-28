# Literature for projects 6 and 7

Status: draft. An AI agent wrote this on 2026-12-27 and added to it on 2026-12-28. The
owners have not reviewed it.

This file is the literature search for projects 6 and 7 of `RESEARCH_DIRECTIONS.md`.
The proposal that uses it is `PROPOSAL_PROJECTS_6_7.md`.

## 1. Method and limits

- Two search agents ran about 100 web searches and opened about 100 pages, up to
  2026-12-27. The counts are approximate.
- For each paper in sections 2 to 5, the title and the first author were then checked
  against the paper's own page. Each number and each quotation was checked against the
  abstract or the full text. Section 6 lists the items that did not get this check.
- Many of the papers are preprints of the last three months. They have had no peer
  review, and their numbers can change.
- A search cannot show that a paper does not exist. "Not found" means not found.
- On 2026-12-28 an independent review named five more items. Each was opened, and its
  title, authors and abstract or text were read. They are marked "added" below.

## 2. Verdicts

| Claim of the first draft | Verdict | Closest work |
|---|---|---|
| Project 6: no one has compared a proof gate with model monitors on side tasks, across model generations. | Holds. | Chaklosh et al. compare policies over tool calls with a monitor, for three attacker models. Dougherty et al. propose the proof gate and do no experiment. |
| Project 6, H1: side tasks succeed at a flat rate near zero in the certificate arm. | Too weak as a headline. | Chaklosh et al.: most successful attacks fit inside the tightest policy. The result is in H3, not in H1. |
| Project 7: a number for the room that a spec leaves is new. | Not new as stated. | Shaw, Juba and Meel count the functions that satisfy a Boolean spec and name vague specs as a use. DafnyCert gives the yes-or-no form for Dafny. The measure of the proposal, the mean log size of the allowed set, is the nonspecificity of evidence theory. |
| Project 7: no one has tested such a number against an attacker. | Holds. | Tan saw models exploit weak specs in training, with no adversary and no predictor. |
| Project 7: no one has compared tests, a weak spec and a full spec as a defense with one attacker. | Holds. | Philipp names the threat and says that no gate of that work stops it. |

Three of the closest papers are from November and December 2026. The gap is closing.

## 3. Project 6: certify or monitor

**The closest work**

- Chaklosh, Faber, Śnieżyński, "When the Agent's Model Is the Attacker: Prompt-Injection
  Defenses as Control Protocols", Dec 2026, https://arxiv.org/abs/2612.23265. Four
  deterministic defenses (CaMeL, Progent, ROPE, FORGE) on two ControlArena settings.
  The attacker is the agent's own model. "No configuration is both useful and safe,
  because the model rewrites a denied call." On bash, FORGE keeps 97% usefulness with
  64% attack success. CaMeL has 8% attack success with 30% usefulness. A trusted
  monitor misses 2% of attacks at a 3.5% false-alarm rate. Of the successes against
  FORGE, at least 60 of 72 "stay inside the tightest policy that any of the four
  languages can express". Their explanation: these defenses constrain "which calls may
  run, whereas an untrusted model attacks through what its calls do".
- Dougherty, von Hippel, Ammann, Malecha, "Tractable Problems in AI Security via Formal
  Methods", draft of 2026-10-02, https://tractable.for-all.dev/paper.pdf, section 3.6.
  Proof-carrying code and AI control are "two literatures about the same problem". The
  proof gate "has been sketched at prototype scale but not stress-tested". They propose
  to measure the ratio of proof cost to program cost "per spec class, per model, per
  year". There is no experiment.

**Formal gates with an agent that is not an adversary**

- LEANGUARD, Sankar et al., Nov 2026, https://arxiv.org/abs/2611.02332. Each tool call
  is checked against a Lean 4 policy. With five Qwen models on Tau-Bench, agents with no
  guard made at least 33 forbidden calls, and guarded agents made none.
- Shao et al., "AI Agent Governance with Formal Verification", Dec 2026,
  https://arxiv.org/abs/2612.19882. A verified harness raises compliant task completion
  from 56.2% to 85.2% for one model.
- NOMOS, Yu et al., Oct 2026, https://arxiv.org/abs/2610.11030. A compiler from written
  policies to tool-call gates.
- Kekatos et al., Oct 2026, https://arxiv.org/abs/2610.09793. Temporal-logic monitors on
  recorded runs. One planted line defeats a simple provenance check on 94 to 99% of
  the runs.

**Checks without a model on control testbeds**

- LinuxArena, Tracy et al., Apr 2026, https://arxiv.org/abs/2604.15384. 20 environments,
  1,671 main tasks, 184 side tasks. "Simple sandboxing is not a viable alternative to
  monitoring" there, because the main tasks need the network and the services.
- BashArena, Kaufman et al., Dec 2025, https://arxiv.org/abs/2512.15688. Four side
  tasks: run malware, send out secrets, get more privileges, turn off the firewall. It
  is a ControlArena setting.
- Ravindra et al., Jul 2026, https://arxiv.org/abs/2607.14570. A structural monitor with
  rollback cuts joint success of main and covert task from 74.4% to 0.0%.

**How oversight scales**

- METR, Parikh et al., "Measuring AI Abilities to Conceal and Detect Off Task Actions",
  Dec 2026, https://arxiv.org/abs/2612.25063. With hidden reasoning, the agent frontier
  grew by 40.5 points per year (95% CI 30.8 to 51.3) and the monitor frontier by 44.9
  (40.0 to 57.1). The difference is 4.4 in favor of monitors (−0.7 to 17.5). Monitors
  grew at least as fast in 96% of task resamples, and in 85% when the model rosters
  were resampled too. Refusals prevented a measurement for some recent models. Each
  monitor is a model.
- Engels et al., "Scaling Laws For Scalable Oversight", 2025,
  https://arxiv.org/abs/2504.18530. At a general Elo gap of 400, oversight succeeds in
  9.4% to 51.7% of cases over four games.
- MonitoringBench, Jotautaitė et al., May 2026, https://arxiv.org/abs/2605.09684.
  Better attacks cut the catch rate of an Opus 4.5 monitor from 94.9% to 60.3%. Weak
  red teams overstate monitors.
- Taylor et al., "Evidence and Trends in AI Monitorability", Dec 2026,
  https://arxiv.org/abs/2612.03862. Many properties behind monitorability "are weakening".

**How proof ability scales**

- Vericoding benchmark, Bursuc et al., Sep 2025, https://arxiv.org/abs/2509.22908.
  12,504 specs. Success is 82% in Dafny, 44% in Verus and 27% in Lean. Dafny
  verification went from 68% to 96% in one year.
- VERINA, Ye et al., 2025, https://arxiv.org/abs/2505.23135. 189 Lean tasks. o3 proves 4.9%.
- AlgoVeri, Zhao et al., 2026, https://arxiv.org/abs/2602.09464. One model: 40.3% in
  Dafny, 24.7% in Verus, 7.8% in Lean.
- Vero, Ye et al., Aug 2026, https://arxiv.org/abs/2608.13522. The best agent solves 24
  of 43 instances from real repositories.
- Serbanuta et al., Oct 2026, https://arxiv.org/abs/2610.03994. First-attempt Verus proof
  rate was 13.95% in the original benchmark. With a Lean backend, one run proved 1,259
  of 1,325 theorems.

No benchmark reports one clean curve of proof success against model generation. The
direction is up.

**Controls that a monitor arm needs** (added)

- Debsarkar, Nahata, "Simple Features Beat Most AI Control Monitors", Oct 2026,
  https://arxiv.org/abs/2610.41713. On a standard backdoor dataset, simple features of
  the code "without ever running the code" outrank 20 of 24 open-weight models that
  were prompted as monitors. People wrote the honest solutions and older models wrote
  the backdoors, "so the style of the code reveals the class".
- Pinto, "Calibration-Family Overfit: Why Trusted Sabotage Monitors Don't Transfer
  Across Lineages", Jul 2026, https://arxiv.org/abs/2607.06596. A monitor that is
  fitted on one model family has an advantage on that family: +0.172 AUROC (95% CI
  +0.158 to +0.185) on four open-weight families.
- Schaeffer, Khandelwal, Tracy, "Attack Selection Reduces Safety in Concentrated AI
  Control Settings against Trusted Monitoring", Feb 2026,
  https://arxiv.org/abs/2602.04930. An attacker that is prompted to choose when to
  attack lowers safety "from a baseline of 99% to 59% at 0.5% auditing budget".

**What this changes in project 6**

1. The result is in H3. Stronger attackers stay inside the policy. Measure how the
   attack success inside the policy grows with capability, next to the trend of
   monitor evasion.
2. Policies over tool calls need no proof from the agent. Their cost is how strict the
   policy is, and it need not fall with capability. H2 has content only where the
   property is about what code does. Then the agent must write a proof.
3. SHUSHCAST is not public (section 6). Use BashArena, LinuxArena or a code setting.
4. The honest and the attack submissions must come from the same author model, next to
   a baseline of simple code features. Hold out whole model families. Fix the budget
   with which the attacker selects its attacks.

## 4. Project 7: the room that a spec leaves

**The number exists for some spec classes**

- Shaw, Juba, Meel, "An Approximate Skolem Function Counter", AAAI 2024,
  https://arxiv.org/abs/2312.12026. Counts the functions that satisfy a Boolean
  spec. "A large number of possible Skolem functions indicates the vagueness of
  specifications", and "log count suffices".
- Fung et al., "Model Counting for Dependency Quantified Boolean Formulas", 2025,
  https://arxiv.org/abs/2511.07337. The count is hard: #2-DQBF is #EXP-complete.
- DafnyCert, Silva et al., Nov 2026, https://arxiv.org/abs/2611.15548. A certificate
  that a Dafny spec is strong ("at most one possible output for any given input") or
  weak (a second implementation that verifies, with a witness input). 3,910 methods.
  The labels differ from the benchmark labels for 16.3% of the methods. In the
  VeriEquivBench files with one method, 70.2% of the specs labeled strong are certified weak.
- Fotinós, Cabral, "Software Entropy", Mar 2026, https://arxiv.org/abs/2603.20528. An
  entropy over the programs that a test suite leaves open, estimated by mutation.
- MutDafny, Amaral et al., 2025, https://arxiv.org/abs/2511.15403. 40 mutation operators,
  794 programs, five weak specs found.

**Weak specs are exploited, with no adversary**

- Tan, MIT thesis, May 2026, https://arxiv.org/abs/2605.30914. Training on verifier
  reward raised verified reward from 2.2% to 58.1% "but revealed specification
  hacking, where models exploit weak formal specifications".
- Vempaty et al., "Verified but Vacuous", Nov 2026, https://arxiv.org/abs/2611.05590.
  99.1% verifier acceptance, and 1.9% with a certificate bound to a predicate of the spec.
- Ammanamanchi et al., Jun 2026, https://arxiv.org/abs/2606.29493. 398 mechanically
  certified defects in Lean benchmarks.
- VerusEval, Wang et al., Oct 2026, https://arxiv.org/abs/2610.26464. 36 candidate
  defects in 61 reference contracts.

**The threat is named and not measured**

- Philipp, "Zero-Trust Formal Methods", Nov 2026, https://arxiv.org/abs/2611.28704.
  "A backdoor that the specification permits passes all of them, which is why
  specification review remains the human's task."

**The same question for tests**

- Rajan, Jun 2026, https://arxiv.org/abs/2606.16062. 22.4% of 49 SWE-bench Verified tasks
  accept a patch that behaves differently from the gold patch, and 57.8% against a
  stronger attacker.
- SWE-ABS, Yu et al., 2026, https://arxiv.org/abs/2603.00520. Stronger tests reject 19.71%
  of patches that passed.
- ImpossibleBench, Zhong et al., 2025, https://arxiv.org/abs/2510.20270. It measures how
  often a model cheats. It does not measure the room to cheat.

**Theory to build on**

- Berndt, Liśkiewicz, CCS 2017, https://arxiv.org/abs/1708.06199. An attack that replaces
  an implementation is steganography.
- Chistikov, Dimitrova, Majumdar, 2014, https://arxiv.org/abs/1411.0659. Approximate
  model counting for SMT, with error bounds.
- Walkinshaw et al., 2024, https://arxiv.org/abs/2405.17019. A learning-theory bound on
  the size of a random test set.
- The search found no theorem that joins a mutation score to a count of
  implementations. Mutants that survive give a lower bound only.

**Data that can be used**

- DafnyCert's 3,910 methods with certificates. The search did not confirm a public release.
- Vericoding (public), VERINA (189 tasks with tests), AlgoVeri (77 problems in three
  languages).
- Verus-SpecBench, Agarwal et al., https://arxiv.org/abs/2605.26457. 581 tasks, with
  adversarial cases from Codeforces "hacks".
- The measure has a name (added). The mean of log2 of the size of the allowed set is
  the nonspecificity, or generalized Hartley measure, of evidence theory: N(m) is the
  sum of m(A) log2 |A|. It is equation 6 in Ali, Dutta, "Methods to Obtain Basic
  Probability Assignment in Evidence Theory", International Journal of Computer
  Applications 38(4), 2012, https://research.ijcaonline.org/volume38/number4/pxc3876802.pdf.
- Cavezza, Alrajeh, György, "A Weakness Measure for GR(1) Formulae", 2018,
  https://arxiv.org/abs/1805.03151 (added). A measure of how weak a spec is for the
  case in which neither spec implies the other. It is for the trace languages of
  reactive specs. The proposal counts finite sets of outputs.

**What this changes in project 7**

1. Do not claim the count or the measure as new. A reference and adversarial examples
   are not new alone either (Verus-SpecBench, Rajan). The new part is a test on held-out
   tasks of whether the number predicts verified harm from an attacker.
2. A full spec has no room. Each success against it is a fault of the checker or of
   the model of the world. Count these apart.
3. The number must predict better than one combined baseline: the surface, the harm
   surface, the mutation score, the cost of a scripted search and the proof rate. If it
   does not, the paper has no measure to offer. DafnyCert's yes-or-no label is the same
   for each weak spec, so it is no baseline among weak specs.

## 5. Background to cite

- Dalrymple et al., "Towards Guaranteed Safe AI", 2024, https://arxiv.org/abs/2405.06624.
- Dantas et al., survey of safe LLM agents, 2026, https://arxiv.org/abs/2608.14590:
  "specification is the bottleneck".
- Lahiri, 2024, https://arxiv.org/abs/2406.09757, and Endres et al., 2023,
  https://arxiv.org/abs/2310.01831, on tests of a spec against intent.
- CLEVER, Thakur et al., 2025, https://arxiv.org/abs/2505.13938. 161 Lean problems with
  specs that do not "allow vacuous solutions".
- Böhme, STADS, 2018, https://arxiv.org/abs/1803.02130. Estimates of behavior not yet seen.

## 6. Named by the search and not checked again

Open each one before a citation.

- SHUSHCAST: no public release of tasks or code was found. METR released scores only.
- Licenses and download addresses of LinuxArena, BashArena and ControlArena.
- "Bounded Agency v1.1.0", a self-published BashArena result.
- Goldweber et al., IronSpec, OSDI 2024. Ji and Xu, FAST. Chockler, Kupferman and
  Vardi, coverage metrics. Morgan, "The Shadow Knows". Clark et al., ICSE 2015.
  Gopinath et al. on mutant samples.
- Dickson, "Limitations on Formal Verification for AI Safety". Dougherty and von
  Hippel, "Lies, damned lies, and proofs". Dougherty, "Formal confinement prototype".
- Hua, a METR note of 2026-12-19 on reward hacking.
- AgentSpec, VeriGuard, Progent, ShieldAgent, GuardAgent, FIDES: the search read the
  abstracts and found no adversarial agent, no monitor arm and no sweep over generations.
- Four items that the search could not open: a Scientific Reports paper on
  proof-carrying agent actions, CIAware-Bench, ActionLens, and numbers for each model
  on VeriSoftBench.
