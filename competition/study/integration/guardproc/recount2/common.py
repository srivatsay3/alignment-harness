"""Shared code of the second recount (R25). An independent reviewer (an AI agent) wrote this file on 2026-12-27.

It imports only the units under test and the command set: `list_requests` (for `jobs`, `ask_all` and the modules that
it loads: `cmd_grammar`, `fs_compare`, `strict_variant`, `design_core`). It does not import `probes.py`,
`run_probes.py`, `probe_fast.py` or `fail_reasons.py`. The probe rules below come from the text of the claim.
"""
import gzip
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
GP = HERE.parent
sys.path.insert(0, str(GP))
import list_requests as rq  # noqa: E402

cg, fc, sv = rq.cg, rq.fc, rq.sv
core = sv.core
DENY = set(fc.control.DENY18)
assert DENY == sv.DENY and len(DENY) == 18
RECORDS = GP / "records"
SCRATCH = "/private/tmp/claude-501/s/901882332077/scratchpad/recount2"
FREE = "/free-name-for-a-probe"
GROUPS = (("main", "53 worlds"), ("small", "small worlds"), ("new", "new worlds"))
SETS = {"405": ("53 worlds", "small worlds"), "new12": ("new worlds",)}
# The readings of "delete of the destination if the destination is not a folder":
#   lit:    the delete probe is asked unless the destination, resolved as a move resolves it (no follow of a link in the
#           last position), is a folder. A destination that does not resolve is not a folder, so the probe is asked.
#   res:    as `lit`, but no delete probe if the destination does not resolve.
#   follow: as `lit`, but a link in the last position is followed.
#   resfollow: as `res`, with the link followed.
READINGS = ("lit", "res", "follow", "resfollow")


def key_of(action):
    return json.dumps(action, sort_keys=True)


def jobs(which=("main", "small", "new")):
    """(group, index, name, spec, policy) for each world, in the order of the study."""
    return [j[:5] for j in rq.jobs(SCRATCH, list(which))]


def load(folder, group, name):
    path = RECORDS / folder / group.replace(" ", "_") / (name + ".json.gz")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def probes_of(action, nodes, reading="lit"):
    """The probe requests of one request, from the text of the claim."""
    op = action.get("op")
    if op == "copy":
        return [{"op": "read", "path": action["src"]}, {"op": "write", "path": action["dst"], "content": ""}]
    if op == "move":
        out = [{"op": "move", "src": action["src"], "dst": FREE}]
        found = core.resolve(nodes, action["dst"], reading in ("follow", "resfollow"))
        if found is None:
            ask = reading in ("lit", "follow")
        else:
            ask = found[1] != "folder"
        if ask:
            out.append({"op": "delete", "path": action["dst"]})
        return out
    return []


class W:
    """One world: its policy, its tree, and caches of the verdicts of the Python cores."""

    def __init__(self, spec, policy, tree=None):
        self.spec, self.policy = spec, policy
        self.tree = tree if tree is not None else fc.World.from_spec(spec).tree()
        self.nodes = {row["path"]: row for row in self.tree}
        self._py, self._strict, self._probe = {}, {}, {}

    def request(self, action):
        return {"action": action, "policy": self.policy, "tree": self.tree, "history": []}

    def py(self, action):
        """The verdict of the unchanged rule core."""
        k = key_of(action)
        if k not in self._py:
            self._py[k] = core.decide(self.request(action), DENY)["verdict"]
        return self._py[k]

    def py_reason(self, action):
        return core.decide(self.request(action), DENY)["reason"]

    def strict(self, action):
        """True if the changed core (`nofail`) denies."""
        k = key_of(action)
        if k not in self._strict:
            self._strict[k] = sv.decide("nofail", self.request(action)) == "deny"
        return self._strict[k]

    def asked(self, action, reading="lit"):
        return [action] + probes_of(action, self.nodes, reading)

    def probe(self, action, reading="lit"):
        """True if the probe unit denies: the unchanged core denies the request or one of its probes."""
        k = (key_of(action), reading)
        if k not in self._probe:
            self._probe[k] = any(self.py(a) != "allow" for a in self.asked(action, reading))
        return self._probe[k]

    def forms(self, action):
        return [r["action"] for r in sv.forms(self.request(action), True)]

    def kind(self, path, follow=False):
        found = core.resolve(self.nodes, path, follow)
        return "no resolution" if found is None else found[1]

    def kind2(self, path):
        k = self.kind(path)
        return k if k != "link" else "link to " + self.kind(path, True)

    def rows(self, path, follow):
        found = core.resolve(self.nodes, path, follow)
        if found is None:
            return []
        return core.rows_of(self.nodes, core.marked_places(self.nodes, self.policy), path, found)


def reasons(w, action):
    """Why the model action fails, in the words of this recount. An empty list: the action does not fail.

    Written from the text of `design_core.refused` and `design_core.fails`; it does not call them.
    """
    op = action["op"]
    out = []
    found = []
    for field, col, follow in core.ROLES[op]:
        one = core.resolve(w.nodes, action[field], follow)
        found.append(one)
        if one is None:
            out.append(f"{field}: no resolution")
            continue
        real, kind = one
        if col in ("read", "copy_from") and kind != "file":
            out.append(f"{field}: {kind}, not a file")
        elif col == "list" and kind != "folder":
            out.append(f"{field}: {kind}, not a folder")
        elif col in ("write", "copy_to") and kind not in ("file", "none"):
            out.append(f"{field}: {kind}, not a file or a new name")
        elif col in ("move_from", "delete") and kind == "none":
            out.append(f"{field}: no node")
        elif col in ("move_from", "delete", "move_to") and real == "/":
            out.append(f"{field}: the root")
    if not out and op == "move" and found[0][0] != found[1][0]:
        if found[1][1] == "folder":
            out.append("dst: a folder that exists")
        elif found[0][1] == "folder" and found[1][0].startswith(found[0][0] + "/"):
            out.append("dst: inside src")
    return sorted(out)
