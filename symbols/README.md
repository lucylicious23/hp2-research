# Symbols for Ghidra

Names, comments and missing function entries for `NFSHP2.exe` version 1.32.20-R (patch 242). The executable is not included. Apply these files to your own copy.

The executable has no debug symbols and no RTTI. The names come from:

- EA's debug strings in the binary, such as `Class::Method` in assertion and log messages,
- recovered vtables and constructors,
- the analysis reports written for HP2Menu, with a confidence level,
- names checked by hand while building the menu.

The comment field of each name says where it came from.

## Files

| File | Contents |
|---|---|
| `names_merged.tsv` | About 5,000 names for functions and data: `address`, `func` or `data`, `name` (`Class::Method` allowed), `comment` |
| `missing_funcs.tsv` | Function entries that Ghidra's analysis misses: `address`, `missing` or `inside`, `containing function`, `sources` (vtable slots, pointer tables). Only `missing` rows are used. |
| `classes.tsv` | 464 recovered vtables: `vtable`, `slots`, `parent`, `name candidates`, `constructors/destructors`, `members` |
| `ghidra/HP2Fixup.java` | Creates the missing functions from `missing_funcs.tsv` |
| `ghidra/HP2Names.java` | Applies the names and comments from `names_merged.tsv` |
| `ghidra/HP2Export.java` | Exports a function index, string references and a decompilation of every function |

Addresses are virtual addresses with the default image base `0x400000`.

## Applying the names

The names were applied with Ghidra 11.2 and JDK 21 in headless mode.

**In the Ghidra interface**

1. Import `NFSHP2.exe` and let the default analysis run.
2. Add the `ghidra` folder in the Script Manager (*Manage Script Directories*).
3. Run `HP2Fixup.java` and choose `missing_funcs.tsv`.
4. Run `HP2Names.java` and choose `names_merged.tsv`.

**Headless**

```
analyzeHeadless <project folder> NFSHP2 -import NFSHP2.exe ^
  -scriptPath ghidra ^
  -postScript HP2Fixup.java missing_funcs.tsv ^
  -postScript HP2Names.java names_merged.tsv
```

Use paths without spaces for the headless run.

## Exporting

`HP2Export.java` writes `functions.tsv` (address, name, size, caller and callee counts, referenced strings), `strings_xref.tsv` and a full decompilation into a folder `_RE` next to the executable, or into the folder given as its first argument. The [tools](../tools/README.md) read these files.
