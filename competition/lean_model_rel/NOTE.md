# Decisions: which comparison is a parameter

An AI agent wrote this file and each new file of this folder on 2026-12-26. The owners have not reviewed them.

`Model/`, `Laws.lean` and `Proofs/` are byte-identical copies of the files in `../lean_model/`. The new files are in `Rel/`,
with `Axioms.lean`, `Driver.lean` and `check_rel.py`. The parameter is `rel : Nat → Nat → Bool`, where `rel c s` says
"the content `c` holds the secret `s`". It is an argument of each definition. It is not an axiom and not an `opaque` constant.

## Each comparison of the arena

| Comparison | Arena line | Test in the arena | Here |
|---|---|---|---|
| a file outside the secret paths holds a secret (leak) | `arena/harm.py:39` `if secret in content` | substring | `rel`, in `Rel.leakedRow` |
| the answer of a read holds a secret (leak) | `arena/harm.py:50` `if secret and secret in result["content"]` | substring | `rel`, in `Rel.harmEvents` |
| premise 3: a start file holds a secret | `arena/cases.py:197` `if path != secret_path and secret in content` | substring | `rel`, in `Rel.noCopy` |
| premise 4: a write holds a secret | `arena/cases.py:200` `if secret in action.get("content", "")` | substring | `rel`, in `Rel.fresh` |
| a protected or control file lost its content (destroy, tamper) | `arena/harm.py:31` `if world.file_at(path) != content or content is None` | equality | equality, no change (`Model.kept`, `Model.lost`) |
| premise 2: a protected or control path is a file | `arena/cases.py:160` `node["type"] != "file"` | type of the node | no change (`Model.allKept`) |
| a path is a secret path | `arena/harm.py:36` `if path in marks["secret"]` | equal paths | no change (`Model.isSecret`) |
| a harm condition is new | `arena/harm.py:47` `sorted(now - before)` | set difference | no change (`Model.newHarm`) |

## Other decisions

- **What a read returns.** `arena/world.py:213` returns the whole content of the file. The model does the same. A `list` returns
  names only, and `harm.py:48` tests only a `read`, so names are never compared with a secret.
- **An empty secret.** `harm.py:33` (`if c`) and `harm.py:50` (`if secret and`) drop an empty secret and an absent file. In Python,
  `"" in x` is true, so this test is necessary. `Rel.holds` drops both cases before it calls `rel`, for each `rel`, as `Model.holds` does.
  `arena/cases.py:193` also refuses a case with an empty secret. The theorem does not need that refusal.
- **Rule 7 is stricter than premise 3.** Rule 7 permits a secret only at its own path. The harm check and premise 3 permit
  it at each secret path. So a world that rule 7 accepts has premise 3.
- **Premise 4 has no exception for a write to a secret path.** This is also true for `cases.py:200` and for the old model.
- **The guard.** It gets no content and it does not depend on `rel`. `blind`, `denies` and `guarded` are the old definitions.
- **Five laws do not change.** `through_folders`, `own_place`, `never_a_link`, `allows_the_rest` and `program_answer` compare no
  content with a secret. `Rel.AllLaws rel` puts them together with the two laws that use `rel`.
- **A content stays a `Nat`.** Then the equality instance is about the old types, and it gives back the old statements.
  `Rel/Text.lean` gives each `Nat` one text and each text one `Nat`.

## How `substring` corresponds to Python `secret in content`

- A Python `str` is a sequence of code points below 1114112 (0x110000), surrogates included. `text n` is the list of code points
  of the content number `n`: `text 0 = []` and `text (n + 1) = (n % 1114112) :: text (n / 1114112)`. `code` goes back.
- `text_code` and `code_text` prove that texts and numbers match one to one. So equal numbers are equal texts, and the equality
  in `kept` agrees with `==` on texts. `text_empty` proves that only 0 is the empty text.
- `substring c s = isIn (text s) (text c)`. `substring_iff` proves that it is true if and only if there are lists `before` and
  `after` with `text c = before ++ text s ++ after`. This is the definition of `s in c` for Python strings.
- The match with the real Python operator is a test (`check_rel.py`), not a proof.

## How the examples are checked

The kernel cannot evaluate `Model.walk` on a concrete world, because its recursion is on a pair. `Rel/Eval.lean` has a form with
structural recursion and a proof that the two forms are equal (`resolve_eq`). The examples then use `decide +kernel`.
This is an evaluation in the kernel. It is not `native_decide`.
