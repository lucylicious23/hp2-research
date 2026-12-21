"""HP2 reverse-engineering helpers: BIGF (.viv) archives and EAGL ELF (.o) objects.

  python hp2re.py viv-list  <file.viv>
  python hp2re.py viv-extract <file.viv> <outdir>
  python hp2re.py viv-extract-all <game_root> <outdir>
  python hp2re.py elf <file.o> [--relocs]
  python hp2re.py elf-summary <game_root> <out.tsv>
"""
import os, struct, sys, collections


# ---------------------------------------------------------------- BIGF (.viv)
def viv_entries(data):
    if data[:4] not in (b"BIGF", b"BIGH", b"BIG4"):
        raise ValueError("not a BIG archive: %r" % data[:4])
    count, hdr = struct.unpack(">II", data[8:16])
    pos, out = 16, []
    for _ in range(count):
        off, size = struct.unpack(">II", data[pos:pos + 8])
        end = data.index(b"\0", pos + 8)
        name = data[pos + 8:end].decode("latin1")
        pos = end + 1
        out.append((name, off, size))
    return out


def viv_extract(path, outdir):
    data = open(path, "rb").read()
    entries = viv_entries(data)
    for name, off, size in entries:
        dst = os.path.join(outdir, name.replace("/", os.sep).replace("\\", os.sep))
        dst = os.path.normpath(dst)
        if not dst.startswith(os.path.normpath(outdir)):
            raise ValueError("path escapes outdir: " + name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(data[off:off + size])
    return entries


# ---------------------------------------------------------------- ELF32 (.o)
SHT = {0: "NULL", 1: "PROGBITS", 2: "SYMTAB", 3: "STRTAB", 4: "RELA", 8: "NOBITS", 9: "REL"}
STB = {0: "LOCAL", 1: "GLOBAL", 2: "WEAK"}
STT = {0: "NOTYPE", 1: "OBJECT", 2: "FUNC", 3: "SECTION", 4: "FILE"}


def elf_parse(data):
    if data[:4] != b"\x7fELF":
        raise ValueError("not ELF")
    (e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
     e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from("<HHIIIIIHHHHHH", data, 16)
    secs = []
    for i in range(e_shnum):
        secs.append(struct.unpack_from("<IIIIIIIIII", data, e_shoff + i * e_shentsize))
    shstr = secs[e_shstrndx]

    def cstr(off):
        return data[off:data.index(b"\0", off)].decode("latin1")

    sections = []
    for i, s in enumerate(secs):
        name, typ, flags, addr, off, size, link, info, align, entsize = s
        sections.append(dict(idx=i, name=cstr(shstr[4] + name), type=typ, off=off, size=size, link=link, info=info, entsize=entsize))
    symbols = []
    for s in sections:
        if s["type"] != 2:
            continue
        strtab = sections[s["link"]]
        for i in range(s["size"] // 16):
            st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from("<IIIBBH", data, s["off"] + i * 16)
            nm = cstr(strtab["off"] + st_name) if st_name else ""
            sec = sections[st_shndx]["name"] if 0 < st_shndx < len(sections) else {0: "UND", 0xFFF1: "ABS", 0xFFF2: "COMMON"}.get(st_shndx, hex(st_shndx))
            symbols.append(dict(name=nm, value=st_value, size=st_size, bind=STB.get(st_info >> 4, st_info >> 4),
                                type=STT.get(st_info & 15, st_info & 15), section=sec))
    relocs = []
    for s in sections:
        if s["type"] not in (4, 9):
            continue
        symsec = sections[s["link"]]
        target = sections[s["info"]]["name"]
        ent = 12 if s["type"] == 4 else 8
        symlist = [x for x in symbols]  # single symtab assumed
        for i in range(s["size"] // ent):
            r_off, r_info = struct.unpack_from("<II", data, s["off"] + i * ent)
            si = r_info >> 8
            relocs.append((target, r_off, r_info & 0xFF, symlist[si]["name"] if si < len(symlist) else si))
    return dict(type=e_type, machine=e_machine, sections=sections, symbols=symbols, relocs=relocs)


def cmd_elf(path, show_relocs=False):
    e = elf_parse(open(path, "rb").read())
    print("e_type=%d e_machine=%d" % (e["type"], e["machine"]))
    print("-- sections")
    for s in e["sections"]:
        print("  [%2d] %-28s %-9s size=%d" % (s["idx"], s["name"], SHT.get(s["type"], s["type"]), s["size"]))
    print("-- symbols")
    for s in e["symbols"]:
        if s["name"]:
            print("  %-7s %-7s %-22s 0x%06x size=%-6d %s" % (s["bind"], s["type"], s["section"], s["value"], s["size"], s["name"]))
    if show_relocs:
        print("-- relocations")
        for r in e["relocs"]:
            print("  %-22s +0x%06x type=%d -> %s" % r)


def walk(root, ext):
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).split(os.sep)
        if any(x in rel for x in ("_RE", "_backup", "HP2Tuner")):
            continue
        for f in fn:
            if f.lower().endswith(ext):
                yield os.path.join(dp, f)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)  # no arguments: print the usage
    cmd = sys.argv[1]
    if cmd == "viv-list":
        data = open(sys.argv[2], "rb").read()
        for name, off, size in viv_entries(data):
            print("%10d  %s" % (size, name))
    elif cmd == "viv-extract":
        n = viv_extract(sys.argv[2], sys.argv[3])
        print("extracted", len(n))
    elif cmd == "viv-extract-all":
        root, out = sys.argv[2], sys.argv[3]
        total = 0
        for p in walk(root, ".viv"):
            rel = os.path.relpath(p, root)
            n = viv_extract(p, os.path.join(out, rel + "_"))
            total += len(n)
        print("extracted entries:", total)
    elif cmd == "elf":
        cmd_elf(sys.argv[2], "--relocs" in sys.argv)
    elif cmd == "elf-summary":
        root, out = sys.argv[2], sys.argv[3]
        und = collections.Counter()
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("file\tsymbol\tbind\ttype\tsection\tsize\n")
            for p in walk(root, ".o"):
                try:
                    e = elf_parse(open(p, "rb").read())
                except Exception as ex:
                    print("skip", p, ex)
                    continue
                for s in e["symbols"]:
                    if not s["name"]:
                        continue
                    if s["section"] == "UND":
                        und[s["name"]] += 1
                    fh.write("%s\t%s\t%s\t%s\t%s\t%d\n" % (os.path.relpath(p, root), s["name"], s["bind"], s["type"], s["section"], s["size"]))
        print("most common UNDEFINED symbols (resolved by the game's DynamicLoader):")
        for n, c in und.most_common(60):
            print("  %5d  %s" % (c, n))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
