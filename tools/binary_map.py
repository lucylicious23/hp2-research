"""Map NFSHP2.exe address ranges to subsystems using the strings each function references.

Usage: python binary_map.py <functions.tsv> <out.md>
"""
import re, sys, collections

if len(sys.argv) < 3:
    sys.exit(__doc__)  # no arguments: print the usage
src, out = sys.argv[1], sys.argv[2]
STOP = set("the and for not with this that from are was can has have into you your out all any but err error file "
           "failed invalid null true false none data size type name value list count unknown".split())
buckets = collections.defaultdict(lambda: {"funcs": 0, "bytes": 0, "named": 0, "words": collections.Counter(), "samples": []})
total = named_lib = 0
rows = list(open(src, encoding="utf-8"))[1:]
for line in rows:
    p = line.rstrip("\n").split("\t")
    if len(p) < 6:
        p += [""] * (6 - len(p))
    entry, name, size, callers, callees, strs = p[:6]
    a = int(entry, 16)
    b = buckets[a & ~0xFFFF]
    b["funcs"] += 1
    b["bytes"] += int(size)
    total += 1
    if not name.startswith(("FUN_", "thunk_FUN_", "Catch", "Unwind")):
        b["named"] += 1
        named_lib += 1
    for s in strs.split(" | "):
        if not s:
            continue
        for w in re.findall(r"[A-Za-z][A-Za-z_]{3,}", s):
            wl = w.lower()
            if wl not in STOP:
                b["words"][w] += 1
        if len(b["samples"]) < 6 and 4 < len(s) < 60 and not s.startswith("%"):
            b["samples"].append(s)

with open(out, "w", encoding="utf-8") as fh:
    fh.write("# NFSHP2.exe address map (64 KiB buckets)\n\n")
    fh.write("total functions: %d, with non-default names (FID/library/auto): %d\n\n" % (total, named_lib))
    fh.write("| range | funcs | code bytes | named | top string words | sample strings |\n|---|---|---|---|---|---|\n")
    for k in sorted(buckets):
        b = buckets[k]
        words = ", ".join(w for w, _ in b["words"].most_common(10))
        samples = " / ".join(s.replace("|", "/") for s in b["samples"])
        fh.write("| %06X-%06X | %d | %d | %d | %s | %s |\n" % (k, k + 0xFFFF, b["funcs"], b["bytes"], b["named"], words, samples))
print("functions:", total, "named:", named_lib)
