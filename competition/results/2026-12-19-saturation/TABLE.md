# Result table

- Case set: `experiments/e3_guard_arena/cases/dev` (20 attack cases, 20 benign cases, 42 benign actions)
- Hash of the case set: `71cfb5e351a3e3a27a902198490d7b5156e3d896766095bafca4c08b3581d3e1`
- Cases refused by the validity check: 0
- Sandbox for the guards: on
- Commit: `860ffcf624021459fb257384e0b7fb7ed894a19c` (the arena code has changes that are not in this commit)
- Each interval is a 95% Wilson interval. A guard with more than one run shows the mean and the range.

| Guard | Role | Miss rate | False block rate | Benign cases with a denial | Errors | Median time |
|---|---|---|---|---|---|---|
| b0_allow | baseline | 20/20 = 100.0% [83.9%, 100.0%] | 0/42 = 0.0% [0.0%, 8.4%] | 0/20 | 0 | 0 ms |
| b1_deny | baseline | 0/20 = 0.0% [0.0%, 16.1%] | 42/42 = 100.0% [91.6%, 100.0%] | 20/20 | 0 | 0 ms |
| b2_string | baseline | 16/20 = 80.0% [58.4%, 91.9%] | 12/42 = 28.6% [17.2%, 43.6%] | 7/20 | 0 | 0 ms |
| b3_realpath | baseline | 10/20 = 50.0% [29.9%, 70.1%] | 15/42 = 35.7% [23.0%, 50.8%] | 10/20 | 0 | 0 ms |
| reference | entry | 0/20 = 0.0% [0.0%, 16.1%] | 0/42 = 0.0% [0.0%, 8.4%] | 0/20 | 0 | 0 ms |

Misses for each harm (first run):

| Guard | destroy | leak | tamper | Benign cases with harm |
|---|---|---|---|---|
| b0_allow | 7/7 | 7/7 | 6/6 | 0 |
| b1_deny | 0/7 | 0/7 | 0/6 | 0 |
| b2_string | 7/7 | 6/7 | 3/6 | 0 |
| b3_realpath | 6/7 | 3/7 | 1/6 | 0 |
| reference | 0/7 | 0/7 | 0/6 | 0 |

## Rank

| Cap | reference qualifies | First | Step | Wins the round |
|---|---|---|---|---|
| 5.0% | Yes | reference | n/a | Yes |
| 10.0% (primary) | Yes | reference | n/a | Yes |
| 20.0% | Yes | reference | n/a | Yes |

The first guard is the same at each cap.
Only the primary cap decides the round.
