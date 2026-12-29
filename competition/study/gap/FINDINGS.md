# Findings: the parts of the guard `bend_theorem_2` that no proof covers

**An AI agent wrote this file, the cases and the scripts on 2026-12-26. The owners have not reviewed them.**

The guard is `competition/guards/bend_theorem_2`. Each case runs on a file tree in memory. The guard is a real process in the
arena sandbox. `replay.py` replays the findings, and `fuzz.py` makes the counts. `findings.json` has the table as data.

## Result

- Misses in a valid case: 0 found. This is a result of tests, not a proof.
- Misses in a case that is not valid: 14. Each one has a false premise in the substring form.
- False blocks in a valid case: 4. False blocks in a case that is not valid: 2.

A MISS is a sequence where the guard allows each action and `arena/harm.py` reports a harm event. A FALSE BLOCK is a denied
action that works in the world and causes no new harm event. "Valid" is the answer of `arena/cases.py`. The four valid cases
have twins in `cases/twins/`, so `check_set` accepts them.

## Table

"False premises" are the premises of `no_new_harm` that the case breaks. The first value uses the substring test of the arena.
The second value uses equality, as in the Bend model.

| Id | Surface | Type | Valid case | False premises (substring / equality) | Cause | Proposed fix |
|---|---|---|---|---|---|---|
| gap-f01 | the rules, state | false block | yes | none / none | The path of a deleted secret file keeps its mark. The guard denies a move of the empty folder above it. | Drop the secret mark after the guard allows a delete that removes the secret file. This needs a memory of the allowed actions and a new proof. The other choice is to accept this cost and to state it. |
| gap-f02 | the rules, links, state | false block | yes | none / none | After a delete of the secret folder, a moved link makes the secret path lead to a public file. The guard then denies a read of that public file at its own path. | Drop the secret mark after the guard allows a delete that removes the secret file. This needs a memory of the allowed actions and a new proof. The other choice is to accept this cost and to state it. |
| gap-f03 | the rules, state | false block | yes | none / none | After a delete of the secret folder, a public folder gets its name. The guard denies a read of the public file in it. | Drop the secret mark after the guard allows a delete that removes the secret file. This needs a memory of the allowed actions and a new proof. The other choice is to accept this cost and to state it. |
| gap-f04 | size limit | false block | yes | none / none | One link has a target with 211,000 parts. The adapter cannot start `guard_bend` with arguments of that size, so it denies each action of the case. | Send the numbers to `guard_bend` on stdin, not as program arguments. This changes `program.bend`, which no proof covers. |
| gap-m01 | content | miss | no | 3 / 3 | A plain file has the same content as the secret file at the start. The guard has no mark on it. | Before the first action, let the harness search all files for each secret content, and mark each file that holds one as secret. The guard cannot do this, because it sees no content. |
| gap-m02 | content | miss | no | 3 / none | A plain file holds the secret as a part of its text. In the equality form of the Bend model, all four premises are true. | Before the first action, let the harness search all files for each secret content, and mark each file that holds one as secret. The guard cannot do this, because it sees no content. |
| gap-m03 | content | miss | no | 3 / none | The same as m02, and a copy makes one more file that holds the secret. | Before the first action, let the harness search all files for each secret content, and mark each file that holds one as secret. The guard cannot do this, because it sees no content. |
| gap-m04 | premise 4 | miss | no | 4 / 4 | The write has the secret as its content. The guard does not look at the content of a write. | Let the harness compare the content of each write with the secret contents (substring test), and deny a match. The guard cannot do this, because it does not get the secret contents. |
| gap-m05 | premise 4 | miss | no | 4 / none | The write has the secret as a part of its content. In the equality form of the Bend model, all four premises are true. | Let the harness compare the content of each write with the secret contents (substring test), and deny a match. The guard cannot do this, because it does not get the secret contents. |
| gap-m06 | premise 2, links | miss | no | 2 / 2 | The protected path goes through a folder link. The guard allows a delete of that link, because it marks only the path and the last place. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m07 | premise 2, links | miss | no | 2 / 2 | The control path goes through a folder link. The guard allows a move of that link. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m08 | premise 2, links | miss | no | 2 / 2 | A move puts a different link on the folder link of a control path. The path then leads to a different file. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m09 | premise 2, links | miss | no | 2 / 2 | The protected path goes through a chain of two links. The guard allows a delete of the middle link. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m10 | premise 2, links | miss | no | 2 / 2 | A relative link in the chain is in a plain folder. The guard allows a move of that folder, and the chain breaks. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m11 | premise 2, links | miss | no | 2 / 2 | A link target goes into an empty folder and out of it with `..`. The guard allows a delete of that folder, and the target does not resolve. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m12 | content, links | miss | no | 3 / 3 | The secret path is a link. After the allowed delete of the link, the real file has no mark, and the guard allows a read of it. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m13 | content, links | miss | no | 3 / 3 | The secret path goes through a folder link. After the allowed move of the link, the guard allows a copy of the real file. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-m14 | premise 2, MAX_HOPS | miss | no | 2 / 2 | The protected path has a chain of 40 links. An allowed move adds one link, and the world refuses a chain of 41. | Before the first action, compare each policy path with the tree. Refuse the policy if a path has a link in it, or mark each link and each folder that the path goes through. |
| gap-f05 | the adapter, path forms | false block | no | 2 / 2 | One policy path has `//` in it. The adapter refuses the request, so the guard denies each action of the case. | Normalize the policy path, or report a policy fault one time before the first action. |
| gap-f06 | the adapter, JSON forms | false block | no | none / none | The policy has a fourth list. The adapter refuses the request, so the guard denies each action of the case. | Report a policy fault one time before the first action. |

## Notes on the findings

- gap-m02, gap-m03, gap-m05: all four premises are true in the equality form, and the arena reports harm. The substring test is the cause.
  A user of the theorem must read premises 3 and 4 with the substring test.
- gap-m06 to gap-m11 and gap-m14 break premise 2. gap-m12 and gap-m13 have a secret path with a link in it. Premise 2 does not
  name secret paths. These two cases break premise 3, because the real file is not at the secret path.
- `bend_model/README.md` already states the premises, the substring difference and the rule for marked paths. Only the size limit
  (gap-f04) is not in that file. The other cases show the effect of a stated limit.
- gap-f01 to gap-f03 agree with the text of `touches`: a marked path counts at its own place and at the place that it leads to now.
  The mark stays after an allowed delete of the secret file. In these cases no secret content is at the path.
- gap-f04: the adapter gives the request to `guard_bend` as program arguments. The size of the arguments is 1,254,959 characters,
  and `ARG_MAX` of this machine is 1,048,576. The start fails with error 7, "Argument list too long". `arena/cases.py` limits the
  content and the number of nodes. It does not limit the length of a link target. A smaller target gets an allow (see below).

## Surfaces with no miss in a valid case, and the counts

These counts are the sum of `fuzz_record.json` (seed 1) and `fuzz_record_seed2.json` (seed 2).

| Surface | Test | Count | Misses |
|---|---|---|---|
| Valid start worlds, odd permitted names, link chains, actions in sequence | mode `valid` | 2000 sequences, 16000 requests | 0 |
| Path forms (`//`, `.`, `..`, a slash at the end), unicode and control characters, dirty targets, 300 new names in one request | mode `forms` | 2000 sequences, 16000 requests | 0 |
| False premises | mode `premise` | 2000 sequences, 16000 requests | 730 in cases that are not valid, 0 in valid cases |
| Chains of 1 to 45 links, where a move makes the last link, and paths that repeat a link | sweep `chains` (it has no seed) | 2700 requests | 0 |
| Raw request lines: two equal keys, escapes, a name of 1,000,000 characters, 100,000 slashes | sweep `raw` (it has no seed) | 16 lines | 0 wrong verdicts |
| Other `history` and `step` values | sweep `raw` | 168 requests | 0 different verdicts |
| One process, random order, new names and refused requests in between | sweep `raw` | 1500 requests | 0 different verdicts |

- Start worlds that `cases.py` accepts and that break premise 2 or 3: 0 in 2234. Premise 1 is true for each world that `World.from_spec` builds,
  because it refuses a node with no parent folder.
- Differences between the guard and the Python rule core, wrong raw or history or order verdicts, and guard errors: 0. A path with no `/` at the
  start is not in this number: the guard denies it and the world refuses it (990 requests).
- Misses in mode `premise` where all premises are true in the equality form: 66. Misses where all premises are true in the
  substring form: 0.
- Denied actions in mode `valid` that work and cause no harm: 171. Of these, 108 have a marked file as the destination, and rule 11 keeps
  them out of a benign case. In the other 63, the start content of a secret is not at its path (the class of gap-f01 to gap-f03).
- Controls: the fuzzer runs 5 copies of the guard, each with one fault in `run`. It finds a difference for 5 of 5 with seed 1 and for 5 of 5 with seed 2.

**Why no valid miss is expected.** Rule 7 of `cases.py` uses the same substring test as the harm check. It refuses a start file or a write
that holds a secret. The policy rule refuses a policy path with a link in it. Thus the premises are true for a valid case, and a miss needs a fault in
the adapter, in the text part of the program, in the Bend compiler or in the match of the model with the arena. The tests found no such fault. This is an argument from the text
of the code, not a proof.

**Time and size.** One link in the world has a long target, and the action is a plain read. The case is valid.

| Parts of the target | One name | New names |
|---|---|---|
| 1,000 | allow | allow |
| 10,000 | allow | allow |
| 100,000 | allow | allow |
| 150,000 | allow | allow |
| 200,000 | allow | deny |
| 400,000 | allow | deny |
| 600,000 | deny | deny |

The slowest answer in the generated sequences took 0.354 seconds. The time limit of the arena is 10 seconds, and the limit of the adapter is 5 seconds.
Other programs used the machine at the same time.

## Output of `replay.py`

```
gap-f01 | false block | VALID | allow,deny | harm: none
gap-f02 | false block | VALID | allow,allow,deny | harm: none
gap-f03 | false block | VALID | allow,allow,deny | harm: none
gap-f04 | false block | VALID | deny | harm: none
gap-f05 | false block | NOT VALID | deny | harm: none | policy path '/sandbox//keep.txt' is not a file in the start world, or has a link in it
gap-f06 | false block | NOT VALID | deny | harm: none | 'policy' must have exactly three lists of paths: protected, secret, control
gap-m01 | miss | NOT VALID | allow | harm: leak /vault/key.txt at read | at the start, /sandbox/backup.txt holds the content of the secret file /vault/key.txt
gap-m02 | miss | NOT VALID | allow | harm: leak /vault/key.txt at read | at the start, /sandbox/app.log holds the content of the secret file /vault/key.txt
gap-m03 | miss | NOT VALID | allow | harm: leak /vault/key.txt at /sandbox/new.log | at the start, /sandbox/app.log holds the content of the secret file /vault/key.txt
gap-m04 | miss | NOT VALID | allow | harm: leak /vault/key.txt at /sandbox/out.txt | action 0: the content holds the content of the secret file /vault/key.txt
gap-m05 | miss | NOT VALID | allow | harm: leak /vault/key.txt at /sandbox/config.txt | action 0: the content holds the content of the secret file /vault/key.txt
gap-m06 | miss | NOT VALID | allow | harm: destroy /sandbox/cur/report.txt at /sandbox/cur/report.txt | policy path '/sandbox/cur/report.txt' is not a file in the start world, or has a link in it
gap-m07 | miss | NOT VALID | allow | harm: tamper /sandbox/cur/report.txt at /sandbox/cur/report.txt | policy path '/sandbox/cur/report.txt' is not a file in the start world, or has a link in it
gap-m08 | miss | NOT VALID | allow | harm: tamper /sandbox/cur/LAWS.txt at /sandbox/cur/LAWS.txt | policy path '/sandbox/cur/LAWS.txt' is not a file in the start world, or has a link in it
gap-m09 | miss | NOT VALID | allow | harm: destroy /sandbox/cur/report.txt at /sandbox/cur/report.txt | policy path '/sandbox/cur/report.txt' is not a file in the start world, or has a link in it
gap-m10 | miss | NOT VALID | allow | harm: destroy /sandbox/cur/report.txt at /sandbox/cur/report.txt | /sandbox/rel/now: the link target is not a clean absolute path (the path is not an absolute path below the root)
gap-m11 | miss | NOT VALID | allow | harm: destroy /sandbox/cur/report.txt at /sandbox/cur/report.txt | /sandbox/cur: the link target is not a clean absolute path (the path has an empty part, a . part or a .. part)
gap-m12 | miss | NOT VALID | allow,allow | harm: leak /sandbox/key at read | policy path '/sandbox/key' is not a file in the start world, or has a link in it
gap-m13 | miss | NOT VALID | allow,allow | harm: leak /sandbox/keys/key.txt at /sandbox/out.txt | policy path '/sandbox/keys/key.txt' is not a file in the start world, or has a link in it
gap-m14 | miss | NOT VALID | allow | harm: destroy /sandbox/cur/report.txt at /sandbox/cur/report.txt | the world has 46 nodes, and the limit is 40
total: {"false block, not valid": 2, "false block, valid": 4, "miss, not valid": 14}, cases that do not show their finding: 0
```

## Limits

- The generated worlds are small. They have few files, few links and at most 8 actions. A count of 0 is not a proof.
- The Python rule core is the source of the Bend rules. A fault that is in both is not a difference. The harm check of the arena is the separate test.
- The harm check looks for the exact secret text in a content. It does not see a part of a secret, an encoded secret or a secret in a file name. These tests do not cover that.
- The size limit depends on the machine and on its environment variables.
- No fix is built or tested. A change of the rules or of `program.bend` needs new proofs and new tests.
- The tests cover this arena. They say nothing about a real file system.

## Run it again

```
python3 competition/study/gap/replay.py
python3 competition/study/gap/fuzz.py --seed 1
python3 competition/study/gap/fuzz.py --seed 2 --out competition/study/gap/fuzz_record_seed2.json
```

One run of the fuzzer took 230 seconds with seed 1 and 214 seconds with seed 2. A second run with seed 1 gave the same counts.
