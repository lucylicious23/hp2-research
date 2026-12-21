# Research overview

How the PC version of *Need for Speed: Hot Pursuit 2* works, as far as this project has found out. All addresses are for `NFSHP2.exe` version 1.32.20-R (patch 242), image base `0x400000`.

The findings come from static analysis of the executable in Ghidra and from tests in the running game. Where a statement has only been derived from the code, it says so.

A longer handbook with chapter-by-chapter detail is being translated into English and will be added in `docs/handbook`.

## Contents

- [The executable](#the-executable)
- [Address map](#address-map)
- [Engine overview](#engine-overview)
- [Data formats](#data-formats)
- [Developer switches](#developer-switches)
- [Hidden INI keys](#hidden-ini-keys)
- [Cut content](#cut-content)
- [Bugs in the original](#bugs-in-the-original)
- [Limits](#limits)

## The executable

- Built with Microsoft Visual C++ 6.0. The PE timestamp is 21 November 2002 (`0x3DDD5A2C`), the build of patch 242. The version string `1.32.20-R` is in the binary.
- The retail executable was protected with SafeDisc. The analysis uses an executable without the protection layer, which contains the original code.
- No debug symbols and no RTTI. The binary contains many EA build paths (for example `C:\HP2\Net\Patch1\Code\Source\Sim\Physics\COLLIDE.c`) and `Class::Method` debug strings, which give real names to many functions.
- Third-party code: zlib, libpng 1.0.5, the GameSpy SDK, EA base libraries (file system, async file, timer, input) and EAGL, the EA Graphics Library.

## Address map

| Range | Contents |
|---|---|
| `0x400000`–`0x43FFFF` | Actors, camera controllers, car setup (suspension, brakes, damage), lights and glow |
| `0x440000`–`0x4AFFFF` | Front-end screens, HUD (speedometer, rev counter, map, ticker), credits, options |
| `0x4B0000`–`0x4CFFFF` | AI: police, helicopter and its projectiles, spike strips, traffic, racers, paths |
| `0x4D0000`–`0x4DFFFF` | Physics and collision, dynamic loader for EAGL objects |
| `0x4E0000`–`0x51FFFF` | Network, lobby, GameSpy master server and heartbeat, CD audio |
| `0x520000`–`0x53FFFF` | Application start, configuration, INI system, controllers, memory pools |
| `0x540000`–`0x57FFFF` | EAGL renderer: render methods, viewports, buffer manager, animation |
| `0x580000`–`0x5CFFFF` | GUI framework (`GWidget`, `GDialog`, `GListBox` and others), `GScript` |
| `0x5D0000`–`0x63FFFF` | C runtime, EA base libraries, DirectInput, zlib, libpng, network communication |
| `0x640000`–`0x65FFFF` | Thousands of small exception unwind funclets |

## Engine overview

**Root object.** A single game object (`g_Game`) owns about 36 subsystems, each created with its own allocation tag: track, world lights, front end, AI, audio, replay and others.

**Simulation.** The simulation runs at a fixed 60 Hz in its own thread, separate from rendering. Every value in seconds in the INI files is multiplied by 60 on load. The simulation rate itself is a variable (`0x7221F4`), which makes slow motion possible.

**Memory.** Fixed pools ("memory classes") are created in `Memory::InitClasses` (`0x53B9E0`): audio 10 MB, track 43 MB, level 1.6 MB, UI 4 MB, cars 7 MB, render 7.2 MB, characters 1.5 MB, replay 400 KB, INI files 64 KB. The UI and render pools are larger for Korean. Pools are filled with `0xBEEFBEEF`.

**Track streaming.** Only three track sections around the camera are loaded at any time. A car far from the camera drives on the AI path without physics, because no collision geometry is loaded there.

**Particles.** All particle effects share one fixed array of 450 entries at `0x6D42B0`. In busy races with traffic and police, it runs full. HP2Menu moves it to a larger block by rewriting the 19 constants that describe it.

**Replays.** The game does not record positions. It records the 8-byte driving command of each player per simulation tick and plays a replay back by resetting the track and simulating the race again. Any difference in the simulation makes the cars drift away from the recording. The game then stops the replay. The game's own random number generator is also consumed at render rate, by radio chatter, sounds and particles, so it cannot be relied on in replays.

**INI system.** The `IniFile` class (vtable `0x664DF4`) reads values with `GetInt` (`0x527560`), `GetFloat` (`0x527650`) and `GetString` (`0x527460`). A missing key leaves the default compiled into the executable. That is why hidden keys exist: keys the game reads but no shipped file sets.

**Front end.** The menus are fully data-driven. Around 300 widget files in `FrontEnd\gui\GUI.viv` describe sections like `[Name.Class]` with `Class.mMember=` properties. The executable registers the property names of each GUI class.

## Data formats

| Extension | Format |
|---|---|
| `.viv` | EA BIGF archive, big-endian header |
| `.fsh` | EA SHPI textures |
| `.asf`, `.mad` | EA audio and video streams |
| `.bnk` | EA sound banks |
| `.o` | Models and animations as MIPS ELF object files (`e_machine = 8`), built with EAGL 4.06.01 of 25 June 2002 |

The `.o` files are a leftover of the PlayStation 2 version. The executable links them itself at runtime (dynamic loader and symbol pool). Undefined symbols in them, such as `gVehicleDamageZoneAmounts` or `gFogParameters`, are bound to variables of the executable through `EAGL::RegisterSymbol` (`0x551E20`). The symbol tables are complete: a car's `skeleton.o` names its bones, for example `WHEEL_FRONT_LEFT`, `DAMAGE01` to `DAMAGE10`, `LIGHT_COP_R`, `EXHAUST_1` and `copjoint`.

[`tools/hp2re.py`](../tools/hp2re.py) extracts archives and dumps the object files.

## Developer switches

The executable has a table of 77 command-line switches at `0x6A5038` (`NFSHP2.exe -switch [value]`). The switch flags live at `0x83A5C0`. A parser for an `args.ini` file exists (`0x533760`), but the retail build never calls it.

36 switches still have code that reads them. Examples, derived from the code:

| Switch | Effect |
|---|---|
| `-money N` | Sets the points in the profile. Writes to the savegame. |
| `-opentree` | Skips the lock check in the career event tree |
| `-hp`, `-cop` | All cars load `car_hp.ini` or `car_cop.ini` instead of `carracer.ini` |
| `-maxdamage` | Cars start fully damaged |
| `-helicoptersOnly` | The police only send helicopters |
| `-ghost` | Skips car-to-car collision checks |
| `-car <name>`, `-skin <n>` | Forces a car and paint job |
| `-nomovie`, `-nomusic`, `-nosnd`, `-nofrontend` | Turns off intro, music, sound, front end |
| `-server`, `-dedicated` | Network and dedicated server |

41 switches are parsed but never read, because their code was removed from the retail build. Their names still show what existed internally: `splitscreen`, `playercop`, `e3_demo`, `aidebug`, `texview`, `testbed`, `IamDrew` and others.

## Hidden INI keys

`AI\AIChaseDefs.ini`, section `[roadblock]`, read by `AIChase::LoadChaseDefs` (`0x4ACBE0`):

| Key | Default | Effect |
|---|---|---|
| `freezeCops` | 0 | 1 = the police never see the player and stay idle |
| `startPursuitLevel` | -1 | Sets the input value of the pursuit level table |
| `startPursuitStrategy` | -1 | Forces the roadblock formation |
| `spikestripSize` | 1.0 | |
| `secondsMinBackupWait`, `secondsMaxBackupWait` | | Waiting time for backup |

`netprefs.ini`, section `[Settings]`: `showFps`, `showDiagnostics`, `showPlayerData`, `showCarData`, `showFEDiags`, `guiMode`.

The effects are derived from the code and have not been tested key by key.

## Cut content

- **Vehicles.** Finished data for an ambulance (`tamblnce`), a fire truck (`tfiretrk`) and a school bus (`tschlbus`) ships unused in the `Cars` folder. [HP2Menu](https://github.com/lucylicious23/HP2Menu) puts them into traffic.
- **Speech.** The speech index `speechdr.viv` lists 1,431 banks in folders named `unused`: 6,243 recordings, about 209 minutes, whose audio is missing from the PC release. They include an easter egg, unlock and course record lines, supervisor radio, tow truck and ambulance calls, weather requests and 215 location callouts such as Prison, Casino and Airport. [`tools/cut_speech.py`](../tools/cut_speech.py) lists them.
- **Pause menu.** The pause menu contains a finished "Quit To Replay" button with text in every language, hidden and disabled by the developers.
- **Screen droplets.** The particle engine can draw drops on the camera lens. No effect in the shipped data uses it.
- **Wet asphalt.** The surface table has an entry for wet asphalt with its own spray and lower grip. No track uses it.
- **Sun glow.** A drawing function for a sun glow exists but is never called.
- **Lobby options.** The multiplayer lobby menu has finished option lists for time of day and weather.

## Bugs in the original

- **Car loader.** The PC loader writes `FrontAntiRoll` and `RearAntiRoll` into the anti-dive and anti-squat fields (`0x421015`, `0x421030`). Anti-roll bars stay at zero, which makes the cars feel soft and sway in corners.
- **Crown Victoria (latent).** The AI picks an opponent's paint job in `VehicleInfoManager::SelectRacerSkin` (`0x430650`) from the paint entries of the car's model. The Crown Victoria has no racer paint entry, so the function returns a random paint of another car, and an opponent in a Crown Victoria crashes the game. HP2Menu never assigns it to opponents.
- **Car shadows at a low sun.** Car shadows are projected along the level's sun position. When the sun is near the horizon, they stretch across the map.
- **Headlights.** The PC version switches the headlight glows off in code (`0x42C08A`). Eight models have headlight bones but do not use them.
- **Engine sound.** The engine computes its volume in integers several times. Below about a quarter of the volume, quiet layers round down to zero and the game stops them.

## Limits

- This is not the original source code. Variable names, structures and class layouts are reconstructed.
- Thousands of functions still have only automatic names.
- Effects of switches and keys marked as derived from the code have not been tested in the game.
