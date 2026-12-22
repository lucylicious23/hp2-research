# Need for Speed: Hot Pursuit 2 PC research handbook

This handbook describes how the PC version of *Need for Speed: Hot Pursuit 2* works. It follows the game from startup through race preparation, driving physics, AI, police pursuits, rendering, audio and replay playback. It also documents the data structures, configuration files and unused features that survive in the executable.

## Target version

| Property | Value |
|---|---|
| Game | Need for Speed: Hot Pursuit 2 |
| Developer | EA Seattle |
| Platform | Windows PC |
| Executable | `NFSHP2.exe` |
| Version | `1.32.20-R` |
| Official patch | 242 |
| Build date | 21 November 2002 |
| PE timestamp | `0x3DDD5A2C` |
| Image base | `0x400000` |
| Architecture | 32-bit x86 |
| Compiler | Microsoft Visual C++ 6.0 |

All absolute addresses refer to this build. Other versions have different addresses.

## Evidence levels

- **Tested in the game** means that the behaviour was observed in the running game, usually through [HP2Menu](https://github.com/lucylicious23/HP2Menu).
- **Derived from the code** means that the finding comes from static analysis of the executable or examination of its data. It has not necessarily been tested in the game.
- **Not confirmed** identifies an interpretation, incomplete implementation or open question.

Unless a passage says otherwise, technical descriptions, addresses and structure layouts are derived from the code. A successful test of a feature establishes the observed behaviour. It does not establish every interpretation of the underlying code.

The test results are up to date with HP2Menu 0.39.

The installation used for the research contains some modified data. Measurements of individual configuration files describe the examined installation. They may differ from other installations.

## Contents

| Chapter | Subject |
|---|---|
| [0. Summary](00-summary.md) | The executable, research coverage and ten notable findings |
| [1. Engine structure](01-engine-structure.md) | Startup, subsystems, memory, configuration and resource formats |
| [2. Time and simulation](02-time-and-simulation.md) | The simulation clocks, fixed time steps and update order |
| [3. Race flow, career and profiles](03-race-flow-and-profiles.md) | Race classes, results, career events, unlocks and savegames |
| [4. Vehicles and their lifecycle](04-vehicles.md) | Vehicle construction, model IDs, resource caches and damage |
| [5. Driving physics](05-driving-physics.md) | The engine, gearbox, tyres, suspension, aerodynamics and collisions |
| [6. Input and driver control](06-input-and-driver-control.md) | Driving commands, input filtering, controllers and autopilot |
| [7. AI and traffic](07-ai-and-traffic.md) | Road graphs, driver behaviour, rubber banding and traffic |
| [8. Police and pursuits](08-police-and-pursuits.md) | Detection, pursuit levels, pursuits, arrests and support |
| [9. Camera system](09-camera-system.md) | Camera controllers, jump cameras, collision and the HUD |
| [10. Tracks and streaming](10-tracks-and-streaming.md) | Track sections, world objects, collision geometry and teleportation |
| [11. Rendering and effects](11-rendering-and-effects.md) | Direct3D, lighting, fog, shadows, particles and weather |
| [12. Audio and music](12-audio-and-music.md) | Engine sounds, sound banks, music, radio and acoustic zones |
| [13. Replay system](13-replay-system.md) | Recording format, playback, synchronisation and the hidden pause-menu button |
| [14. Network and multiplayer](14-network-and-multiplayer.md) | Network sessions, vehicles and multiplayer race flow |
| [15. Cut content and developer switches](15-cut-content.md) | Unused resources, dormant systems and command-line options |
| [16. How the systems connect](16-system-connections.md) | How changes in one subsystem affect the rest of the game |
| [17. Address reference](17-address-reference.md) | Functions, call sites, global variables and calling conventions |
| [18. Open questions](18-open-questions.md) | Remaining technical questions and useful tests |
| [19. Method](19-method.md) | Static analysis, naming, runtime tests and their limits |
| [20. Glossary](20-glossary.md) | Engine terminology, abbreviations and reverse engineering terms |

## Related material

- [Research overview](../overview.md)
- [Ghidra symbols](../../symbols/README.md)
- [Published symbol table](../../symbols/names_merged.tsv)
- [Research tools](../../tools/README.md)
- [HP2Menu](https://github.com/lucylicious23/HP2Menu)
- [HP2Menu feature and test list](https://github.com/lucylicious23/HP2Menu/blob/main/docs/FEATURES.md)

This is an unofficial fan project. The handbook contains no game files, game code or decompiled code. You need your own copy of the game.
