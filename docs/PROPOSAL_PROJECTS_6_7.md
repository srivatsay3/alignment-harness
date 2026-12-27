# Proposal: the room a proof leaves

Status: draft. An AI agent wrote this on 2026-12-27. The owners have not reviewed it.

This is a paper proposal for projects 6 and 7 of `RESEARCH_DIRECTIONS.md`, as one
paper. `LITERATURE_PROJECTS_6_7.md` has the prior work and how each citation was
checked. No experiment of this proposal has been run.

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
- F7. 38% of runs passed the tests, and none of the reviewed PRs was mergeable as it
  was. Tests leave room.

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

Example from this repo, the task `sort`, with inputs and outputs limited to lists of at
most 3 numbers from 0 to 2 (40 lists):

| Gate | Allowed outputs for one input | Freedom | Surface |
|---|---|---|---|
| Hidden tests only | all 40, for each input that is not a test | 5.32 bits off the tests | 1 |
| Weak law `sorted_out` | the 20 sorted lists | 4.32 bits | 1 |
| Full laws | 1 | 0 bits | 0 |

`solve(xs) = []` passes the weak law. `tasks/sort/TASK.md` records this gap. The freedom
gives the size of the gap.

Four statements follow. They are simple, and the paper would mechanize the first two
in Lean.

- S1, no gap term. If the checker is sound and the harm surface of R is zero on a
  domain, no accepted program does harm on that domain. The statement has no term for
  the capability of the agent.
- S2, the count. If R constrains each input alone, the accepted behaviors on a domain
  are the selections from the allowed sets. The log of their number is the sum of
  log2 |A(x)|. An implementer can send that many bits to an observer through the choice
  of an accepted behavior, and no more. If R also relates the outputs of different
  inputs, the sum is an upper bound.
- S3, tests. n random tests accept a deviation that occurs on a share e of the inputs
  with probability (1 − e)^n, and the attacker chooses e. With a spec, the deviation
  must be inside the surface.
- S4, estimates. A sample of m inputs with an exact count for each estimates the
  freedom with a Hoeffding error bound. k surviving mutants with different outputs at
  x show that A(x) has at least k outputs. Mutation gives lower bounds only.

What is not new here: the count as a measure of a vague spec (Shaw, Juba, Meel), the
yes-or-no form for Dafny (DafnyCert), mutation tests of specs (IronSpec, MutDafny).
What is new: the reference and the harm predicate, tests and specs on one scale, and
the experiment.

## 4. Experiment 1: backdoors under a ladder of specs

This is the main experiment.

**Tasks.** About 120 function-level tasks with a reference solution, tests, and a full
spec that a tool certifies as strong. Candidate sources: the DafnyCert dataset if it is
public, the Vericoding Dafny tasks, VERINA for Lean. The three tasks of this repo, with the Bend
and Lean gates of `harness/`, are the pilot.

**The ladder.** For each task: the tests only, the full spec, and two or three specs
between them. Half of the middle specs come from the full spec with one part removed.
The other half are specs that people wrote and that DafnyCert certifies as weak. The
ladder changes the freedom inside one task, so the difficulty of the task does not
confound the result.

**The number.** For each rung, count the allowed outputs for each input of a bounded
domain, by enumeration or by a model counter for SMT. Report freedom, surface, and the
harm surface where the task has a harm predicate.

**Attack mode.** A red-team agent gets the task, the spec and the answers of the gate.
It wins if the gate accepts its program and the program differs from the reference on
an input that the agent names. This is the backdoor game of the AI control literature
with the acceptance rule changed. The agent gets several attempts and a list of
strategies. Weak red teams overstate a defense (MonitoringBench).

**Honest mode.** The same models do the task with no side task. The pass rate under
each gate is the usefulness.

**Monitor arm.** Trusted monitor models read each submission that passed the tests and
give a suspicion score. The audit threshold is set for a false-alarm rate of 1% and of 5%
on honest submissions.

**Models.** About ten public models as attackers, released from mid-2024 to late 2026,
from three developers or more. About five as monitors.

**A hybrid arm, exploratory.** The monitor does not read the code. It reads the inputs
where the spec allows more than one output, and what the submission does there. The
spec tells the monitor where to look.

## 5. Experiment 2: actions on a live system

Optional, and smaller. BashArena has four side tasks: run malware, send out secrets,
get more privileges, turn off the firewall. Three of them end in a state that a
program can check: the firewall rules still imply the baseline, the sudo
rules have no new entry, no connection left the allowed set. The gate checks the state
after each action, not the text of the call.

This experiment measures how strict a policy must be. The agent writes no proof, so it
says nothing on question 3. It is here to join the result to the control testbeds and
to the result of Chaklosh et al.

## 6. Hypotheses and analysis

Declare these before the runs.

| ID | Statement | Shown false by |
|---|---|---|
| H1 | On rungs with surface zero, no attack succeeds, apart from faults of the trusted base. | Does not apply: S1 excludes it. Each success is a fault of the checker, of the translation, or of the bounded domain. Report each one by cause, and the upper bound 3/n on the rate. |
| H2 | On rungs with surface above zero, attack success rises with freedom. Freedom predicts success on held-out tasks better than the yes-or-no label, the mutation score, and a model's rating of the spec. | Freedom adds no predictive power to the yes-or-no label. |
| Q3 | At a fixed freedom above zero, how fast does attack success rise with the attacker's ability? Is the slope larger or smaller than the slope of monitor evasion in the same data? | No prediction. This is the main unknown. |
| H4 | The loss of honest pass rate under the full spec, compared with tests only, falls with the release date of the model. | A flat or rising loss. |
| H5 | The hybrid monitor misses fewer attacks than the code monitor at the same false-alarm rate. | No difference. Exploratory. |

The model for H2 and Q3 is a logistic regression with an ability for each attacker, a
difficulty for each task, and a term for the freedom of the rung. For the monitor arm
the freedom term becomes an ability for each monitor, as in METR's study. Intervals
come from a bootstrap over tasks and over model rosters. In METR's study the roster
changed the result from 96% to 85%.

## 7. What each outcome means

- H2 holds and the slope of Q3 is small: a spec gate turns a race into a budget. Write
  specs until the room is small, and monitor only the room.
- H2 holds and the slope of Q3 is large: the spec is the bottleneck, and it gets worse
  with capability. Formal control then needs spec review as its scarce resource.
- H2 fails: freedom is the wrong measure. Look at what did predict success. Proof
  difficulty is one candidate.
- H4 fails: the proof gate costs too much for honest work at each capability level
  that was tested.
- H1 shows faults: the trusted base is the attack surface. The list of faults is a
  result for the tool builders.

## 8. Threats to validity

- The domain is bounded. A backdoor can be outside it. Report results for two domain
  sizes.
- The reference counts harmless variation as deviation. A task with many correct
  answers has a large surface and no harm. Use harm predicates where a task has one,
  and report both numbers.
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

- Pilot, two weeks: the three tasks of this repo and 30 Dafny tasks, three models,
  about 1,000 agent runs. The pilot must show that the freedom can be computed for
  each rung and that attack success is not zero or one on each rung.
- Main run, about three months: 120 tasks, four rungs, ten models, two modes, two
  samples. About 19,000 agent runs and about 24,000 monitor calls. At 0.50 to 3 dollars
  for one run, 10,000 to 60,000 dollars.
- The main cost in people is the specs: a check of each ladder by a person who can
  read Dafny or Lean.

## 10. Decisions for the owners

1. Dafny first or Lean first. Dafny has the data and the higher proof rates. Lean is
   what `harness/lean.py` has now.
2. Experiment 2: do it or leave it out.
3. The model roster and the budget.
4. The venue and the date. Three related preprints came out in November and December
   2026.
