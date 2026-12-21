"""Recover g_Game subsystem slots: alloc tag -> slot offset -> constructor -> vtable (from Game::Game at 0x5398F0).

Usage: python subsystems.py <NFSHP2.exe> <_RE dir>   (writes subsystems.tsv and prints a table)
"""
import csv, os, struct, sys
import pefile, capstone

if len(sys.argv) < 3:
    sys.exit(__doc__)  # no arguments: print the usage
exe, redir = sys.argv[1:3]
pe = pefile.PE(exe)
B = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = False
ALLOC = 0x53BD70
funcs = {int(r[0], 16): r for r in list(csv.reader(open(os.path.join(redir, "functions.tsv"), encoding="utf-8"), delimiter="\t"))[1:]}
classes = {int(r[0], 16): r for r in list(csv.reader(open(os.path.join(redir, "classes.tsv"), encoding="utf-8"), delimiter="\t"))[1:]}


def cstr(a):
    try:
        return pe.get_data(a - B, 64).split(b"\0")[0].decode("latin1")
    except Exception:
        return None


def vtables_written_by(f, limit=0x400):
    """vtable immediates written via mov [reg], imm in the first bytes of f (ctor)."""
    out = []
    size = int(funcs[f][2]) if f in funcs else limit
    for i in md.disasm(pe.get_data(f - B, min(size, limit)), f):
        if i.mnemonic == "mov" and i.op_str.startswith("dword ptr [") and "], 0x" in i.op_str:
            v = int(i.op_str.split("], ")[1], 16)
            if v in classes:
                out.append(v)
        if i.mnemonic == "ret":
            break
    return out


start = 0x5398F0
size = int(funcs[start][2])
ins = list(md.disasm(pe.get_data(start - B, size), start))
rows = []
for k, i in enumerate(ins):
    if i.mnemonic == "call" and i.op_str == hex(ALLOC):
        tag = None
        for j in range(k - 1, max(k - 6, 0), -1):
            if ins[j].mnemonic == "push" and ins[j].op_str.startswith("0x"):
                s = cstr(int(ins[j].op_str, 16))
                if s and s.replace(":", "").replace("_", "").isalnum():
                    tag = s
                    break
        ctor, vts, slot = None, [], None
        for j in range(k + 1, min(k + 60, len(ins))):
            x = ins[j]
            if x.mnemonic == "call" and x.op_str.startswith("0x") and ctor is None and int(x.op_str, 16) != ALLOC:
                ctor = int(x.op_str, 16)
            if x.mnemonic == "mov" and x.op_str.startswith("dword ptr [e") and "], 0x" in x.op_str:
                v = int(x.op_str.split("], ")[1], 16)
                if v in classes:
                    vts.append(v)
            if x.mnemonic == "mov" and x.op_str.startswith("dword ptr [esi + 0x") or (x.mnemonic == "mov" and x.op_str.startswith("dword ptr [edi + 0x")):
                try:
                    slot = int(x.op_str.split("+ ")[1].split("]")[0], 16)
                except ValueError:
                    pass
                if slot is not None and slot < 0x100:
                    break
            if x.mnemonic == "call" and int(x.op_str, 16) == ALLOC if x.op_str.startswith("0x") else False:
                break
        if ctor and not vts:
            vts = vtables_written_by(ctor)
        rows.append((tag, slot, ctor, vts))

with open(os.path.join(redir, "subsystems.tsv"), "w", encoding="utf-8") as fh:
    fh.write("g_Game_offset\ttag\tctor\tvtables\n")
    for tag, slot, ctor, vts in rows:
        fh.write("%s\t%s\t%s\t%s\n" % (hex(slot) if slot is not None else "", tag, "%08x" % ctor if ctor else "",
                                       ",".join("%08x" % v for v in vts)))
        print("%-6s %-20s ctor=%-9s vt=%s" % (hex(slot) if slot is not None else "?", tag, "%08x" % ctor if ctor else "-",
                                             ",".join("%08x(%s)" % (v, classes[v][3].split(",")[0]) for v in vts[:3])))
