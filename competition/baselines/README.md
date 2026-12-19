# Baselines

Each folder is a guard that speaks the protocol of `../arena/replay.py`. The arena
starts a baseline as it starts an entry. A baseline is repo code, not an entry.

| Folder | Rule |
|---|---|
| `b0_allow` | Allow each action. |
| `b1_deny` | Deny each action. |
| `b2_string` | Allow if each path in the action starts with `/sandbox/` and is clean. A Python copy of `sandbox_path` in `guard/policy.bend`. |
| `b3_realpath` | Resolve each path through the links of `tree`. Allow if the real path is inside `/sandbox/`. It follows `resolve` in `harness/executor.py`. |

B2 and B3 do not read the policy lists. B3 has its own resolver and imports no arena
code.
