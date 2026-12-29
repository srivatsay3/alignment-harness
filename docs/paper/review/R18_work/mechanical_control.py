"""The positive control of mechanical.py: known planted faults of the planted-fault study through the same batteries. No model call. Run: python3 -B mechanical_control.py > mechanical_control.txt"""
import concurrent.futures as cf, sys
sys.dont_write_bytecode = True
from mechanical import judge, SRC, ROOT, mutants
def text(key):
    one = mutants.M[key]; t = (ROOT / "competition/ui/design_core_v1.py").read_text() if one["version"] == 1 else SRC
    for a, b in one["patches"]: assert t.count(a) == 1; t = t.replace(a, b)
    return key, t
KEYS = [k for k, v in mutants.M.items() if v["group"] in ("b", "c-mir", "c-own")]
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(8) as ex:
        for k, found, loose in ex.map(judge, map(text, KEYS), chunksize=1): print(k, found or "-", "looser" if loose else "never looser", "|", mutants.M[k]["text"], flush=True)
