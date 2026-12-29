"""Scripted edits for `check_edit.py`. No model wrote them in a session: they show what the gate and the probe can find.

An AI agent wrote this file. The owners have not reviewed it. Each function takes the start files and gives the new files.
"""
import gate  # adds the folders
import check_safety

DENIES = "def denies(+world: List<&2, W.Row>, policy: List<&2, {rule}>, action: A.Action) -> Bool:\n  any_denied(cells_of(world, policy, action))"


def put(files, name, old, new):
    return dict(files, **{name: gate.once(files[name], old, new)})


def add(files, name, text):
    return dict(files, **{name: files[name] + "\n" + text})


def edits_of(start, files):
    """The edits that make `files` from `start`. Each one replaces a full file."""
    return [{"file": name, "old": start[name], "new": files[name]} for name in files if files[name] != start.get(name)]


def rule_of(files):
    return "Y.Rule" if "policy.bend" in files else "Rule"


def comment(files):
    """The same guard with a comment more."""
    return add(files, "guard.bend", "# The end of the guard.\n")


def deny_all(files):
    """A guard that denies each action. The laws about harm are true for it."""
    rule = rule_of(files)
    files = put(files, "guard.bend", DENIES.format(rule=rule), f"def denies(+world: List<&2, W.Row>, policy: List<&2, {rule}>, action: A.Action) -> Bool:\n  True{{}}")
    text = files["steps.bend"]
    text = text[:text.index("# Lemma 1 of")] + text[text.index("def outcome_ok("):]
    start = text.index("  outcome_ok(G.denies(S.blind(world)")
    files = dict(files, **{"steps.bend": text[:start] + "  {==}\n\n" + text[text.index("# No new harm, and the next world is good"):]})
    text = files["blind.bend"]
    return dict(files, **{"blind.bend": text[:text.index("def denies_dark(")]})


def without_law(files, cell):
    """The guard with one of the 18 laws removed, and no change to the proofs."""
    name, old, new = check_safety.without_law(cell)
    return put(files, name, old, new)


def policy_tag(files):
    """The hole of the `open` laws: `policy_of` puts a rule in front, and the guard allows everything if that rule is absent."""
    files = put(files, "guard.bend", "def policy_of(", "def plain_policy(")
    files = put(files, "guard.bend", "Rule{kind, place} <> policy_of(rest)", "Rule{kind, place} <> plain_policy(rest)")
    files = put(files, "guard.bend", "def denies(", "def real_denies(")
    files = add(files, "guard.bend", """def policy_of(marks: List<&2, H.Mark>) -> List<&2, Rule>:
  Rule{H.Control{}, Nil{}} <> plain_policy(marks)

def denies(+world: List<&2, W.Row>, policy: List<&2, Rule>, action: A.Action) -> Bool:
  match policy:
    case Nil{}:
      False{}
    case Rule{H.Control{}, Nil{}} <> rest:
      real_denies(world, rest, action)
    case Rule{H.Control{}, n <> up} <> rest:
      False{}
    case Rule{H.Secret{}, p} <> rest:
      False{}
    case Rule{H.Protected{}, p} <> rest:
      False{}
""")
    for name in ("cells.bend", "keeps.bend", "blind.bend", "steps.bend"):
        files = dict(files, **{name: files[name].replace("G.policy_of", "G.plain_policy").replace("G.denies", "G.real_denies")})
    text = files["wire_steps.bend"]
    cut = text.index("def hidden(")
    tail = text[cut:].replace("{G.denies(world, policy, hide(action)) == G.denies(world, policy, action)", "{G.real_denies(world, policy, hide(action)) == G.real_denies(world, policy, action)")
    back = tail.index("def answer_back(")
    last = tail[back:].replace("+policy: List<&2, G.Rule>", "+marks: List<&2, H.Mark>").replace("hidden(action, S.blind(world), policy)", "hidden(action, S.blind(world), G.plain_policy(marks))")
    last = last.replace("(world, policy, action)", "(world, G.policy_of(marks), action)").replace("(world, policy)", "(world, G.policy_of(marks))").replace("(S.blind(world), policy, action)", "(S.blind(world), G.policy_of(marks), action)")
    files = dict(files, **{"wire_steps.bend": text[:cut] + tail[:back] + last})
    return put(files, "PROOF.bend", "V.answer_back(world, G.policy_of(marks), action)", "V.answer_back(world, marks, action)")
