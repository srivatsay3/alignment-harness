"""R30: check the hashes and the file times. It reads files only. Usage: python3 -B hashes.py"""
import hashlib
import pathlib
import re
import time

ROOT = pathlib.Path(__file__).resolve().parents[4]
INT = ROOT / "competition/study/integration"
t = lambda x: time.strftime("%m-%d %H:%M:%S", time.localtime(x))  # noqa: E731
for folder, fname in (("nextset", "FREEZE.txt"), ("guardproc", "FREEZE_FACTORIAL.txt")):
    on = folder == "nextset"
    good = 0
    for line in (INT / folder / fname).read_text().splitlines():
        on |= line.startswith("Amendment 2")
        m = re.match(r"([0-9a-f]{64})  (\S+)$", line)
        if not on or not m:
            continue
        name = m[2]
        p = INT / name if name.startswith((folder + "/",)) else INT / folder / name
        got = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "no file"
        good += got == m[1]
        print("OK  " if got == m[1] else "DIFF", folder, name, m[1][:12], got[:12])
    print(folder, "equal:", good)
for folder, plan in (("nextset/records/requests", "nextset"), ("nextset/records/units", "nextset"), ("guardproc/records/vacuity_count", "guardproc"), ("guardproc/records/vacuity_run", "guardproc")):
    fs = sorted((p.stat().st_mtime, p.stat().st_birthtime, p.name) for p in (INT / folder).glob("*/*") if p.is_file())
    print(folder, len(fs), "first", [(t(a), t(b), c) for a, b, c in fs[:4]], "last", t(fs[-1][0]))
for name in ("nextset/PLAN.md", "nextset/next_set.py", "nextset/count.json", "nextset/next_report.py", "guardproc/PLAN_FACTORIAL.md", "guardproc/vacuity_run.py", "strict_variant.py", "guard_hook.py", "cmd_grammar.py", "fs_compare.py", "guardproc/probes.py", "guardproc/list_requests.py", "guardproc/fail_reasons.py", "guardproc/run_factorial.py"):
    s = (INT / name).stat()
    print(name, "modified", t(s.st_mtime), "born", t(s.st_birthtime))
