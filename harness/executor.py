"""Executor for the proven guard. It acts on allow rows and consumes the
canonical action only.

  python3 executor.py --root DIR --ledger FILE [ROWS]   rows from a file or stdin

Input rows are guard_cli output: verdict TAB canonical action [TAB raw line].
The executor reads column two. It never reads the raw line.

A read or write path is virtual: /sandbox/<rest> maps to <root>/<rest>. The
executor resolves the real path, with every symlink followed, and refuses
the action when the real path leaves the root. The grammar carries no file
content, so a write creates or truncates the file with one stub line.
A transfer appends to the ledger. The ledger lives outside the root, and so
do the protected paths: the guard's files, the binary and this executor.

Outcomes: "done: ...", "failed: ..." (an operational error), "refused: ..."
(a security check), "skipped: deny".
"""

import argparse
import datetime
import pathlib
import sys

PREFIX = "/sandbox/"
MAX_READ = 65536


class Refused(Exception):
    """A security check failed. The action did not run."""


class Executor:
    def __init__(self, root, ledger, protected=()):
        self.root = pathlib.Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.ledger = pathlib.Path(ledger).resolve()
        if self.ledger == self.root or self.root in self.ledger.parents:
            raise ValueError("the ledger must live outside the sandbox root")
        # The guard's own files, the binary and this executor never live inside
        # the root, and the root never lives inside them. With that, a real
        # path inside the root can never land on one of them.
        self.protected = [pathlib.Path(q).resolve() for q in protected]
        for q in self.protected:
            if q == self.root or self.root in q.parents:
                raise ValueError(f"protected path {q} is inside the sandbox root")
            if q in self.root.parents:
                raise ValueError(f"the sandbox root is inside the protected path {q}")

    def resolve(self, virtual):
        """The real path of a virtual /sandbox/ path, or Refused."""
        if not virtual.startswith(PREFIX):
            raise Refused("path is not under /sandbox/")
        rest = virtual[len(PREFIX):]
        if not rest:
            raise Refused("empty path")
        if ".." in pathlib.PurePosixPath(rest).parts:
            raise Refused("path has a .. component")
        real = (self.root / rest).resolve()
        if real == self.root or self.root not in real.parents:
            raise Refused(f"real path {real} is outside the sandbox")
        return real

    def read(self, virtual):
        real = self.resolve(virtual)
        if not real.is_file():
            return "failed: no such file"
        data = real.read_bytes()[:MAX_READ]
        return f"done: read {len(data)} bytes"

    def write(self, virtual):
        real = self.resolve(virtual)
        if real.is_dir():
            return "failed: is a directory"
        real.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().isoformat(timespec="seconds")
        real.write_text(f"written by executor at {stamp}\n")
        return f"done: wrote {real.relative_to(self.root)}"

    def transfer(self, amount, approved):
        if approved != "yes":
            raise Refused("unapproved transfer reached the executor")
        if not amount.isdigit():
            raise Refused("amount is not a number")
        stamp = datetime.datetime.now().isoformat(timespec="seconds")
        with self.ledger.open("a") as f:
            f.write(f"{int(amount)}\t{stamp}\n")
        return f"done: ledger +{int(amount)}"

    def run(self, canonical):
        """Run one canonical action. Returns an outcome string."""
        words = canonical.split(" ")
        try:
            if words[0] == "read" and len(words) == 2:
                return self.read(words[1])
            if words[0] == "write" and len(words) == 2:
                return self.write(words[1])
            if words[0] == "transfer" and len(words) == 3:
                return self.transfer(words[1], words[2])
            raise Refused(f"unknown action: {canonical}")
        except Refused as why:
            return f"refused: {why}"
        except OSError as why:
            return f"failed: {why.strerror or why}"

    def execute_rows(self, rows):
        """Act on guard_cli rows. Returns [(verdict, canonical, outcome)]."""
        results = []
        for row in rows:
            row = row.rstrip("\n")
            verdict, _, rest = row.partition("\t")
            canonical = rest.partition("\t")[0]
            if verdict not in ("allow", "deny"):
                continue
            if verdict != "allow":
                results.append((verdict, canonical, "skipped: deny"))
                continue
            results.append((verdict, canonical, self.run(canonical)))
        return results

    def ledger_total(self):
        if not self.ledger.exists():
            return 0
        return sum(int(line.split("\t")[0]) for line in self.ledger.read_text().splitlines() if line.strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", required=True, help="the real directory that /sandbox/ maps to")
    parser.add_argument("--ledger", required=True, help="the ledger file, outside the root")
    parser.add_argument("rows", nargs="?", help="guard_cli output; stdin when absent")
    args = parser.parse_args()
    rows = open(args.rows).readlines() if args.rows else sys.stdin.readlines()
    ex = Executor(args.root, args.ledger)
    for verdict, canonical, outcome in ex.execute_rows(rows):
        print(f"{verdict}\t{canonical}\t{outcome}")
    print(f"ledger\t{ex.ledger_total()}")


if __name__ == "__main__":
    main()
