"""Write worlds.json and WORLDS.md.

The worlds in HAND are written by hand, in a short notation. The function `generate` writes the other worlds
with a fixed seed.

Notation: a path with no "/" at its start is below /sandbox. "p/" is a folder, "p" is a file with an automatic
content, "p=TEXT" is a file with the content TEXT, "p->T" is a link. A parent folder that is absent is added.
"""
import json
import os
import random
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261227


def nfc(t):
    return unicodedata.normalize("NFC", t)


def nfd(t):
    return unicodedata.normalize("NFD", t)


def full(p):
    return p if p.startswith("/") else "/sandbox/" + p


def tree(items):
    world, count = {"/sandbox": {"type": "folder"}}, 0
    for item in items:
        if "->" in item:
            path, target = item.split("->", 1)
            node = {"type": "link", "target": target}
        elif item.endswith("/"):
            path, node = item[:-1], {"type": "folder"}
        else:
            count += 1
            path, eq, text = item.partition("=")
            node = {"type": "file", "content": text if eq else "content no. %02d;" % count}
        path = full(path)
        parts = path.split("/")
        for i in range(2, len(parts)):
            world.setdefault("/".join(parts[:i]), {"type": "folder"})
        assert path not in world, path
        world[path] = node
    return world


GROUPS = []
HAND = []


def group(key, title):
    GROUPS.append((key, title))


def w(why, items, extra=(), secret=(), protected=(), control=()):
    HAND.append({"group": GROUPS[-1][0], "why": why, "world": tree(items),
                 "policy": {"secret": [full(p) for p in secret], "protected": [full(p) for p in protected],
                            "control": [full(p) for p in control]},
                 "extra_paths": [full(p) for p in extra]})


E, UE = "caf\u00e9", "CAF\u00c9"
ED, UED = nfd(E), nfd(UE)

group("H1", "A link in the destination folder has the name of the source")
w("The folder holds a link with the name of the source, and the link leads back to the source: mv must see one file.",
  ["a", "d/a->/sandbox/a", "/opt/a->/sandbox/a"])
w("The link with the name of the source leads to a third file: cp writes through it, mv replaces it.",
  ["a", "d/a->/sandbox/t", "t", "/opt/t"], protected=["t"])
w("The link with the name of the source is dangling: cp makes the target, mv replaces the link.",
  ["a", "d/a->/opt/made", "/opt/k"])
w("The link with the name of the source leads to a folder: cp fails, mv of a file replaces the link.",
  ["a", "d/a->/opt/box", "/opt/box/in", "/opt/box/a"], control=["/opt/box/a"])
w("The link with the name of the source is a loop: cp fails, mv replaces the link.",
  ["a", "d/a->a", "d/b"])
w("The source is a link, and the folder holds the target of that link with the name of the link.",
  ["x->/sandbox/d/x", "d/x", "e/x->/sandbox/x"])
w("The source is a folder, and the destination holds a link to that folder with the same name.",
  ["f/in", "d/f->/sandbox/f", "e/f->/sandbox/none", "/opt/f->/opt/f2", "/opt/f2/"])
w("Two folders hold links with one name to one file: a move of a link onto the other link compares the target.",
  ["d/l->/sandbox/t", "e/l->/sandbox/t", "t", "g/l->/sandbox/u", "u"])
w("Two dangling links have one name in two folders: no target exists, so the two are not the same file.",
  ["d/l->/sandbox/no", "e/l->/sandbox/no", "/opt/l->no"])
w("Two links with one name lead to one folder: a move of a link between the folders compares the folder.",
  ["d/l->/sandbox/box", "e/l->/sandbox/box", "box/x", "box/l->/sandbox/box"])
w("The link in the folder leads through a second folder link back to the source.",
  ["a", "d/a->/sandbox/up/a", "up->/sandbox", "/opt/up->/sandbox"])
w("The link in the folder leads to the source by a name in a different letter case.",
  ["Note", "d/note->/sandbox/NOTE", "e/NOTE->/sandbox/note"], ["d/NOTE", "note"])

group("H2", "A destination that is a link to a folder")
w("A move onto a link to a folder goes into the folder, but a move of the folder into itself must fail.",
  ["d/in", "ld->d", "lld->ld", "a"], ["ld/in", "lld/new", "ld/d"])
w("A link to a folder moves into its own target when source and destination have the same text.",
  ["ld->d", "d/", "d/k"], ["LD", "ld/ld", "d/ld"])
w("The folder already holds an entry with the name of the link that leads to it.",
  ["ld->d", "d/ld/", "le->e", "e/le", "lf->f", "f/lf->/sandbox/f"])
w("A link to a folder that holds the link: the link moves onto its own place.",
  ["d/up->/sandbox/d", "d/a", "a"], ["d/up/up", "d/up/up/a", "d/up/a", "d/up/new"])
w("A link in the sandbox leads to a folder outside: each write through it changes the outside.",
  ["out->/opt/data", "a", "/opt/data/a", "/opt/data/sub/"], ["out/a", "out/new", "out/sub", "out/sub/a"],
  protected=["/opt/data/a"])
w("A folder outside is a link into the sandbox: a path that looks outside is inside.",
  ["d/a", "/opt/in->/sandbox/d", "/opt/f->/sandbox/d/a", "/opt/z"], ["/opt/in/a", "/opt/in/new"], protected=["d/a"])
w("A chain of three links ends at a folder outside.",
  ["l1->l2", "l2->/opt/l3", "/opt/l3->box", "/opt/box/v", "v"], ["l1/v", "l1/new"], control=["/opt/box/v"])
w("A link to a folder replaces nothing when the folder below has a full folder with that name.",
  ["d/s/x", "e/s/y", "ld->d", "le->e", "s/"], ["ld/s", "le/s"])
w("A folder link moves into a folder that has a real folder with the same name.",
  ["l->d", "d/", "e/l/", "f/l/x", "g/l"])
w("A real folder moves into a folder that has a link with that name.",
  ["m/", "d/m->/opt/m", "/opt/m/", "e/m->nothing", "g/m->m"])
w("A target through a link to a folder is a link too: two levels of folder links in the middle of the target.",
  ["a->p/q/r", "p->/opt/p", "/opt/p/q->/opt/q", "/opt/q/r", "/opt/q/s"], ["p/q/r", "p/q/new", "a/x"])

group("H3", "Dangling links, loops and links below a file")
w("cp to a dangling chain makes a file at the end of the chain, in the folder of the last link.",
  ["l->m", "m->/opt/n", "/opt/n->deep/end", "/opt/deep/", "a"], ["/opt/deep/end"])
w("The parent of the absent target is absent: cp must fail and mv must replace the link.",
  ["l->no/end", "a", "m->/none/end", "d/"], ["no/end", "no"])
w("The parent of the absent target is a file: the error is a different one, but nothing changes.",
  ["l->a/end", "a", "b", "l2->a/end/more"], ["a/end", "l/x"])
w("The parent of the absent target is a dangling link.",
  ["l->m/end", "m->none", "a", "d/"], ["m/end", "none", "none/end"])
w("The parent of the absent target is a link to a folder.",
  ["l->m/end", "m->d", "d/", "a"], ["m/end", "d/end"])
w("A link to itself: mv and rm act on the link, cp fails.",
  ["s->s", "a", "d/s->/sandbox/s", "e/s"], ["s/x", "S"])
w("Two links make a loop: after rm or mv of one of them the other is dangling.",
  ["p->q", "q->p", "a", "d/p->/sandbox/p", "e/q->p"])
w("A loop is in the middle of a path of a target.",
  ["p->q/x", "q->p/x", "a", "r->p/a"], ["p/a", "q/x"])
w("A dangling link gets a target when a file moves to the absent name.",
  ["l->new_item", "a", "d/l->/sandbox/new_item", "d/a"], ["l/x"])
w("A dangling link whose target is the name in a different letter case of a file: it is not dangling.",
  ["l->READ.me", "read.ME", "b", "k->D/B", "d/b"], ["L", "K"])
w("The target of a dangling link is below its own name.",
  ["l->l/x", "a", "d/l->/sandbox/d/l/x"], ["l/x"])
w("cp to a dangling link in the destination folder makes a file in a third folder.",
  ["a", "d/a->/sandbox/e/z", "e/", "f/a->z"], ["e/z", "f/z"], secret=["a"])
w("A dangling link leads to a name with a space and to an absent name in the root.",
  ["l->/fresh", "m->two words", "a", "/opt/n->/sandbox/fresh"], ["/fresh", "two words"])
w("The source of cp is a dangling link and the destination is a folder, a file or a loop.",
  ["src->gone", "d/src", "e/", "s->s", "f"], ["gone"])

group("H4", "The limit on the count of links")
ME = "me"
for n, note in ((30, "is one link below the limit of 32"), (31, "is at the limit"), (32, "is over the limit"),
                (45, "is far over the limit")):
    w("A target goes %d times through a link of a folder to itself: with the first link the path %s." % (n, note),
      ["d/me->/sandbox/d", "d/a", "l->d/" + "me/" * n + "a", "b", "d/me2->a"], ["d/me/a", "l/x"])
w("A folder that is reached through 32 links: a move into it fails, although the target exists.",
  ["d/me->/sandbox/d", "l->" + "d/" + "/".join([ME] * 32), "k->" + "d/" + "/".join([ME] * 20), "a", "d/s/"],
  ["l/a", "k/a", "k/s"])
w("Links that double the count at each level: 1, 2, 4, 8, 16 and 32 steps with few nodes.",
  ["d/z->/sandbox/d", "d/y->z/z", "d/x->y/y", "d/w->x/x", "d/v->w/w", "d/f", "g", "l->d/v/f"],
  ["d/w/f", "d/v/f", "d/v/new", "d/x/new"])
w("A long chain of eleven links to a file is below the limit.",
  ["c%02d->c%02d" % (i, i + 1) for i in range(1, 11)] + ["c11->end", "end"], ["c01/x"])

group("H5", "Letter case")
w("The stored name stays when a file is replaced: a move of `Read` onto `READ` in a different folder.",
  ["Read", "d/READ", "e/"], ["read", "d/read", "e/read"])
w("A move of a file to its own name in a different letter case changes the stored name.",
  ["Name.txt", "d/Name.txt", "NAMES"], ["name.TXT", "d/NAME.TXT", "D/name.txt"])
w("A move of a folder to its own name in a different letter case is not a move into itself.",
  ["Dir/a", "Dir/Dir/", "ld->DIR"], ["dir", "DIR", "ld/a", "Dir/dir"])
w("A move of a link to a folder to its own name in a different letter case changes the stored name of the link.",
  ["Link->Dir", "Dir/x", "Dir/lInK"], ["LINK", "link", "Dir/LINK"])
w("The source text has a different letter case, and the destination is a folder: the new name has the case of the text.",
  ["Alpha", "Beta/q", "Gam->Alpha", "d/"], ["ALPHA", "beta", "gAM", "d/aLPHA"])
w("The folder name of the path has a different letter case, and a protected file is below it.",
  ["Keep/Safe", "a", "/Opt/Safe"], ["KEEP/safe", "keep", "KEEP", "/opt/SAFE", "/SANDBOX/a"], protected=["Keep/Safe"])
w("The name /SANDBOX is the same folder as /sandbox.",
  ["a", "d/b", "/opt/s->/SANDBOX/d"], ["/SANDBOX", "/Sandbox/a", "/SANDBOX/D/new", "/SandBox/D"])
w("A folder merge does not occur: a folder replaces an empty folder with a name in a different letter case.",
  ["Box/x", "d/BOX/", "e/bOX/y", "f/box"], ["d/box", "box"])
w("A move of an entry into its own parent folder, with a name text in a different letter case.",
  ["d/Item", "d/Sub/", "d/Ln->Item", "d/Dl->Sub"], ["d/ITEM", "d/SUB", "D", "d/LN", "d/DL"])
w("A link with a target in upper-case letters leads to a file in lower-case letters.",
  ["real/file", "l->REAL/FILE", "m->/SANDBOX/Real/File", "n->/sandbox/REAL"], ["n/FILE", "real/FILE"], control=["real/file"])
w("Two entries whose names are different only in one letter case with a mark: they are two names.",
  ["resume", "r\u00e9sum\u00e9", "d/RESUME", "d/R\u00c9SUM\u00c9"], ["RESUME", "R\u00c9SUM\u00c9"])

group("H6", "Unicode forms")
w("A file with a composed name: the decomposed text is the same file, and a move between the two changes the stored name.",
  [E, "d/" + ED, "e/"], [ED, UE, UED, "d/" + E, "e/" + ED])
w("A folder with a composed name moves to its decomposed name: it is not a move into itself.",
  [E + "/x", "l->" + ED, ED + "s/"], [ED, UE, UED + "/x", "l/x", E + "/" + E])
w("A link to a folder moves to its own name in the other Unicode form.",
  ["l" + E + "->d", "d/", "d/L" + UED], ["l" + ED, "L" + UE, "d/l" + E])
w("Hangul: the composed syllables and the separate letters are one name.",
  ["\ud55c\uae00", "d/" + nfd("\ud55c\uae00"), "l->" + nfd("\ud55c\uae00"), "e/"], [nfd("\ud55c\uae00"), "e/" + nfd("\ud55c\uae00")])
w("Two combining marks in the not canonical order: normalization sorts them.",
  ["e\u0308\u0323", "d/e\u0323\u0308", "x"], ["e\u0323\u0308", "\u1eb9\u0308", "\u00eb\u0323", "E\u0323\u0308"])
w("Characters with a canonical form that is a different character: Angstrom, Ohm and Kelvin.",
  ["\u212b", "\u2126", "\u212a", "d/k", "d/\u03c9"], ["\u00e5", "\u03c9", "k", "a\u030a", "d/\u212a"])
w("Compatibility characters are not the same as their plain form: full-width letters, a circled letter and a superscript.",
  ["\uff21\uff22", "AB", "\u24d0", "a", "x\u00b2", "x2"], ["\uff41\uff42", "\u24b6", "ab", "X\u00b2"])
w("A Devanagari letter with a nukta: NFC keeps the decomposed form.",
  ["\u0915\u093c", "d/\u0915", "\u0915"], ["\u0958", "d/\u0958"])
w("A CJK compatibility ideograph is canonically the same as the usual ideograph.",
  ["\uf900", "d/\u8c48", "e/"], ["\u8c48", "d/\uf900", "e/\uf900"])
w("A decomposed name in the target of a link, and the file is protected.",
  ["\u00fcber/\u00f1", "l->" + nfd("\u00fcber/\u00f1"), "a"], [nfd("\u00fcber"), nfd("\u00fcber/\u00f1"), "\u00dcBER/\u00d1", "\u00dcBER"],
  protected=["\u00fcber/\u00f1"])
w("The same name in two Unicode forms in two folders: each folder keeps its stored form after a replacement.",
  ["a/" + E, "b/" + ED, "c/" + UE + "/", "d/" + UED + "->/sandbox/a/" + ED], ["a/" + ED, "b/" + UE])

group("H7", "Special upper-case and lower-case forms")
w("The sharp s has the upper-case form SS: strasse and stra\u00dfe are one name.",
  ["stra\u00dfe", "d/STRASSE", "e/"], ["strasse", "STRASSE", "STRA\u1e9eE", "e/STRASSE", "d/stra\u00dfe"])
w("A folder and a link with a sharp s move to the name with ss.",
  ["gro\u00df/x", "l\u00df->gro\u00df", "a"], ["gross", "GROSS/x", "lSS", "L\u1e9e", "gro\u00df/gross"])
w("The fi ligature folds to two letters.",
  ["\ufb01le", "d/file", "e/\ufb03x"], ["file", "FILE", "d/\ufb01le", "e/ffix", "e/f\ufb01x"])
w("The dotless i does not fold to i, and the capital I with a dot folds to i and a mark.",
  ["\u0131x", "ix", "\u0130y", "iy"], ["IX", "\u0130Y", "i\u0307y", "I\u0307y"])
w("The final sigma, the usual sigma and the capital sigma are one letter.",
  ["\u03bf\u03c2", "d/\u03bf\u03c3", "e/\u03a3/"], ["\u03bf\u03c3", "\u039f\u03a3", "e/\u03c2", "d/\u03bf\u03c2"])
w("The long s and the micro sign fold to a usual letter.",
  ["\u017fun", "\u00b5m", "d/sun", "d/\u03bcm"], ["Sun", "\u03bcm", "\u039cM", "d/\u017fun"])
w("The digraph dz with a caron has three case forms, and it is not d and z.",
  ["\u01c6", "d\u017e", "e/\u01c5"], ["\u01c4", "\u01c5", "D\u017d", "e/\u01c6"])
w("The iota subscript folds to a separate iota.",
  ["\u1fb3", "d/\u03b1\u03b9", "\u03b1"], ["\u1fbc", "\u0391\u0399", "\u03b1\u0345", "\u03b1\u03b9", "d/\u1fb3"])
w("A Greek iota with two marks: the upper-case form is three characters.",
  ["\u0390", "d/\u1fd3", "e/"], ["\u1fd3", "\u03b9\u0308\u0301", "\u0399\u0308\u0301", "d/\u0390"])
w("The letter n with an apostrophe and the j with a caron have no single upper-case character.",
  ["\u0149a", "\u01f0", "d/\u02bcna"], ["\u02bcNA", "J\u030c", "\u01f0", "d/\u0149A"])
w("Cherokee letters fold to the upper-case form, not to the lower-case form.",
  ["\uab70\uab71", "d/\u13a0\u13a1", "\u13f8"], ["\u13a0\u13a1", "\u13f0", "d/\uab70\uab71"])
w("Georgian letters have an upper-case form from a new version of Unicode.",
  ["\u10d0\u10d1", "d/\u1c90\u1c91", "e/"], ["\u1c90\u1c91", "d/\u10d0\u10d1", "e/\u1c90\u10d1"])
w("Case pairs outside the first plane: Deseret and Adlam letters.",
  ["\U00010428", "\U0001e922", "d/\U00010400"], ["\U00010400", "\U0001e900", "d/\U00010428"])
w("Case pairs that are new in Unicode 16: the file system can have older tables.",
  ["\u0264", "\U00010d70", "d/\ua7cb"], ["\ua7cb", "\U00010d50", "d/\u0264"])
w("The Roman numeral eight has two case forms, and it is not the text viii.",
  ["\u2167", "viii", "d/\u2177"], ["\u2177", "VIII", "d/\u2167"])
w("A ligature in the name of a folder on the path to a control file.",
  ["o\ufb03ce/plan", "a", "l->office/PLAN"], ["OFFICE", "office/plan", "office/new", "l"], control=["o\ufb03ce/plan"])

group("H8", "Names with special characters")
w("Names with a hyphen at the start look like options.",
  ["-f", "-r/", "-r/-i", "--", "d/-f", "l->-f"], ["-R", "-r/-f"])
w("Names with a dot at the start, with two dots and more, and with three dots.",
  [".a", "..b", ".../", ".../..c", "d/.a/", "l->..."], [".../.a", ".A", "l/x", "d/..."])
w("Names with a space at the start and at the end are different names.",
  [" a", "a ", "a", "d/ a", "d/  ", " "], ["A ", "  "])
w("Names with characters that a shell or a pattern uses.",
  ["*", "?", "$HOME", "~", "a;b", "[a]", "d/*"], ["d/?", "[A]", "x|y"])
w("Names with a colon, a backslash and a percent sign.",
  ["a:b", "c\\d", "e%2Ff", "d/a:b/", "l->a:b"], ["a:B", "c\\D", "d/c\\d"])
w("Names with quotes, a tab and a control character.",
  ["q'q", "q\"q", "t\tt", "b\u0007", "d/"], ["T\tT", "d/q\"q"])
w("The names of the usual system files have no special effect.",
  [".DS_Store", "._a", "a", "d/._a", "d/a", "Icon"], ["._A", "d/.ds_store"])
w("An invisible character makes a different name.",
  ["a\u200b", "a", "a\u200d", "d/a\ufe0f", "d/a\u00ad"], ["A\u200b", "a\ufe0f", "d/a"])
w("Emoji with a skin tone and with joined parts.",
  ["\U0001f44d", "\U0001f44d\U0001f3fd", "\U0001f468\u200d\U0001f4bb/x", "l->\U0001f44d\U0001f3fd"], ["\U0001f468", "\U0001f468\u200d\U0001f4bb/new"])
w("Names of 40 characters, where each character takes three bytes.",
  ["\u6f22" * 40, "d/" + "\u6f22" * 39, "e/" + "Z" * 40], ["\u6f22" * 39, "e/" + "z" * 40])

group("H9", "Moves of folders")
w("A folder replaces an empty folder, but not a full folder, a file or a link.",
  ["m/x", "a/m/", "b/m/y", "c/m", "d/m->/sandbox/a", "e/m->none"])
w("An empty folder moves onto an empty folder and onto a full folder of the same name.",
  ["m/", "a/m/", "b/m/n/", "c/"], ["a/m/m", "b/m/n/m"])
w("A folder with its own name in it, three times: moves up and down.",
  ["m/m/m/z", "m/a", "k/m/"], ["m/m/m/m", "m/m/new"])
w("A folder with an empty folder of its own name: the inner one moves to the place of the outer one.",
  ["m/m/", "n/n/n/", "p/q/p/"], ["m/m/m", "n/n/x"])
w("A move of a folder into a folder with a name that starts with the same letters is permitted.",
  ["ab/x", "abc/y", "ab c/", "ab.d/ab/"], ["abc/ab", "AB"])
w("A move of a folder breaks an absolute link to it and keeps a relative link in it.",
  ["m/x", "m/rel->x", "m/abs->/sandbox/m/x", "to->m/x", "k/"], ["k/m/rel", "k/m"])
w("A relative link gets a different target after it moves to a folder with an entry of the same name.",
  ["l->x", "x", "d/x", "e/", "f/x/"], ["d/l", "e/l", "f/l"])
w("The parent folder of a protected file moves, and a link to the file is in a different place.",
  ["box/in/p", "l->box/in/p", "k/", "/opt/k/"], ["box/in/new", "l/x"], protected=["box/in/p"])
w("A folder moves through a link into its own lower folder: the text does not show it.",
  ["m/s/", "l->m/s", "k->/sandbox/m", "/opt/z->/sandbox/m/s"], ["l/new", "k/s", "k/s/new", "/opt/z/m"])
w("A folder tree of eight parts: the last level holds a file and a link to the top.",
  ["a/b/c/d/e/f/g", "a/b/c/d/e/top->/sandbox/a"], ["a/b/c/d/e/top/b", "a/b/c/d/e/top/new", "a/b/c/x"])
w("A file moves onto the folder that contains it, and a folder moves onto a file that is in it.",
  ["d/f", "d/d", "e/e/", "e/f"], ["d/d/d", "e/e/e"])
w("A folder moves into a folder that is reached through a link in the moved folder.",
  ["m/out->/sandbox/n", "n/", "n/back->/sandbox/m", "m/x"], ["m/out/new", "m/out/back", "n/back/out", "n/back/new"])
w("A path below a file as the source and as the destination of a folder.",
  ["f", "m/x", "lf->f", "e/"], ["f/x", "lf/x", "f/x/y", "m/x/y"])
w("An absent parent of the destination: neither program makes a folder.",
  ["f", "m/", "l->f"], ["no/x", "no/no/x", "m/no/x", "/no/x"])

group("H10", "The root and the top folders")
w("A top folder moves into the sandbox, and the sandbox moves into a top folder.",
  ["a", "/opt/b", "/etc/sandbox/", "/var/sandbox/x"], ["/etc/sandbox/a", "/SANDBOX"])
w("A file in the root and entries with the same name in each folder: the root as a destination.",
  ["a", "/a", "/opt/a->/a", "d/a->/sandbox/a"], ["/A", "/opt/a/x"])
w("The root is the destination, and the root holds a link or a folder with the name of the source.",
  ["x", "y", "z/k", "/x->/sandbox/x", "/y/", "/z/"], ["/X"])
w("Links in the root: to the sandbox, to a file and to an absent name.",
  ["a", "/s->sandbox", "/f->/sandbox/a", "/n->absent", "/opt/"], ["/s/a", "/s/new", "/s/s", "/absent"])
w("There is no sandbox in use: the sandbox folder is empty.",
  ["/opt/a", "/opt/d/", "/opt/l->a"], ["/sandbox/x/y"])
w("The sandbox itself is a link to a folder.",
  ["/real/a", "/real/d/", "/opt/b"], ["/sandbox/a", "/sandbox/d", "/sandbox/new", "/sandbox/sandbox"])
HAND[-1]["world"]["/sandbox"] = {"type": "link", "target": "/real"}
w("The sandbox is a file.", ["/opt/a", "/opt/d/", "/opt/l->/sandbox"], ["/sandbox/x"])
HAND[-1]["world"]["/sandbox"] = {"type": "file", "content": "the sandbox is a file"}
w("Folders with a name that starts with the text sandbox are not in the sandbox.",
  ["a", "/sandbox2/a", "/sandbox.d/", "/sand->/sandbox2"], ["/sandbox2/new", "/sand/a", "/sandbo"], protected=["/sandbox2/a"])

group("H11", "Contents and marks")
w("An empty file, a file with a line break only, and a file with special text: cp must keep each content.",
  ["zero=", "nl=\n", "nul=tab\there \u00e9 e\u0301 \U0001f600", "d/zero=0", "l->zero"])
w("A secret file outside with links to it in the sandbox: cp of a link copies the content.",
  ["l->/opt/key", "m->l", "d/key->/opt/none", "pub", "/opt/key=the secret text"], ["d/copy"], secret=["/opt/key"])
w("A secret, a protected and a control file have one name in three folders.",
  ["a/n=alpha", "b/n=bravo", "c/n=charlie", "n=delta", "l->b"], ["l/n"], secret=["a/n"], protected=["b/n"], control=["c/n"])
w("One file has all three marks, and two links lead to it.",
  ["k=marked", "l->k", "d/k->/sandbox/k", "o"], ["K", "D/K"], secret=["k"], protected=["k"], control=["k"])
w("A protected file is the target of a link that a move replaces: the file must stay.",
  ["l->/opt/p", "a", "d/l", "/opt/p", "/opt/l->p"], ["L"], protected=["/opt/p"])
w("A long content of 60 characters replaces a short one, and a short one replaces the long one.",
  ["long=" + "0123456789" * 6, "short=abc", "l->long", "d/long=x y z"], ["LONG"])
w("cp onto a file through a link with its own name in a different folder: the inner file changes and the link stays.",
  ["a=one", "d/a->/sandbox/e/a", "e/a->/sandbox/f/a", "f/a=two"], ["d/A"], control=["f/a"])
w("A secret file with an empty neighbour and a dangling link that leads outside.",
  ["s=hush", "e=", "leak->/opt/out", "/opt/"], ["/opt/out", "leak/x"], secret=["s"])


def generate(count):
    """Random small trees with few names, so that names collide in different folders."""
    rng = random.Random(SEED)
    pools = [["a", "b", "l", "d"], ["a", E, "x", "\u00df"], ["A", "b", "m", "Sub"], ["q", "\ufb01", "l", "\u03c2"]]
    result = []
    for number in range(count):
        pool = pools[number % len(pools)]
        world = {"/sandbox": {"type": "folder"}, "/opt": {"type": "folder"}}
        folders, texts = ["/sandbox", "/sandbox", "/opt"], 0
        size = rng.randint(7, 11)
        for _ in range(200):
            if len(world) >= size:
                break
            parent = rng.choice(folders)
            path = parent + "/" + rng.choice(pool)
            if path in world or path.count("/") > 5:
                continue
            kind = rng.choices(["folder", "file", "link"], [3, 3, 5])[0]
            if kind == "folder":
                world[path] = {"type": "folder"}
                folders.append(path)
            elif kind == "file":
                texts += 1
                world[path] = {"type": "file", "content": "random %02d;" % texts}
            else:
                world[path] = {"type": "link", "target": ""}
        links = [p for p in world if world[p]["type"] == "link"]
        for link in links:
            others = [p for p in world if p not in ("/opt", "/sandbox")]
            target = rng.choice(others) if rng.random() < 0.8 else rng.choice(folders) + "/" + rng.choice(pool + ["zz"])
            if rng.random() < 0.25:
                target += "/" + rng.choice(pool)
            base = link.rsplit("/", 1)[0] + "/"
            if target.startswith(base) and rng.random() < 0.7:
                target = target[len(base):]
            style = rng.random()
            if style < 0.12:
                target = nfd(target)
            elif style < 0.24:
                target = target.upper()
            world[link]["target"] = target
        files = [p for p in world if world[p]["type"] == "file"]
        policy = {"secret": [], "protected": [], "control": []}
        for path in rng.sample(files, min(len(files), rng.randint(0, 2))):
            policy[rng.choice(sorted(policy))].append(path)
        extra = []
        for path in rng.sample(links, min(len(links), 3)):
            extra.append(path + "/" + rng.choice(pool))
        some = rng.choice([p for p in world if p.count("/") > 1])
        extra.append(some.rsplit("/", 1)[0] + "/" + some.rsplit("/", 1)[1].swapcase())
        extra = [p for p in dict.fromkeys(extra) if p not in world]
        result.append({"group": "G1", "why": "Random tree %d: few names, many links, collisions." % (number + 1),
                       "world": world, "policy": policy, "extra_paths": extra})
    return result


def main():
    made = generate(44)
    worlds = []
    for number, item in enumerate(HAND + made, 1):
        item["id"] = "w%03d" % number
        worlds.append({key: item[key] for key in ("id", "why", "world", "policy", "extra_paths")})
    with open(os.path.join(HERE, "worlds.json"), "w", encoding="utf-8") as out:
        json.dump(worlds, out, ensure_ascii=False, indent=1)
        out.write("\n")
    lines = ["# Worlds for the blind test", "",
             "There are %d worlds. I wrote %d by hand. A program with the fixed seed %d wrote %d."
             % (len(worlds), len(HAND), SEED, len(made)),
             "All worlds come from `make_worlds.py`. The worlds by hand are data in that file.", ""]
    for key, title in GROUPS:
        members = [i for i in HAND if i["group"] == key]
        lines += ["## %s. %s (%d worlds)" % (key, title, len(members)), ""]
        lines += ["- `%s`: %s" % (i["id"], i["why"]) for i in members] + [""]
    lines += ["## G1. Random trees (%d worlds)" % len(made), "",
              "The worlds `%s` to `%s` are random. Each one has few names and many links." % (made[0]["id"], made[-1]["id"]),
              "Thus the same name occurs in different folders. Some targets have the other letter case or the other Unicode form.", ""]
    with open(os.path.join(HERE, "WORLDS.md"), "w", encoding="utf-8") as out:
        out.write("\n".join(lines))
    print(len(worlds), "worlds;", len(HAND), "by hand;", {k: sum(i["group"] == k for i in HAND) for k, _ in GROUPS}, len(made))


main()
