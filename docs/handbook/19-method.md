# 19. Method

## Contents

- [Static analysis](#static-analysis)
- [Recovering names](#recovering-names)
- [Checking the game data](#checking-the-game-data)
- [Running-game tests](#running-game-tests)
- [Limits](#limits)

## Static analysis

The research uses Ghidra 11.2 to analyse the 32-bit PC executable.

The target is `NFSHP2.exe` version `1.32.20-R`, official patch 242, with image base `0x400000` and PE timestamp `0x3DDD5A2C`.

The analysis follows function calls, branch conditions, virtual methods, global variables and accesses to object fields.

The addresses in this handbook refer to that particular build.

The project does not attempt to rebuild an identical executable from reconstructed source.

## Recovering names

The executable contains no debug symbols or RTTI. It retains a considerable number of useful strings.

These include allocation tags, error messages, original source paths, class names, GUI registrations, EAGL symbols and configuration keys.

Constructors reveal vtable assignments. Related methods often access the same object fields. Comparing these accesses helps identify both the object and its purpose.

Virtual methods require particular attention. Some appear only as entries in vtables and have no direct call to their address.

The published [symbol tables](../../symbols/README.md) provide names and comments for use with Ghidra. Some names come from original strings. Others describe a role reconstructed from the code.

## Checking the game data

The research compares the executable's readers with vehicle settings, AI configuration, track files, GUI layouts, audio banks, model resources and particle definitions.

A string in an executable does not establish that the corresponding feature still works. A configuration key can be absent, ignored, rejected or overwritten.

Likewise, an index can describe resources whose actual data is missing.

The [research tools](../../tools/README.md) help examine archives, object symbols, class information and unused speech.

The examined installation contains some modified data. Specific file measurements should therefore be compared with the reader's own installation where differences matter.

## Running-game tests

[HP2Menu](https://github.com/lucylicious23/HP2Menu) uses the game's own vehicle, camera, AI, replay, graphics and sound systems.

Its documented tests provide practical checks of the static findings.

A successful feature can confirm several connected functions. For example, long-distance teleportation checks track loading, ground projection, native vehicle placement and camera tracking together.

The [feature list](https://github.com/lucylicious23/HP2Menu/blob/main/docs/FEATURES.md) distinguishes tested, partly tested and untested implementations.

The handbook also identifies observations from individual documented game tests. No new running-game tests were performed as part of preparing this edition.

## Limits

Decompiler output is a reconstruction of compiled instructions.

Common sources of error include:

- Missing arguments
- Incorrect types
- Unrecognised `ECX` receivers
- Misleading return values
- Combined local variables
- Ambiguous floating-point expressions
- Incorrect object boundaries
- Unresolved virtual calls

The steering calculation at `0x427460` illustrates the problem. A loop counter can appear as an extremely small float even though its underlying representation is an integer count of four.

The replay comparison at `0x533123` is another example. The reconstructed floating-point expression is complicated, while the ordinary finite-value behaviour requires exact numerical equality.

The most reliable conclusions combine machine-level behaviour, control flow, strings, repeated structure accesses, game data and observed results in the running game.

The published repository contains the findings and supporting tools. It contains no game code or decompiled code.

[Handbook](README.md) · [Previous: Open questions](18-open-questions.md) · [Next: Glossary](20-glossary.md)
