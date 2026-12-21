# Hot Pursuit 2 PC Research

Reverse engineering of the PC version of *Need for Speed: Hot Pursuit 2* (2002, EA Seattle). It documents how the executable works: its architecture, physics, AI, police, rendering, replay system, audio, data formats, hidden settings and cut content. It also provides names for about 5,000 functions and variables, ready to apply in Ghidra.

This research is the foundation of [HP2Menu](https://github.com/lucylicious23/HP2Menu), an in-game mod menu for the game.

> Unofficial fan project. Not affiliated with or endorsed by Electronic Arts. *Need for Speed* and *Hot Pursuit 2* are trademarks of Electronic Arts Inc. This repository contains no game files, no game code and no decompiled code. You need your own copy of the game.

## Contents

- [What this is, and what it is not](#what-this-is-and-what-it-is-not)
- [Repository layout](#repository-layout)
- [Highlights](#highlights)
- [Target version](#target-version)
- [Getting started](#getting-started)
- [How this was made](#how-this-was-made)
- [License](#license)

## What this is, and what it is not

This is **not a matching decompilation**. A matching decompilation rebuilds source code that compiles back into an identical executable. This project analyses the original binary instead:

- The whole executable was decompiled with Ghidra and studied function by function.
- Functions, classes and data were named from EA's debug strings, recovered vtables, data flow and tests in the running game.
- Findings were checked by building on them. HP2Menu hooks into the game in many places, and each of its features marked *Tested* confirms the research behind it.

The decompiler output itself is not published. With the symbol tables here, you can reproduce it from your own copy of the game.

## Repository layout

| Folder | Contents |
|---|---|
| [docs/overview.md](docs/overview.md) | The research in short: executable, address map, engine overview, data formats, developer switches, hidden INI keys, cut content, bugs in the original |
| `docs/handbook/` | The full research handbook, chapter by chapter. Being translated into English. |
| [symbols](symbols/README.md) | Names, missing functions and recovered classes for Ghidra, and the scripts that apply them |
| [tools](tools/README.md) | Python tools: `.viv` archives, EAGL model objects, class recovery, name merging, cut speech |

## Highlights

- **Two threads.** The simulation runs at a fixed 60 Hz in its own thread, separate from rendering.
- **PS2 inheritance.** Models and animations are MIPS ELF object files from the PlayStation 2 version, linked by the PC executable at runtime.
- **Replays re-simulate the race.** The game records only each player's driving command per tick and plays a replay back by simulating the race again.
- **Developer switches.** 77 command-line switches; 36 still have code behind them, and the names of the other 41 hint at removed features such as split screen and playing as a cop.
- **Hidden settings.** INI keys that the game reads but no shipped file sets, for example `freezeCops`.
- **Cut content.** Three emergency vehicles, about 209 minutes of indexed speech without audio, a hidden replay button in the pause menu, an unused wet asphalt surface and a screen droplet effect that no shipped effect uses.
- **Bugs in the original.** The PC car loader writes the anti-roll bar values into the anti-dive and anti-squat fields, so the anti-roll bars stay at zero.

Details are in the [overview](docs/overview.md).

## Target version

All addresses are for `NFSHP2.exe` **version 1.32.20-R** (official patch 242): PE timestamp `0x3DDD5A2C` (21 November 2002), image base `0x400000`. The version string `1.32.20-R` is contained in the executable. Other versions have different addresses.

## Getting started

1. Load your own `NFSHP2.exe` (version 1.32.20-R) into Ghidra and let the default analysis run.
2. Apply the symbols as described in [symbols/README.md](symbols/README.md).
3. Read the [overview](docs/overview.md) for orientation.

## How this was made

One person did this research with heavy use of AI assistants: Anthropic's Claude and OpenAI Codex read the decompiled code, traced data flow and wrote the reports. Findings were checked against the binary and, where possible, in the running game through HP2Menu. The comment of each name in the symbol tables says where it came from. Corrections are welcome.

## License

The documentation, symbol tables and tools in this repository are released under the [MIT License](LICENSE). The game, its executable and its data remain the property of Electronic Arts.
