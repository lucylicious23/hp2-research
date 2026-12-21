"""Trace every dev switch (args object @ 0x83A5C0) through the Ghidra decompilation.

Usage: python trace_args.py <NFSHP2_decompiled.c> <args_table.txt> <out.md>
"""
import re, sys, collections

if len(sys.argv) < 4:
    sys.exit(__doc__)  # no arguments: print the usage
src, table, out = sys.argv[1:4]
ARGS = 0x83A5C0
VALUES = ARGS + 0x134
names = {}
for m in re.finditer(r"([0-9A-F]{2})=(\S+)", open(table).read()):
    names[int(m.group(1), 16)] = m.group(2)
idx_of = {}  # table index == id here (table is sorted by id 0..0x4c)

func = None
uses = collections.defaultdict(list)
for ln, line in enumerate(open(src, encoding="utf-8", errors="replace"), 1):
    m = re.match(r"// ==== (.+?) @ ([0-9a-f]+) ====", line)
    if m:
        func = "%s @ %s" % (m.group(1), m.group(2))
        continue
    for m in re.finditer(r"\bg_arg(val)?_([A-Za-z0-9_]+)", line):
        rev = {v: k for k, v in names.items()}
        if m.group(2) in rev:
            uses[("value" if m.group(1) else "flag", rev[m.group(2)])].append((func, ln, line.strip()))
    for m in re.finditer(r"DAT_00([0-9a-f]{6})", line):
        a = int(m.group(1), 16)
        if ARGS <= a < ARGS + 0x4d * 4:
            sid = (a - ARGS) // 4
            uses[("flag", sid)].append((func, ln, line.strip()))
        elif VALUES <= a < VALUES + 0x4d * 0x18:
            sid = (a - VALUES) // 0x18
            uses[("value", sid)].append((func, ln, line.strip()))

with open(out, "w", encoding="utf-8") as fh:
    fh.write("# HP2 dev switches -> code that reads them\n\n")
    for sid in sorted(names):
        f = uses.get(("flag", sid), [])
        v = uses.get(("value", sid), [])
        funcs = sorted({u[0] for u in f + v})
        fh.write("## %02X `%s`  (flag @ 0x%X, value @ 0x%X) - %d refs in %d functions\n" % (
            sid, names[sid], ARGS + sid * 4, VALUES + sid * 0x18, len(f) + len(v), len(funcs)))
        for fn, ln, code in (f + v)[:12]:
            fh.write("- `%s` L%d: `%s`\n" % (fn, ln, code[:160]))
        fh.write("\n")
print("done")
