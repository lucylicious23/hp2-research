# Tools

Python 3 scripts used for the research. Some need `pip install pefile capstone`.

## Game data

| Script | What it does |
|---|---|
| `hp2re.py` | Lists and extracts `.viv` archives (EA BIGF) and dumps EAGL model objects (MIPS ELF `.o`, with relocations). |
| `cut_speech.py` | Lists the speech banks that `speechdr.viv` indexes but the PC release ships without audio. |
| `ini_keys.py` | Compares the keys in the game's `.ini` files with key-like strings in the executable, to find hidden settings. |

```
python hp2re.py viv-list <file.viv>
python hp2re.py viv-extract <file.viv> <output folder>
python hp2re.py viv-extract-all <game folder> <output folder>
python hp2re.py elf <file.o> --relocs
python cut_speech.py <game folder>\audio\speech\english cut_speech.md
python ini_keys.py <game folder> <output folder>
```

## Binary analysis

These work on `NFSHP2.exe` and on the files that [`HP2Export.java`](../symbols/README.md#exporting) writes (`functions.tsv`, `strings_xref.tsv`, the decompilation).

| Script | What it does |
|---|---|
| `classes.py` | Recovers C++ classes without RTTI: vtables, base classes, member objects, name guesses from strings. |
| `missing_funcs.py` | Finds code that Ghidra did not turn into functions (vtable slots, pointer tables, call targets). |
| `subsystems.py` | Lists the subsystems of the root game object: allocation tag, slot, constructor, vtable. |
| `binary_map.py` | Maps address ranges of the executable to subsystems, from the strings each function uses. |
| `ini_struct_map.py` | Maps INI keys to the struct offsets and globals they are stored in. |
| `trace_args.py` | Traces every command-line developer switch to the code that reads it. |
| `make_names.py` | Generates names for INI variables, developer switches and EAGL bindings. |
| `merge_names.py` | Merges all name sources into one table for `HP2Names.java`, by priority. |

Run a script without arguments to see how to call it. The first lines of each script describe what it does.
