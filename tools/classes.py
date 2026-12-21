"""Recover C++ classes from NFSHP2.exe without RTTI.

Finds vtables (written by constructors/destructors as `mov [this+d], imm`), links derived->base
(base ctor/dtor called on the same `this`), records member sub-objects (ctor called on `this+d`)
and guesses class names from strings used by each class's own virtual methods.

Usage: python classes.py <NFSHP2.exe> <functions.tsv> <strings_xref.tsv> <out_dir>
Writes classes.tsv, class_tree.md, class_names.tsv (for make_names merge).
"""
import collections, os, re, struct, sys
import capstone, pefile
from capstone import x86

if len(sys.argv) < 5:
    sys.exit(__doc__)  # no arguments: print the usage
exe, ftsv, stsv, outdir = sys.argv[1:5]
os.makedirs(outdir, exist_ok=True)
pe = pefile.PE(exe)
B = pe.OPTIONAL_HEADER.ImageBase
secs = {s.Name.rstrip(b"\0").decode(): (B + s.VirtualAddress, B + s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData), s) for s in pe.sections}
TEXT = (secs[".text"][0], secs["PACODE"][1])
RDATA = secs[".rdata"][:2]
mem = {}


def u32(va):
    try:
        return struct.unpack("<I", pe.get_data(va - B, 4))[0]
    except Exception:
        return None


def is_code(v):
    return v is not None and TEXT[0] <= v < TEXT[1]


funcs, fsize = {}, {}
for line in list(open(ftsv, encoding="utf-8"))[1:]:
    p = line.rstrip("\n").split("\t")
    a = int(p[0], 16)
    funcs[a] = p[1]
    fsize[a] = int(p[2])

fstrings = collections.defaultdict(list)
for line in list(open(stsv, encoding="utf-8"))[1:]:
    p = line.rstrip("\n").split("\t")
    if len(p) < 3 or not p[2]:
        continue
    for f in p[2].split(","):
        fstrings[int(f, 16)].append(p[1])

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = True
REG = lambda r: md.reg_name(r) if r else None

vt_writes = collections.defaultdict(list)   # func -> [(order, vt, disp)]
this_calls = collections.defaultdict(list)  # func -> [(order, target, disp)]
for f, size in fsize.items():
    if not is_code(f):
        continue
    try:
        code = pe.get_data(f - B, min(max(size, 16), 0x3000))
    except Exception:
        continue
    alias = {"ecx": 0}          # register -> offset from this
    order = 0
    for ins in md.disasm(code, f):
        order += 1
        ops = ins.operands
        mn = ins.mnemonic
        if mn == "mov" and len(ops) == 2:
            d, s = ops
            if d.type == x86.X86_OP_MEM and s.type == x86.X86_OP_IMM and d.size == 4:
                base = REG(d.mem.base)
                if base in alias and d.mem.index == 0 and RDATA[0] <= (s.imm & 0xFFFFFFFF) < RDATA[1]:
                    v = s.imm & 0xFFFFFFFF
                    if is_code(u32(v)):
                        vt_writes[f].append((order, v, alias[base] + d.mem.disp))
            elif d.type == x86.X86_OP_REG:
                dr = REG(d.reg)
                if s.type == x86.X86_OP_REG and REG(s.reg) in alias:
                    alias[dr] = alias[REG(s.reg)]
                else:
                    alias.pop(dr, None)
        elif mn == "lea" and len(ops) == 2 and ops[0].type == x86.X86_OP_REG:
            dr = REG(ops[0].reg)
            m = ops[1].mem
            if REG(m.base) in alias and m.index == 0:
                alias[dr] = alias[REG(m.base)] + m.disp
            else:
                alias.pop(dr, None)
        elif mn == "call":
            if ops and ops[0].type == x86.X86_OP_IMM and "ecx" in alias:
                this_calls[f].append((order, ops[0].imm & 0xFFFFFFFF, alias["ecx"]))
            for r in ("eax", "ecx", "edx"):
                alias.pop(r, None)
        elif mn in ("ret", "jmp") and mn == "ret":
            break
        else:
            # any other write to a tracked register kills the alias
            if ins.regs_access()[1]:
                for r in ins.regs_access()[1]:
                    alias.pop(REG(r), None)

# vtable extents
vt_starts = sorted({v for ws in vt_writes.values() for _, v, _ in ws})
vt_set = set(vt_starts)
vt_slots = {}
for v in vt_starts:
    slots, a = [], v
    while True:
        t = u32(a)
        if not is_code(t) or (a != v and a in vt_set) or len(slots) > 400:
            break
        slots.append(t)
        a += 4
    vt_slots[v] = slots

writers = collections.defaultdict(set)      # vt -> funcs writing it at disp 0
for f, ws in vt_writes.items():
    for _, v, d in ws:
        if d == 0:
            writers[v].add(f)

primary_of = {}                              # func -> vt written at this+0 (last write = most derived)
for f, ws in vt_writes.items():
    w0 = [x for x in ws if x[2] == 0]
    if w0:
        primary_of[f] = w0[-1][1]

parent = {}
members = collections.defaultdict(set)
for f, ws in vt_writes.items():
    if f not in primary_of:
        continue
    v = primary_of[f]
    for _, tgt, disp in this_calls.get(f, []):
        w = primary_of.get(tgt)
        if w is None or w == v:
            continue
        if disp == 0:
            # base ctor/dtor: base vtable should not be longer than derived (allow small slack)
            if len(vt_slots[w]) <= len(vt_slots[v]) + 2:
                parent.setdefault(v, collections.Counter())[w] += 1
        else:
            members[v].add((disp, w))
parent = {v: c.most_common(1)[0][0] for v, c in parent.items()}
# break accidental cycles
for v in list(parent):
    seen, x = set(), v
    while x in parent:
        if x in seen:
            del parent[v]
            break
        seen.add(x)
        x = parent[x]

# name guessing: strings used by slots that the class overrides (not inherited) + its ctor/dtor
IDENT = re.compile(r"^(?:[A-Z][A-Za-z0-9]*::)*[A-Z][A-Za-z0-9_]{2,}$")
GENERIC = set("GWidget GDialog GInterface CHILDREN Graphics Model Path System List Unused Assertion".split())
names = {}
for v, slots in vt_slots.items():
    inherited = set(vt_slots.get(parent.get(v), []))
    own = [s for s in slots if s not in inherited]
    cand = collections.Counter()
    for fn in own + sorted(writers[v]):
        for s in fstrings.get(fn, []):
            s2 = s.split(".")[0] if re.match(r"^[A-Z]\w+\.m[A-Z]", s) else s
            if IDENT.match(s2):
                cand[s2] += 3 if fn in writers[v] else 1
    best = [c for c, _ in cand.most_common(6)]
    names[v] = best

# authoritative names: virtual GetClassName() stubs (`mov eax, "Name"; ret`), mostly slot 1
def stub_string(f):
    try:
        c = pe.get_data(f - B, 6)
    except Exception:
        return None
    if len(c) == 6 and c[0] == 0xB8 and c[5] == 0xC3:
        a = struct.unpack("<I", c[1:5])[0]
        try:
            s = pe.get_data(a - B, 64).split(b"\0")[0]
        except Exception:
            return None
        if len(s) >= 3 and all(32 <= ch < 127 for ch in s) and re.match(rb"^[A-Za-z_][\w:]*$", s):
            return s.decode()
    return None


real_name = {}
for v, slots in vt_slots.items():
    inherited = vt_slots.get(parent.get(v), [])
    for i in (1, 0):
        if i < len(slots) and (i >= len(inherited) or slots[i] != inherited[i]):
            s = stub_string(slots[i])
            if s:
                real_name[v] = (s, i)
                break

depth = {}


def get_depth(v):
    if v not in depth:
        depth[v] = 0 if v not in parent else get_depth(parent[v]) + 1
    return depth[v]


final = {}
used = collections.Counter()
for v in sorted(vt_starts, key=get_depth):
    if v in real_name:
        n = real_name[v][0]
    elif names[v] and names[v][0] not in GENERIC and (v not in parent or names[v][0] != final.get(parent[v])):
        n = names[v][0] + "_guess"
    else:
        n = "Class_%08x" % v
    n = n.replace("::", "_")
    used[n] += 1
    final[v] = n if used[n] == 1 else "%s_%d" % (n, used[n])

# function names: vftable labels, ctors/dtors, GetClassName, own virtual slots
slot_owner = {}
for v in sorted(vt_starts, key=get_depth):
    inherited = vt_slots.get(parent.get(v), [])
    for i, f in enumerate(vt_slots[v]):
        if i < len(inherited) and inherited[i] == f:
            continue
        slot_owner.setdefault(f, []).append((v, i))
calls_from = collections.defaultdict(set)
for f, cl in this_calls.items():
    for _, t, d in cl:
        calls_from[f].add(t)
out_names = []
for v in vt_starts:
    out_names.append(("%08x" % v, "data", "%s::vftable" % final[v], "recovered vtable, %d slots%s" % (
        len(vt_slots[v]), ", parent %s" % final[parent[v]] if v in parent else "")))
slot0 = {vt_slots[v][0]: v for v in vt_starts if vt_slots[v]}
for f, v in primary_of.items():
    if not funcs.get(f, "FUN_").startswith("FUN_"):
        continue
    is_dtor = any(f in calls_from.get(s0, ()) for s0, vv in slot0.items() if vv == v)
    n = final[v]
    out_names.append(("%08x" % f, "func", "%s::%s%s" % (n, "~" if is_dtor else "", n), "writes %s vftable" % n))
taken = {int(a, 16) for a, k, _, _ in out_names if k == "func"}
for f, owners in slot_owner.items():
    if f in taken or not funcs.get(f, "FUN_").startswith("FUN_"):
        continue
    roots_of = {o for o, _ in owners}
    if len(roots_of) != 1:
        continue          # shared by unrelated classes (stubs, purecall) -> leave alone
    v, i = owners[0]
    meth = "GetClassName" if v in real_name and real_name[v][1] == i else "vf%02d" % i
    out_names.append(("%08x" % f, "func", "%s::%s" % (final[v], meth), "virtual slot %d of %s" % (i, final[v])))
with open(os.path.join(outdir, "class_names.tsv"), "w", encoding="utf-8") as fh:
    for row in out_names:
        fh.write("\t".join(row) + "\n")
for v in vt_starts:
    names[v] = [final[v]] + [c for c in names[v] if c != final[v]]

with open(os.path.join(outdir, "classes.tsv"), "w", encoding="utf-8") as fh:
    fh.write("vtable\tslots\tparent\tname_candidates\tctors_dtors\tmembers\n")
    for v in vt_starts:
        fh.write("%08x\t%d\t%s\t%s\t%s\t%s\n" % (
            v, len(vt_slots[v]), "%08x" % parent[v] if v in parent else "",
            ", ".join(names[v]), ",".join("%08x" % f for f in sorted(writers[v])),
            ", ".join("+0x%x:%08x" % m for m in sorted(members[v]))))

children = collections.defaultdict(list)
for v, p in parent.items():
    children[p].append(v)
roots = [v for v in vt_starts if v not in parent]


def label(v):
    n = names[v][0] if names[v] else "?"
    return "%s `vt_%08x` (%d slots)" % (n, v, len(vt_slots[v]))


with open(os.path.join(outdir, "class_tree.md"), "w", encoding="utf-8") as fh:
    fh.write("# Recovered class hierarchy (vtable based, heuristic names)\n\n")
    fh.write("vtables: %d, with parent: %d, roots: %d\n\n" % (len(vt_starts), len(parent), len(roots)))

    def walk(v, depth):
        fh.write("%s- %s\n" % ("  " * depth, label(v)))
        for c in sorted(children.get(v, []), key=lambda x: -len(children.get(x, []))):
            walk(c, depth + 1)

    for r in sorted(roots, key=lambda x: (-len(children.get(x, [])), x)):
        if children.get(r) or names[r]:
            walk(r, 0)
print("vtables:", len(vt_starts), "parented:", len(parent), "roots:", len(roots),
      "with name guess:", sum(1 for v in names if names[v]))
