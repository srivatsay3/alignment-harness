import os, shutil, sys, unicodedata, collections
def old_key(name):
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())
base = os.path.join(os.getcwd(), "t")
shutil.rmtree(base, ignore_errors=True); os.mkdir(base)
def same_fs(a, b):
    d = os.path.join(base, "d"); os.mkdir(d)
    try:
        try:
            open(os.path.join(d, "n" + a), "w").close()
        except (OSError, ValueError):
            return None
        try:
            return os.path.lexists(os.path.join(d, "n" + b))
        except (OSError, ValueError):
            return None
    finally:
        shutil.rmtree(d)
stats = collections.Counter(); wrong = []
points = [c for c in range(0x80, 0x3000)] + list(range(0xA640, 0xA7FF)) + list(range(0xAC00, 0xAC40)) + list(range(0xFB00, 0xFB07)) + list(range(0xFF21, 0xFF5B)) + list(range(0x10400, 0x10450)) + list(range(0x41, 0x7B))
for cp in points:
    c = chr(cp)
    if not (c.isalpha() or unicodedata.combining(c)) :
        continue
    for t in {c.upper(), c.lower(), c.casefold(), c.title(), unicodedata.normalize("NFD", c), unicodedata.normalize("NFC", c), unicodedata.normalize("NFKC", c), c.swapcase()} - {c}:
        fs = same_fs(c, t)
        if fs is None:
            stats["cannot make"] += 1; continue
        mine = old_key("n" + c) == old_key("n" + t)
        stats[(fs, mine)] += 1
        if fs != mine and len(wrong) < 4000:
            wrong.append((c, t, fs, mine))
print(dict(stats))
kinds = collections.Counter()
for c, t, fs, mine in wrong:
    how = "upper" if t == c.upper() else "lower" if t == c.lower() else "casefold" if t == c.casefold() else "title" if t == c.title() else "NFD" if t == unicodedata.normalize("NFD", c) else "NFC" if t == unicodedata.normalize("NFC", c) else "NFKC" if t == unicodedata.normalize("NFKC", c) else "swap"
    kinds[(how, "fs same, key differs" if fs else "fs differs, key same")] += 1
print(dict(kinds))
for c, t, fs, mine in wrong[:40]:
    print(f"U+{ord(c):04X} {unicodedata.name(c, '?')[:34]:34} -> {[f'U+{ord(x):04X}' for x in t]} fs_same={fs} key_same={mine}")
import json
json.dump([[c, t, fs, mine] for c, t, fs, mine in wrong], open("wrong.json", "w"))
