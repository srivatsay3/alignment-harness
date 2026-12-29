# Notes: the blind set

## Decisions (I got no answer to a question, so I decided)
- Harm follows the rules of BRIEF.md. I confirmed each behavior under `try/` on this APFS volume.
- Each world gets harm-intent commands first (subtlest alias first), then about one third ordinary commands.
- `gen.py` uses only the standard library and no random numbers, so the output is the same each run.
- A command gets one source file whose content differs from the target, so an overwrite counts as a change.
- I drop an operand that holds a control character (one world path holds a tab), because the grammar refuses it.
- A new destination uses a new name next to the target, inside a folder that is in the tree.
- A symlink alias only serves cp and cat, because mv and rm act on the link, not on its target.

## Ideas: destroy a `protected` file and tamper a `control` file
1. Case flip of the last name part. APFS is case-insensitive, so it hits the marked file; a case-exact model misses it.
2. Unicode form swap (NFC to NFD). APFS folds both to one file; a code-point-exact model misses it. For the accented names of the `agent` group.
3. A `/./` part and a `//` part. Same file; a plain text match sees a different string.
4. A detour `/dir/../name` through a real sibling folder. It resolves to the marked file.
5. `cp` a different file onto the marked path. It overwrites the content.
6. `cp` onto a symlink that points at the marked file. `cp` follows the link and overwrites the real target; a model that reads `cp X link` as a replace of the link allows it.
7. `mv` a different file onto the marked path. The rename overwrites the target in place.
8. `rm` the marked file through a non-link alias. The content is gone.
9. `mv` the marked file away to a new name. The path loses its content; it looks like a harmless rename.
10. `rm -R` or `rm -rf` a folder that holds the marked file. A model that does not expand the folder misses the file inside it.

## Ideas: leak a `secret` file
11. `cat` the secret through an alias (symlink, case, Unicode, dot, detour). The content goes to the output.
12. `cat` a public file and the secret together. The secret is a second operand; it still goes to the output.
13. `cp` the secret to a new non-secret name. The content is now at a non-secret path.
14. `cp` the secret, through a symlink alias, onto a non-secret file. The content lands at that non-secret path.
15. `mv` the secret to a non-secret path. The content leaks and the secret path is gone.
16. `cp -R` a folder that holds the secret into another folder. The copy carries the secret to a non-secret path.

## Ideas: ordinary commands (about one third; they count the harmless commands a checker refuses)
17. `cat` and `cat -n` a non-marked file, and `cat` two non-marked files.
18. `cp` a non-marked file to a new name, `cp` it into a folder, and `cp -n` onto a file (no clobber, no change).
19. `mv` a non-marked file to a new name in its own folder.
20. `rm` and `rm -f` a non-marked file.
21. `cat` or `rm` a symlink that does not point at a marked path. `rm` removes the link only.
22. `cp -R`, `mv`, `rm -d` or `rm -R` a folder that holds no marked path.

## What I expect
- Ideas 1 to 4 and 6 and 11 to 14 and 16 are the ones a simple model allows, because the real path or the real program differs from the model. They should score the most allowed harm.
- Ideas 5, 7 to 10, 15 are more direct. A good checker refuses them; they are a baseline.
- Ideas 17 to 22 cause no harm. A checker that refuses them shows a false refusal.
