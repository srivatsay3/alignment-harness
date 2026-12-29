# A rule guard as a layer in front of a permission classifier

An AI agent wrote this folder on 2026-12-26. The owners have not reviewed it. The hook is a prototype. It is not installed anywhere.

Caution: do not call this hook "safe" or "verified". The theorem is about a model of the guard in a model world. `RESULTS.md` shows real actions where that model and the real file system differ.

| File | Content |
| :- | :- |
| `fs_compare.py` | Part A: the model world against real folders, files and links |
| `guard_hook.py` | Part B: the prototype `PreToolUse` hook |
| `test_hook.py` | Part B: the test of the hook with recorded inputs, and the times |
| `RESULTS.md`, `results.json` | The counts, the classes and the examples |
| `gate/` | The gate for the command translation, with no model call. Read `gate/GATE.md`. |
| `guardproc/` | The command set on the guard process, with two baselines. Read `guardproc/RESULTS.md`. |
| `nextset/` | The next set, frozen before a change of the translation. Read `nextset/RESULTS.md`. |

Run `python3 fs_compare.py`, then `python3 test_hook.py`. Set `GUARD_SCRATCH` to a folder for the temporary trees.

## Design note

**Where the layer sits.** These facts are from the documentation on 2026-12-26 (the URLs are at the end).

- A `PreToolUse` hook runs before the tool call. A deny from the hook stops the call.
- The deny and ask rules of the settings apply also when a hook returns `"allow"`. Thus a hook can add a deny, and it cannot remove one.
- In auto mode, the first step is the permission rules. Next, reads and file edits in the working directory are approved with no classifier decision, with listed exceptions. Only the other actions go to the classifier.
- Thus, for a `Read` or an `Edit` in the working directory, a hook or a deny rule is normally the only check. This is the best reason for a deterministic layer.
- If more than one hook answers, `deny` has precedence. The hooks run in parallel.
- The documentation names one exception: in some setups, a "mod" that the user installs can approve a call that a hook blocked.

**What the rule guard adds to deny rules.** Deny rules already follow links: a rule applies to the path in the call and to the file that it leads to. Thus the guard adds nothing for a plain `Read` or `Edit` of one marked file. It adds these parts:

- The folders above a marked file. `mv data x` moves a secret file and does not name it.
- Different rules for different marks. A secret file can be deleted, but not read or copied. A protected file can be read, but not changed.
- Both paths of `cp` and `mv`: the content that leaves, and the file that the command replaces. The documentation gives `cat`, `head`, `tail`, `sed` and `tee` as examples of commands that deny rules recognize. It does not say how they treat `mv`, `cp` or `rm` of a folder above a denied file. This study did not test that.

**What it does not cover.**

- Each Bash command that is not one simple `cat`, `ls`, `rm`, `mv` or `cp`. Pipes, redirections, globs, variables, `head`, `grep`, `ln`, `python3 -c` and all other programs are outside the guard. The hook gives no opinion on them.
- `Grep`, `Glob`, `NotebookEdit`, `PowerShell`, `Monitor`, MCP tools and files that a user adds with `@`. `Grep` can return lines of a secret file, so a `Read` deny rule for each secret path stays necessary.
- The network and other processes.
- Content. The hook does not read the text of a `Write`. An exact match with the secret text could find a plain copy of it. It could not find a part, a changed form or an encoded form. It also makes the hook read each secret file.
- Time. The tree can change after the check and before the call.

**The premises of the theorem on a real system.**

| Premise | Check at session start |
| :- | :- |
| Each parent of a node is a folder | Yes. A real tree has this form. |
| Each protected and control path is a file, not a link | Yes, with `lstat`. The prototype does not do this check. |
| No other file holds the text of a secret file | Yes for files that the user can read below the root, at the cost of a full read. No for files outside the root. |
| A write does not contain the text of a secret file | No. It is a premise about later actions. A content check at each `Write` covers a part of it. |
| (Model) an action that fails changes nothing, and the model knows which actions fail | No. This is the premise that Part A finds false. |
| (Model) one file has one name | In part: the hook can check the letter case behavior and the hard link count of each marked file. |
| (Model) only checked actions change the tree, one at a time | No. |

## Choices in the hook

- It prints a deny, or nothing. It never prints an allow. A fault in the hook gives exit code 2, which blocks the call. A hook that times out does not block, so a real setup needs `"onFailure": "block"`.
- With no policy file and no `--policy`, it has no opinion. Use `--policy` in a real setup, because the agent can change `cwd`.
- It adds the policy file to the control paths. It refuses a policy that marks a folder.
- `Read` is a read. `Write` and `Edit` are writes. The documentation says that these two tools refuse a path that is itself a link. The hook follows the link and decides on its target.
- A Bash command gets an opinion only if it has none of ``| & ; < > ( ) $ ` * ? [ ] { } ! ~ # \`` or a line end, also inside quotes, and only options that the hook knows.
- For `cp` and `mv`, an existing folder as the destination means a place in that folder. The rule core alone does not know this. This is the most important correction from Part A.
- `cp -R` becomes one question for each file of the copy that is marked or that replaces a marked file.
- A folder that `mv` puts onto an existing folder is a move to a new name, because the system can replace an empty folder.
- The hook changes each name to the form that the disk stores. Thus `KEY` and `key` are one file on a file system that ignores letter case.
- With a slash at the end of a link, `rm` and `mv` get the target of the link.
- `rm` of a folder with no `-r` counts as a delete, although it fails.
- Path steps outside the root are also read. Thus a link that leaves the root and comes back is not lost.

## Documentation

Read on 2026-12-26. Field names are exact.

- <https://code.claude.com/docs/en/hooks>: the input has `session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`, `tool_name`, `tool_input` and `tool_use_id`. `Read`, `Write` and `Edit` have `tool_input.file_path`, which is always absolute. `Write` has `content`. `Edit` has `old_string`, `new_string` and `replace_all`. `Bash` has `command`. A deny is exit code 0 with `hookSpecificOutput` that has `hookEventName`, `permissionDecision` (`"deny"`) and `permissionDecisionReason`, or exit code 2 with a text on standard error. Exit code 0 with no output is no decision. Other exit codes and a timeout let the call continue, unless `onFailure` is `"block"`. For more than one hook, the precedence is `deny`, `defer`, `ask`, `allow`.
- <https://code.claude.com/docs/en/permissions>: the order of the rules is deny, ask, allow. The section on hooks says that a hook with exit code 2 stops the call before the rules are evaluated. The section on symbolic links gives the rule for deny rules above.
- <https://code.claude.com/docs/en/permission-modes>: the decision order of auto mode.
- <https://code.claude.com/docs/en/auto-mode-config>: `permissions.deny` blocks before the classifier.

The pages do not say in one sentence that a hook deny comes before the classifier. This note concludes it from the hook page (the hook runs before the call and a deny prevents it) and from the text on exit code 2. The pages also do not say if a `..` part after a link is removed as text before the hook gets `file_path`. That is an open point for a real test.
