"""Map INI keys to the struct offsets / globals they are stored into, per reading function.

Pattern in the decompilation:  IniFile::GetX(..., s_KEY_addr, &local_N)  ...  *(T *)(param_K + OFF) = local_N|fVarM
Usage: python ini_struct_map.py <NFSHP2_decompiled.c> <out.md> [<out.tsv>]
"""
import re, sys, collections

if len(sys.argv) < 3:
    sys.exit(__doc__)  # no arguments: print the usage
src, out = sys.argv[1], sys.argv[2]
tsv = sys.argv[3] if len(sys.argv) > 3 else None
GET = re.compile(r"(?:IniFile::Get|CarIni::Require)(Int|Float|String|Short)\([^;]*?(?:s_([A-Za-z_][A-Za-z0-9_]*?)_[0-9a-f]{8}|(&?DAT_[0-9a-f]+))[^;]*?,\s*(&?[A-Za-z_][A-Za-z0-9_\[\]]*)")
STORE = re.compile(r"^\s*\*\((float|int|undefined4|uint|short|undefined2|char|undefined|byte) \*\)\((param_\w+|\w+) \+ (0x[0-9a-f]+|\d+)\) =\s*(.+?);")
STORE_G = re.compile(r"^\s*(g_\w+|_?DAT_[0-9a-f]{8}) =\s*(.+?);")

lines = open(src, encoding="utf-8", errors="replace").read()
for a, n in (("FUN_004231f0", "CarIni::RequireInt"), ("FUN_004232d0", "CarIni::RequireFloat"), ("FUN_00423110", "CarIni::RequireString"), ("FUN_004233b0", "CarIni::RequireString")):
    lines = lines.replace(a + "(", n + "(")
lines = lines.split("\n")
func = None
results = collections.OrderedDict()
pending = []          # (key, type, var, line_index)
for i, line in enumerate(lines):
    m = re.match(r"// ==== (.+?) @ ([0-9a-f]+) ====", line)
    if m:
        func = "%s @ %s" % (m.group(1), m.group(2))
        pending = []
        continue
    g = GET.search(line)
    if g:
        key = g.group(2) or g.group(3)
        var = g.group(4).lstrip("&")
        pending.append([key, g.group(1), var, i])
        pending = pending[-4:]
        continue
    s = STORE.match(line)
    sg = STORE_G.match(line) if not s else None
    if (s or sg) and pending:
        rhs = s.group(4) if s else sg.group(2)
        for p in reversed(pending):
            if i - p[3] > 40:
                continue
            # direct copy of the temp, or a clamped/computed value right after reading it
            if re.search(r"\b%s\b" % re.escape(p[2]), rhs) or re.fullmatch(r"fVar\d+|iVar\d+|uVar\d+|bVar\d+ != 0|\(\w+\)\w+", rhs):
                target = ("%s+%s" % (s.group(2), hex(int(s.group(3), 0))), s.group(1)) if s else (sg.group(1), "global")
                results.setdefault(func, []).append((p[0], p[1], target[0], target[1], rhs))
                pending.remove(p)
                break

with open(out, "w", encoding="utf-8") as fh:
    fh.write("# INI key -> storage map (auto-extracted)\n\n")
    for f, rows in results.items():
        if len(rows) < 3:
            continue
        fh.write("## %s (%d keys)\n\n| key | ini type | stored at | c type | rhs |\n|---|---|---|---|---|\n" % (f, len(rows)))
        for k, t, tgt, ct, rhs in rows:
            fh.write("| %s | %s | %s | %s | `%s` |\n" % (k, t, tgt, ct, rhs[:50]))
        fh.write("\n")
if tsv:
    with open(tsv, "w", encoding="utf-8") as fh:
        for f, rows in results.items():
            for k, t, tgt, ct, rhs in rows:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (f, k, t, tgt, ct))
print("functions with mapped keys:", len(results), " total keys:", sum(len(r) for r in results.values()))

