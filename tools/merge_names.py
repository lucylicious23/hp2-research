"""Merge all naming sources into one TSV for HP2Names.java.

Priority (first wins per address): manual_names.tsv > codex high > class_names.tsv > codex medium > names.tsv (auto ini/eagl/args).
Codex reports are Markdown files containing fenced TSV lines: address<TAB>name<TAB>confidence<TAB>evidence.

Usage: python merge_names.py <_RE dir> <out.tsv> <codex_report.md> [more reports...]
"""
import os, re, sys

if len(sys.argv) < 4:
    sys.exit(__doc__)  # no arguments: print the usage
redir, out = sys.argv[1], sys.argv[2]
reports = sys.argv[3:]
funcs = {}
for line in list(open(os.path.join(redir, "functions.tsv"), encoding="utf-8"))[1:]:
    p = line.split("\t")
    funcs[int(p[0], 16)] = p[1]
NAME = re.compile(r"^[A-Za-z_~][A-Za-z0-9_~]*(::[A-Za-z_~][A-Za-z0-9_~]*)*$")


def read_tsv(path):
    rows = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3:
                rows.append((int(p[0], 16), p[1], p[2], p[3] if len(p) > 3 else ""))
    return rows


codex = {"high": [], "medium": []}
rejected = []
for rep in reports:
    if not os.path.exists(rep):
        continue
    tag = os.path.basename(rep).replace("_report.md", "")
    for line in open(rep, encoding="utf-8"):
        p = [x.strip().strip("`") for x in line.rstrip("\n").split("\t")]
        if len(p) < 3 or not re.fullmatch(r"(0x)?[0-9a-fA-F]{6,8}", p[0]):
            continue
        addr = int(p[0], 16)
        name, conf = p[1], p[2].lower()
        if not NAME.match(name) or conf not in ("high", "medium", "low"):
            rejected.append((p[0], name, "bad name/conf"))
            continue
        kind = "func" if addr in funcs else "data"
        if kind == "func" and not funcs[addr].startswith(("FUN_", "Class_")) and "::vf" not in funcs[addr]:
            rejected.append((p[0], name, "already named %s" % funcs[addr]))
            continue
        if kind == "data" and not (0x65D000 <= addr < 0x860000):
            rejected.append((p[0], name, "not a function entry nor data address"))
            continue
        if conf in codex:
            codex[conf].append((addr, kind, name, "codex/%s %s: %s" % (tag, conf, p[3] if len(p) > 3 else "")))

## real class names for heuristic class labels (class_realnames.tsv: vtable \t RealName \t evidence)
real = {}
rn_path = os.path.join(redir, "class_realnames.tsv")
if os.path.exists(rn_path):
    guessed = {}
    for line in list(open(os.path.join(redir, "classes.tsv"), encoding="utf-8"))[1:]:
        p = line.rstrip("\n").split("\t")
        guessed[int(p[0], 16)] = p[3].split(",")[0].strip()
    for line in open(rn_path, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and int(p[0], 16) in guessed:
            real[guessed[int(p[0], 16)]] = p[1]


def realname(name):
    cls, sep, rest = name.partition("::")
    if sep and cls in real:
        meth = real[cls] if rest == cls else ("~" + real[cls] if rest == "~" + cls else rest)
        return real[cls] + "::" + meth
    return name


classes_rows = [(a, k, realname(n), c) for a, k, n, c in read_tsv(os.path.join(redir, "class_names.tsv"))]
print("class labels renamed via class_realnames.tsv:", sum(1 for (a, k, n, c), r in
      zip(read_tsv(os.path.join(redir, "class_names.tsv")), classes_rows) if n != r[2]))

sources = [
    ("manual", read_tsv(os.path.join(redir, "manual_names.tsv"))),
    ("codex-high", codex["high"]),
    ("classes", classes_rows),
    ("codex-medium", codex["medium"]),
    ("auto", read_tsv(os.path.join(redir, "names.tsv"))),
]
final, origin, used_names = {}, {}, {}
for src, rows in sources:
    for addr, kind, name, comment in rows:
        if addr in final:
            continue
        if name in used_names and used_names[name] != addr and kind == "data":
            continue
        final[addr] = (kind, name, comment)
        origin[addr] = src
        used_names.setdefault(name, addr)
with open(out, "w", encoding="utf-8") as fh:
    for a in sorted(final):
        k, n, c = final[a]
        fh.write("%08x\t%s\t%s\t%s\n" % (a, k, n, c.replace("\t", " ")[:300]))
from collections import Counter
print("merged:", len(final), dict(Counter(origin.values())), "codex rejected:", len(rejected))
for r in rejected[:20]:
    print("  rejected", r)
