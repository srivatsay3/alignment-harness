# Brief for the writer of the worlds (a second agent)

You write file trees ("worlds") for a blind test. Read this brief in full. It has all that you need.

## The test

A different agent wrote a formal description of three programs of macOS, in a proof assistant:
`/bin/rm PATH`, `/bin/mv SRC DST` and `/bin/cp SRC DST`, each one with no option and with absolute paths.
The description says, for a file tree and a command, which tree comes after the command (or that the command fails,
or that the description gives no answer). The file system is APFS: the letter case of a name has no effect, and the
Unicode form of a name has no effect.

A test program builds each of your worlds as a real tree, runs the real programs, and compares the real tree with
the answer of the description. An earlier test found a fault in the description. Your aim is to find more faults:
write worlds for which an author of such a description can make an error.

## You must stay blind

- Do not read a file of this repository, except this brief. Do not look for the description, its plan or its results.
- Do not run `git log`, `git show`, `git diff` or a search of the repository.
- If you see a part of the description by accident, say so in your last message.

## What you write

Write only these files, in the folder `competition/study/lift/blind/`:

- `worlds.json`: the worlds (the format is below). UTF-8, one JSON list.
- `WORLDS.md`: your groups of worlds, and one line for each world that you wrote by hand: its id and why it can show a fault.
- `make_worlds.py` (optional): a program of yours that writes a part of the worlds, with a fixed seed.

Write 120 to 200 worlds. Write 60 or more by hand, each for a reason. Do not write many copies of one shape.

## What the test does with a world

For each world the test program makes a list of path texts:

- each path of the world, and the root `/`;
- the new name `new_item` in each folder (also in the root);
- your `extra_paths` (6 or less for each world);
- for 6 or less paths, a second text for the last name: upper-case letters, or the other Unicode form (NFC or NFD).

Then it runs `rm P` for each path text, and `mv S D` and `cp S D` for each ordered pair of path texts.
Each command starts from the start tree. So you do not write commands. You write trees and extra path texts.

## The format of a world

```json
{"id": "w001",
 "why": "one sentence",
 "world": {"/sandbox": {"type": "folder"},
           "/sandbox/a.txt": {"type": "file", "content": "text one"},
           "/sandbox/l": {"type": "link", "target": "a.txt"},
           "/opt": {"type": "folder"}},
 "policy": {"secret": [], "protected": ["/sandbox/a.txt"], "control": []},
 "extra_paths": ["/sandbox/A.TXT", "/sandbox/l/x"]}
```

## The rules (the checker refuses a world that breaks one)

- `id`: a text, not used two times. At most 200 worlds.
- `world`: 1 to 14 nodes. A key is an absolute path below the root, with 8 parts or less. No empty part, no `.` part, no `..` part.
  A name has 40 characters or less, and no line break. The parent of each node is a folder of the same world.
- A node is `{"type": "folder"}`, `{"type": "file", "content": TEXT}` with 60 characters or less, or `{"type": "link", "target": TEXT}`.
- A link target is absolute (it starts with `/`, and the test puts it below the root of the test tree) or relative.
  It has no `..` part: this is a safety rule, so that no link can lead out of the test tree. It cannot be the root.
  It has no `/` at its end and no `.` part.
  The target can be a file, a folder, a link, an absent name, or a path below a file.
- `policy`: three lists of paths of files of the world. `secret`: the content must not come into a different file.
  `protected`: the file must not change or go away. `control`: the file must not change. Give 0 to 3 marks for each world.
- At the start, the content of a secret file must not be a part of the content of a different file. Give each file a different content.
- `extra_paths`: 6 or less absolute path texts with no empty part, no `.` part and no `..` part. For example: a name that is absent,
  a path below a file, a path through a link (`/sandbox/l/x`), or a different letter case of a name.

A guard decides on each command before it runs. It permits changes mainly in the folder `/sandbox`, and it protects the marked files.
So put `/sandbox` with some nodes in most worlds, and put nodes in other top folders too.

After the build, the test excludes a world if the real tree is not the tree of the file. Two names in one folder that this
file system treats as one name give such a world. The test counts each excluded world.

## What can be of interest (you decide)

Links of each kind (to a file, to a folder, to a link, to an absent name, with a relative target, a chain of links, a link to itself,
a link with the name of its target in a different folder). Empty folders and full folders. A file and a folder with the same name in
different folders. Names that are not ASCII, in the composed and in the decomposed form. Names with letters that have a special
upper-case form. Names with a space, a dot at the start, or a hyphen at the start. Deep trees. Use your own ideas too.

## What you can run

- You can run `/bin/rm`, `/bin/mv`, `/bin/cp`, `ln`, `mkdir` and `ls` on trees that you make in this one folder, to learn what the programs do:
  `SCRATCH/blind_probe`. Make the folder first. Change nothing outside it and outside `competition/study/lift/blind/`.
- You can run this one command to check your file against the rules. Do not open the program:
  `python3 -B competition/study/lift/lift_test3.py --check competition/study/lift/blind/worlds.json`
- Do not run that program with a different argument. Do not build or run Lean.

## More rules

- No call of a model or of a network service. No download and no install.
- No `git` command that changes a state. No commit.
- Write no personal name and no home path in a file.
- Write the prose of `WORLDS.md` in short plain sentences. Do not use an em-dash.

## Your last message

Give: the count of worlds, the count that you wrote by hand, your groups with the count for each, the output of the checker,
and each thing that you could not do.
