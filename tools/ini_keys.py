"""Compare INI keys/sections present in the game's .ini files with identifier-like strings inside NFSHP2.exe.

Usage: python ini_keys.py <game_root> <out_dir>
Writes ini_keys_used.tsv (key -> files) and exe_only_identifiers.txt (strings in the EXE that look like
ini keys but never appear in any shipped .ini -> candidates for hidden / unused settings).
"""
import os, re, sys, collections

if len(sys.argv) < 3:
    sys.exit(__doc__)  # no arguments: print the usage
root, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
keys = collections.defaultdict(set)
sections = collections.defaultdict(set)
for dp, dn, fn in os.walk(root):
    if any(x in dp for x in ("_RE", "_backup", "HP2Tuner")):
        continue
    for f in fn:
        if not f.lower().endswith((".ini", ".adf", ".gui", ".gdc", ".ctrls")):
            continue
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, root)
        for line in open(p, encoding="latin1", errors="replace"):
            line = line.split(";")[0].split("//")[0].strip()
            m = re.match(r"^\[([^\]]+)\]", line)
            if m:
                sections[m.group(1).lower()].add(rel)
                continue
            m = re.match(r"^([A-Za-z_][\w.\[\]]*)\s*=", line)
            if m:
                keys[m.group(1).lower()].add(rel)

with open(os.path.join(out, "ini_keys_used.tsv"), "w", encoding="utf-8") as fh:
    for k in sorted(keys):
        files = sorted(keys[k])
        fh.write("%s\t%d\t%s\n" % (k, len(files), ", ".join(files[:6]) + (" ..." if len(files) > 6 else "")))

exe = open(os.path.join(root, "NFSHP2.exe"), "rb").read()
cands = set()
for m in re.finditer(rb"[A-Za-z_][A-Za-z0-9_.]{3,40}\x00", exe):
    s = m.group()[:-1].decode()
    if not re.search(r"[a-z]", s):        # skip ALLCAPS noise
        continue
    if re.fullmatch(r"[a-z]+", s) and len(s) < 6:
        continue
    cands.add(s)

used = set(keys) | set(sections)
exe_hits = sorted(s for s in cands if s.lower() in used)
exe_only = sorted(s for s in cands if s.lower() not in used and (re.search(r"[a-z][A-Z]", s) or "_" in s))
with open(os.path.join(out, "exe_only_identifiers.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(exe_only))
print("ini keys in data files:", len(keys), " sections:", len(sections))
print("identifier strings in EXE that match a shipped ini key/section:", len(exe_hits))
print("identifier strings in EXE never used in shipped ini files:", len(exe_only))
