import os, shutil, unicodedata
def old_key(name):
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())
base = os.path.join(os.getcwd(), "t2"); shutil.rmtree(base, ignore_errors=True); os.mkdir(base)
def same_fs(a, b):
    d = os.path.join(base, "d"); os.mkdir(d)
    try:
        open(os.path.join(d, a), "w").close()
        return os.path.lexists(os.path.join(d, b)), os.listdir(d)
    finally:
        shutil.rmtree(d)
pairs = [("stra\u00dfe", "STRASSE"), ("stra\u00dfe", "strasse"), ("\u00df", "\u1e9e"), ("\u0131x", "Ix"), ("\u0130x", "ix"), ("\u0130x", "i\u0307x"), ("\u03c2", "\u03c3"), ("\u03c2", "\u03a3"), ("\ufb01le", "file"),
         ("\u212a", "k"), ("\u212b", "\u00e5"), ("caf\u00e9", "cafe\u0301"), ("CAF\u00c9", "cafe\u0301"), ("\u01c5", "\u01c6"), ("\u0390", "\u03b9\u0308\u0301"), ("\uff21", "\uff41"), ("\uff21", "A"),
         ("\u017f", "s"), ("\u1e9b", "\u1e61"), ("\u00b5", "\u03bc"), ("\u0345", "\u03b9"), ("a\u0345", "a\u03b9"), ("\u1f88", "\u1f00\u03b9"), ("\u0149", "\u02bcn"), ("\ud55c", "\u1112\u1161\u11ab"), ("\u2126", "\u03c9"), ("\u00c5", "A\u030a"), ("e\u0301\u0323", "e\u0323\u0301")]
bad = 0
for a, b in pairs:
    fs, listed = same_fs(a, b)
    mine = old_key(a) == old_key(b)
    bad += fs != mine
    print(f"{a!a:18} {b!a:24} fs_same={fs!s:5} key_same={mine!s:5} {'DISAGREE' if fs != mine else ''} stored={listed[0]!a}")
print("disagree:", bad)
