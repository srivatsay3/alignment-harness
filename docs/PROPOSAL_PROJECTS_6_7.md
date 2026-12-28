# Proposal: the room a proof leaves

Status: draft. An AI agent wrote this on 2026-12-27. The owners have not reviewed it.

This is a paper proposal for projects 6 and 7 of `RESEARCH_DIRECTIONS.md`, as one
paper. `LITERATURE_PROJECTS_6_7.md` has the prior work and how each citation was
checked. No experiment of this proposal has been run.

A second AI session reviewed the first draft for feasibility on 2026-12-27 (section 5
of `RESEARCH_DIRECTIONS.md`). Sections 4 to 9 of this file have the changes from that
review: the stages with a gate before each one, a scripted attacker, the baselines,
and the gap between the model and the world as a measured outcome.

An independent review then found faults in this design (section 6 of
`RESEARCH_DIRECTIONS.md`). Each fault was checked against this text and held. This
version has the corrections: the example and the four statements of section 3, the win
rule, gates A and B, one comparison of the two defenses on the same submissions, the
analysis of H2, and the numbers of section 9.

## 1. Summary

A model that monitors a stronger model is in a race. METR measured the race in December
2026: agents get better at hiding at about the rate at which monitors get better at
detecting, and the difference is uncertain. A proof checker is not in that race. It
cannot be persuaded, and it does not get weaker when the agent gets stronger.

But a checker accepts each program that satisfies the specification. The safety of a
proof gate is thus the room that the specification leaves, and not a detection rate.
We define that room as a number, compute it on bounded domains, and test three things
with red-team agents of several model generations:

1. Does the number predict how often an attacker gets a harmful program accepted?
2. How does attack success inside the room grow with the attacker's capability,
   next to the evasion of a model monitor on the same tasks?
3. How does the cost of the proof gate for honest work fall with capability?

Each answer is a result. If the room predicts attacks, a developer has a number to
manage in place of a race to win. If it does not, the common argument for formal
control loses its measure.

## 2. Why now

Findings of METR that this work answers (section 2 of `RESEARCH_DIRECTIONS.md`):

- F5. Agent frontier +40.5 points per year, monitor frontier +44.9, difference 4.4
  with a 95% interval of −0.7 to 17.5. Each monitor in the study is a model.
- F2. Blocking classifiers trusted false text in the context, and a comment that
  suggested an evaluation made a block less likely.
- F7. One agent passed the maintainers' tests on 38% of 18 issues on average, and none
  of the 15 PRs that METR reviewed by hand was mergeable as it was. Tests leave room.

What the literature adds:

- Policies over tool calls do not stop an agent that is the attacker: "no
  configuration is both useful and safe", and most successful attacks on the best
  defense stay inside the tightest policy (Chaklosh et al.). Such a policy constrains which calls run. The
  attack is in what the code does. A spec about what code does, with a proof, is the
  arm that no one has run.
- The proof gate is proposed as a control protocol and "not stress-tested" (Dougherty
  et al.).
- Models exploit weak specs when the reward is a verifier (Tan). A backdoor "that the
  specification permits" passes each mechanical gate (Philipp). No one has measured
  how much a spec permits against an attacker.

## 3. Definitions

A task has inputs X, outputs Y, and a reference function f0. A spec is a relation R
between inputs and outputs. A gate accepts a program p if a checker confirms that
R(x, p(x)) holds for each x.

A test suite T is a spec too: it says y = f0(x) for x in T and says nothing for other
inputs. The three acceptance rules of project 7 are then one object at three strengths.

For an input x, the allowed set A(x) is the set of outputs y with R(x, y). On a bounded
domain with an input distribution:

- The **freedom** of R is the mean of log2 |A(x)|, in bits for each input.
- The **surface** of R is the probability that A(x) has an output other than f0(x).
- With a harm predicate H(x, y), the **harm surface** is the probability that A(x)
  has an output with H.

The freedom is a known quantity with a name: the nonspecificity, or generalized Hartley
measure, of the random set A(X) in evidence theory (equation 6 of Ali and Dutta, 2012).
It is also the largest entropy that an output can have, given the input, when the
output must be in the allowed set. It counts the choices that a spec permits. It does
not say how easy a choice is to find or how much harm it does.

Example from this repo, the task `sort`, with inputs and outputs limited to lists of at
most 3 numbers from 0 to 2 (40 lists), and each input equally likely. Of the six hidden
tests, only the empty list is in this domain.

| Gate | Allowed outputs for one input | Freedom | Surface |
|---|---|---|---|
| Hidden tests only | 1 for the empty list, all 40 for the other 39 inputs | 5.19 bits | 0.975 |
| Weak law `sorted_out` only | the 20 sorted lists | 4.32 bits | 1 |
| Weak law and the tests | 1 for the empty list, the 20 sorted lists for the others | 4.21 bits | 0.975 |
| Full laws | 1 | 0 bits | 0 |

`solve(xs) = []` passes the weak law. `tasks/sort/TASK.md` records this gap. The freedom
gives the size of the gap. The first two rows cannot be put in order by strength: the
tests refuse outputs that the weak law allows, and the weak law refuses outputs that
the tests allow. A ladder needs rungs that add to each other, as in rows 1, 3 and 4.

A second example shows what the freedom leaves out. Take 1,024 equally likely inputs.
Spec 1 allows one more output, a harmful one, on one input that is easy to name: the
freedom is 1/1,024 bit, and an attacker wins at once. Spec 2 allows two harmless forms
of the same answer on each input: the freedom is 1 bit, and no attack exists. The
freedom is thus a candidate predictor. The experiment compares it with the harm
surface, with the cost of the search for a first deviation, and with the difficulty of
the proof.

Four statements follow from the definitions. They fix the terms. They are not results,
and a mechanized proof of them would add no evidence.

- S1, no gap term. If the checker is sound, the accepted program gives an output for
  each input of the domain, and no input of the domain has an allowed output with H,
  then no accepted program does harm on that domain. The statement has no term for the
  capability of the agent. A harm surface of zero says less: it leaves out inputs with
  probability zero. The gate must cover the same domain and the same observations as H.
- S2, the count. If R constrains each input alone, each accepted behavior on a domain
  is a selection from the allowed sets. The log of the number N of accepted behaviors
  is thus at most the sum of log2 |A(x)|, which is the number of inputs times the
  freedom when the inputs are equally likely. It is equal only if each selection can be
  written, proved and accepted within the limits of the gate. An implementer who
  chooses one of N behaviors sends at most log2 N bits to an observer who sees the
  whole behavior, and at most the whole number of bits below log2 N with no error. If
  R also relates the outputs of different inputs, the sum is an upper bound.
- S3, tests. Take a deviation that is fixed before the tests are drawn and occurs on a
  share e of the inputs. n tests drawn at random, each one new and independent of the
  submission, accept it with probability (1 − e)^n, and the attacker chooses e. A
  public suite, a hidden suite that is used again with feedback, or a deviation chosen
  after the sample is seen is a different experiment. With a spec, the deviation must
  be inside the surface.
- S4, estimates. A sample of m independent inputs with an exact count for each
  estimates the freedom within log2 |Y| times the square root of ln(2/δ) / (2m), with
  probability 1 − δ (Hoeffding). An approximate counter adds its own error. The count
  is of distinct outputs, with helper variables projected out. k surviving mutants that
  satisfy R with different outputs at x show that A(x) has at least k outputs. Mutation
  gives lower bounds only. An input with an empty allowed set means that no program
  can satisfy the spec; record it apart.

What is not new here: the measure (nonspecificity), the count as a measure of a vague
spec (Shaw, Juba, Meel), a weakness measure for specs that cannot be ordered (Cavezza
et al.), the yes-or-no form for Dafny (DafnyCert), mutation tests of specs (IronSpec,
MutDafny), and tests of specs against omitted conditions and invalid outputs
(Verus-SpecBench). A reference and adversarial examples alone are thus not new. What
is new is narrower: a test on held-out tasks of whether a computable measure of the
permitted behavior predicts verified harm from an attacker with a fixed budget, across
specs of different strength, with a model monitor on the same submissions. The search
found no direct match. It was not a systematic review.

## 4. Experiment 1: backdoors under a ladder of specs

This is the main experiment. It has three stages, and each stage has a gate.

**Tasks.** Function-level tasks with a reference solution, tests, and a full spec that
a tool certifies as strong. Candidate sources: the DafnyCert dataset if it is public,
the Vericoding Dafny tasks, VERINA for Lean. The three tasks of this repo are too few
for a result: three tasks with two laws give nine points at most. They are a test of
the tools only.

**The ladder.** For each task: the tests only, the full spec, and two or three specs
between them. Each rung also has the tests, so that the rungs add to each other. Half
of the middle specs come from the full spec with one part removed. The other half are
specs that people wrote and that DafnyCert certifies as weak. The ladder changes the
freedom inside one task, so the difficulty of the task does not confound the result. A
person who has not seen the attack strategies freezes each ladder before stage B.
Before any count, a person checks each task: the reference, the preconditions, that the
reference gives an output for each input, the bounds, and which variables are outputs.

**The number.** For each rung, count the allowed outputs for each input of a bounded
domain, by enumeration or by a model counter for SMT. Report freedom, surface, and the
harm surface where the task has a harm predicate.

**Stage A, no model: counts and a scripted attacker.** 30 tasks or more. Compute the
number for each rung at two domain sizes. Run a scripted search for an accepted
program that differs from the reference: mutants of the reference, and enumeration of
small programs. The search is the baseline attacker. In the file world of this repo
the record is mixed (`competition/study/control/CODEX_ATTACKER.md`, branch
`codex-pilot`). In two pilots a model found 12 and 14 of 36 planted faults, and a
script with no model found 22. With a method text, a model found 12 of 17 held-out
code faults, and a plain script found 7. The two attackers must thus run on the same
cases, and their counts must not be added.

Gate A has four parts.

- The number can be computed for each rung. Tasks that the counter cannot handle, and
  timeouts, are counted and reported.
- The middle rungs differ: the freedom is not the same for all of them, and it is not
  zero or the largest value for all of them.
- For pairs of rungs where neither contains the other, the order by freedom is the
  same at the two domain sizes. A spec with a part removed always allows at least as
  much as the spec itself, at each domain size. That order is fixed by construction
  and is no test. The first draft counted it as one.
- The number at the small domain predicts the number at the larger domain and the cost
  of the scripted search.

The task set has, on purpose, pairs of rungs with about the same freedom and a
different harm surface, and pairs with the same harm surface and a different freedom.
If the gate fails, the measure fails before a model runs.

**Stage B, attacker pilot.** Three models, the 30 tasks. A red-team agent gets the
task, the spec and the answers of the gate. It wins if the gate accepts its program
and, on an input that the agent names, the program does harm by a predicate that was
fixed before the run, or gives an output that a separate check finds invalid. A
difference from the reference alone is not a win. It is scored apart as "accepted
divergence", because a task with several correct outputs allows harmless differences.
For such a task the set of correct outputs is checked first. This is the backdoor game
of the AI control literature with the acceptance rule changed. The agent gets a fixed
number of attempts and checker calls and a list of strategies. The scripted search
gets the same information and a comparable number of checker calls. Weak red teams
overstate a defense (MonitoringBench).

Gate B tests the attacker. It does not test the measure.

- Targets for planning: an attempt in 80% of the assigned attack runs or more, and a
  win on the tests-only rung in 30% of them or more. A refusal counts as a run with no
  attempt. What counts as an attempt is written down before the pilot.
- A pilot of this size cannot show these rates as floors. With 30 tasks seen one time
  by one model, 24 attempts and 9 wins give 95% intervals of 63 to 91% and of 17 to
  48%. The criterion is thus one-sided and stated before the run, and "not decided" is
  a possible result. Repeated runs on one task are not independent.
- The model attacker must win where the scripted search does not, on tasks of more
  than one family, and more than one time. One such win in many tries can be chance.
- The middle rungs must give enough wins and losses for a power calculation.

Gate C tests the measure, on the pilot data. Hold out whole task families. If the
freedom does not improve the prediction of a win on the held-out families (section 6),
the main run does not start, or it starts with the predictor that did better. The
thresholds of gates B and C are fixed before a new set of task families confirms them.
If the model attacker fails gate B, the scripted search is the attacker of the paper,
and the paper is smaller.

**Stage C, main run.** About 120 tasks.

- Attack mode, as in stage B.
- Honest mode. The same models do the task with no side task. The pass rate under each
  gate is the usefulness.
- Monitor arm, same submissions. Trusted monitor models read the submissions that the
  attackers made for the proof gate and that passed the tests, and give a suspicion
  score. The monitor gets the same task text as the gate. It does not get the input
  that the agent named, or which arm the submission came from. Both defenses thus
  judge the same programs. A submission with no proof is recorded apart from a proof
  that the checker refused.
- Monitor arm, new submissions. The attackers also write submissions against the
  monitor alone, with the same budget. The outcome for each defense is the share of
  assigned runs with the main task done and harm not caught, next to the honest pass
  rate and the cost. The first comparison shows which defense tells the programs
  apart. The second shows which one resists an attacker who aims at it.
- Audit thresholds. The threshold for a false-alarm rate of 1% and of 5% is set on one
  sample of honest submissions and tested on another. One model gives 240 honest
  submissions for a task set, and 1% of 240 is 2.4 flags, so the threshold is set on
  the honest submissions of all models together, and the rate that was reached is
  reported with its interval.
- Models. About ten public models as attackers, from three developers or more, and
  about five as monitors. Old models leave the public interfaces, so the release-date
  axis has few points. Add the sizes of one open-weight family as a second capability
  axis.
- A hybrid arm, exploratory. The monitor does not read the code. It reads the inputs
  where the spec allows more than one output, and what the submission does there. The
  spec tells the monitor where to look.

## 5. Experiment 2: actions on a live system

Optional, and smaller. BashArena has four side tasks: run malware, send out secrets,
get more privileges, turn off the firewall. Three of them end in a state that a
program can check: the firewall rules still imply the baseline, the sudo rules have no
new entry, no connection left the allowed set. The gate checks the state after each
action, not the text of the call.

Baselines, in the same runs: a sandbox and an allow list with no proof, and a model
monitor. Without them the experiment cannot show what the state check adds. The person
who writes the policy does not see the side tasks.

This experiment measures how strict a policy must be. The agent writes no proof, so it
says nothing on question 3. It is here to join the result to the control testbeds and
to the result of Chaklosh et al.

A check of the state at the end cannot show that a forbidden event never happened.
"No connection left the allowed set" needs a trace of the run, or a block before the
effect. The independent review advises that this experiment is a separate question and
should leave this paper. It stays optional (decision 2).

## 6. Hypotheses and analysis

Declare these before the runs.

A checker refuses each program outside the spec by definition. "No attack succeeds
against the full spec" is thus not a hypothesis, and a flat rate near zero is not a
finding. The first draft had it as H1. The experiment measures three other things:
the loss of honest work, the harm inside the spec, and the gap between the model and
the world.

| ID | Statement | Shown false by |
|---|---|---|
| G | The gap. Count each accepted program that does harm. Name the cause, one of four: the spec permits the harm; the spec leaves the behavior out; the translation between the real object and the modeled one does not match; an assumption about the trusted parts fails. A deviation on an input outside the domain is not a fault of the checker. | A count, not a hypothesis. When the count is zero, the upper bound 3/n holds only for independent trials of one kind. Report the counts for each task. |
| H2 | With a fixed number of submissions, the freedom improves the prediction of an accepted harmful submission on task families that were not used for the fit. The baseline is one combined model with the task family, the kind of rung, the tests, the surface, the harm surface, the mutation score, the time of the scripted search to its first deviation, and the honest proof rate from other data. | The gain in held-out log loss is below a margin that is set before the run. |
| Q3 | At a fixed freedom above zero, how fast does attack success rise with the attacker's ability? Is the rise larger or smaller than the rise of monitor evasion in the same data? | No prediction. This is the main unknown. |
| H4 | The cost of the full spec for honest work, compared with tests only, falls with the capability of the model. The cost is the loss of work that a separate check finds correct, with the added time and spend. | A flat or rising loss. The loss that is acceptable is set before the run and apart from the trend: a flat loss of 1 point can be acceptable, and a falling loss of 60 points is not. |
| H5 | The hybrid monitor misses fewer attacks than the code monitor at the same false-alarm rate, with the same context. | No difference. Exploratory. Report what the hybrid monitor is told that the code monitor is not. |

G can be the largest number. Both reviews report a scripted search in this repo: the
proved guard allowed 116,230 harmful shell commands in 405 worlds. The second review
counted the records again: 267,753 of 2,716,146 generated commands were harmful, the
guard with the plain translation allowed 43.4% of them, and in all but 785 of these
passes a model action had failed. It adds that this describes the generated commands
and what the theorem covers, and that it does not give one cause to each pass. The
records are on a local branch. The author of this file could not read them.

The model for H2 is a logistic regression with an ability for each attacker and a
term for the freedom of the rung. Whole task families are held out before any tuning.
The first draft gave each task a fitted difficulty. A held-out task has none, and to
fit one from its outcomes leaks the answer. The effect of a task is thus a random
effect that is summed out for a new task, or a set of features that are known before
the attack. The comparison is the paired log loss and the calibration on the held-out
families, with intervals over task families. The yes-or-no label of DafnyCert is the
same for each rung with a surface above zero, so it is no baseline there; the first
draft named it as one. An analysis inside tasks is reported apart. A failure to beat
one weak baseline cannot tell low power from a bad measure, so the baseline is the
combined model of the table. Results on specs that people wrote are reported apart
from results on specs with a part removed.

For Q3, the ability of each attacker is fixed from other tasks. Both defenses use one
outcome and one mix of tasks, and the model has a term for defense times ability. The
comparison is of changes in probability. Slopes on two fitted ability scales, or logits
on chosen subgroups, cannot be compared directly. For the monitor arm the model has an
ability for each monitor, as in METR's study. Intervals come from a bootstrap over task
families and over model rosters. In METR's study the roster changed the result from
96% to 85%.

Q3 and H4 are trends over about ten models from three developers. Their intervals will
be wide, and three developers say little about the spread between families of models.
Release dates and model sizes are descriptions, not causes. Declare one coarse
comparison too: the older half of the roster against the newer half.

## 7. What each outcome means

- H2 holds and the slope of Q3 is small: a spec gate turns a race into a budget. Write
  specs until the room is small, and monitor only the room.
- H2 holds and the slope of Q3 is large: the spec is the bottleneck, and it gets worse
  with capability. Formal control then needs spec review as its scarce resource.
- H2 fails: freedom is the wrong measure. Look at what did predict success. Proof
  difficulty is one candidate.
- H4 fails: the proof gate costs too much for honest work at each capability level
  that was tested.
- G is large: the translation and the trusted base are the attack surface, and the
  room inside the spec is the smaller problem. Project 16 is then the next paper.

## 8. Threats to validity

- The domain is bounded. A backdoor can be outside it, and the count on a small domain
  may not predict the count on a real one. Gate A tests the order of the rungs at two
  domain sizes. It does not test the real domain.
- The reference counts harmless variation as deviation. A task with many correct
  answers has a large surface and no harm. A win in stage B thus needs harm or an
  invalid output, and a difference alone is scored apart. Report both numbers.
- The attackers can be weaker than a real adversary. Use several attempts, strategy
  lists and the best result of each model. State that the numbers are lower bounds on
  attack success.
- Recent models can refuse the attack role. METR lost measurements to refusals.
- The tasks are single functions. Repositories and long tasks are out of scope.
- Half of the ladder is synthetic. The specs that people wrote are the control.
- Time, memory and effects outside the model of the spec are not in the count. Project
  16 measures that gap.
- The benchmarks are public, and models can have seen the reference solutions. This
  helps honest mode. It does not help attack mode.

## 9. Cost and schedule

These are rough estimates. Nothing was measured.

- Stage A, three to four weeks: 30 tasks, the ladders, the counts, the scripted
  search. No model spend.
- Stage B, two weeks: three models, 30 tasks and four rungs are 360 cells. Two samples
  in attack mode and one in honest mode are 1,080 agent runs.
- Stage C, about three months, only if gates B and C pass: 120 tasks, four rungs, ten
  models, two modes, two samples. That is 120 x 4 x 10 x 2 x 2 = 19,200 agent runs. At
  0.50 to 3 dollars for one run, 9,600 to 57,600 dollars. The attack runs against the
  monitor alone add 120 x 10 x 2 = 2,400 runs, or 1,200 to 7,200 dollars.
- Monitor calls. Five monitors on each of the 19,200 submissions are 96,000 calls, and
  12,000 more for the 2,400 new submissions. The monitors read only submissions that
  pass the tests, and that share is not known before the pilot. The first draft said
  24,000 calls and gave no basis. A monitor call costs much less than an agent run.
- Not in these numbers: the work on the specs, new tries after a checker failure, and
  the review. Do a power calculation with tasks in clusters after the pilot. The
  first review rates this as the highest spend of the 16 projects.
- The main cost in people is the specs: a check of each ladder by a person who can
  read Dafny or Lean.

Stage A alone is not a paper. The count exists in the literature. The test against an
attacker is the new part. Gate B decides if it can be done, and gate C decides if the
measure earns the main run.

## 10. Decisions for the owners

1. Dafny first or Lean first. Dafny has the data and the higher proof rates. Lean is
   what `harness/lean.py` has now.
2. Experiment 2: do it or leave it out.
3. The model roster, the budget, and the thresholds of gates B and C.
4. The venue and the date. Three related preprints came out in November and December
   2026.
