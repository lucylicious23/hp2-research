"""Find code addresses Ghidra did not turn into functions.

Sources: (1) slots of every vtable in classes.tsv, (2) any run of >=3 consecutive .text pointers in .rdata/.data
(function pointer tables, callbacks), (3) direct E8 call targets.
A target counts as missing when it is no function entry in functions.tsv. Targets inside an existing function body are
reported separately (possible wrong function boundary). Targets must start with a plausible prologue/instruction.
Usage: python missing_funcs.py <NFSHP2.exe> <_RE dir> <out.tsv>
"""
import bisect, csv, os, struct, sys
import pefile, capstone

if len(sys.argv) < 4:
    sys.exit(__doc__)  # no arguments: print the usage
exe, redir, out = sys.argv[1:4]
pe = pefile.PE(exe)
B = pe.OPTIONAL_HEADER.ImageBase
text = next(s for s in pe.sections if s.Name.startswith(b".text"))
TS, TE = B + text.VirtualAddress, B + text.VirtualAddress + text.Misc_VirtualSize
tdata = text.get_data()
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

rows = list(csv.reader(open(os.path.join(redir, "functions.tsv"), encoding="utf-8"), delimiter="\t"))[1:]
entries = sorted(int(r[0], 16) for r in rows)
size = {int(r[0], 16): int(r[2]) for r in rows}
eset = set(entries)


def containing(a):
    i = bisect.bisect_right(entries, a) - 1
    if i >= 0 and a < entries[i] + max(size[entries[i]], 1):
        return entries[i]
    return None


def plausible(a):
    off = a - TS
    try:
        ins = list(md.disasm(tdata[off:off + 32], a, 4))
    except Exception:
        return False
    if len(ins) < 2:
        return False
    if tdata[off] in (0x00, 0xCC):
        return False
    return ins[0].mnemonic not in ("add", "int3", "invalid")


cands = {}
# (1) vtables
for r in list(csv.reader(open(os.path.join(redir, "classes.tsv"), encoding="utf-8"), delimiter="\t"))[1:]:
    vt, n = int(r[0], 16), int(r[1])
    for i in range(n):
        v = struct.unpack("<I", pe.get_data(vt - B + i * 4, 4))[0]
        cands.setdefault(v, set()).add("vt_%08x[%d]" % (vt, i))
# (2) pointer tables in data sections
for s in pe.sections:
    if s.Name.startswith(b".text"):
        continue
    d = s.get_data()
    base = B + s.VirtualAddress
    run = []
    for off in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, off)[0]
        if TS <= v < TE:
            run.append((base + off, v))
            continue
        if len(run) >= 3:
            for at, v2 in run:
                cands.setdefault(v2, set()).add("tbl_%08x" % run[0][0])
        run = []
# (3) direct calls
for off in range(len(tdata) - 5):
    if tdata[off] == 0xE8:
        v = (TS + off + 5 + struct.unpack_from("<i", tdata, off + 1)[0]) & 0xFFFFFFFF
        if TS <= v < TE and v not in eset:
            cands.setdefault(v, set()).add("call")

missing, inside = [], []
for a, src in sorted(cands.items()):
    if a in eset or not (TS <= a < TE):
        continue
    srcs = sorted(src)
    if srcs == ["call"] and len(src) == 1:
        # calls from random data bytes are noise unless several distinct callers exist -> keep only vtable/table refs
        continue
    if not plausible(a):
        continue
    c = containing(a)
    (inside if c else missing).append((a, c, srcs))

with open(out, "w", encoding="utf-8") as fh:
    for a, c, srcs in missing:
        fh.write("%08x\tmissing\t\t%s\n" % (a, ",".join(srcs[:4])))
    for a, c, srcs in inside:
        fh.write("%08x\tinside\t%08x\t%s\n" % (a, c, ",".join(srcs[:4])))
print("missing:", len(missing), " inside other function:", len(inside))
print("vtable-referenced missing:", sum(1 for m in missing if any(s.startswith("vt_") for s in m[2])))
for a, c, s in missing[:12]:
    print("  %08x %s" % (a, ",".join(s[:3])))
print("0x48ed10 ->", [(hex(a), st) for a, c, st in missing + inside if a == 0x48ED10])
