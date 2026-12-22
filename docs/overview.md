# Research overview

How the PC version of *Need for Speed: Hot Pursuit 2* works, as far as this project has found out. All addresses are for `NFSHP2.exe` version 1.32.20-R (patch 242), image base `0x400000`.

The findings come from static analysis of the executable in Ghidra and from tests in the running game. Where a statement has only been derived from the code, it says so.

The [handbook](handbook/README.md) has the detail, chapter by chapter.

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

**Simulation.** The simulation runs in fixed steps of 1/60 second. A multimedia timer advances a target clock, and every frame the game runs the steps that are due, at most 15, in the same thread that draws the frame. Many times in the INI files are converted from seconds to 60 Hz ticks on load. A time scale (`0x7221F4`) sets how fast the target clock advances, which makes slow motion possible. Driving commands, AI and several other systems update only on every second step, at 30 Hz.

**Memory.** Fixed pools ("memory classes") are created in `Memory::InitClasses` (`0x53B9E0`): audio 10 MB, track 43 MB, level 1.6 MB, UI 4 MB, cars 7 MB, render 7.2 MB, characters 1.5 MB, replay 400 KB, INI files 64 KB. The UI and render pools are larger for Korean. Pools are filled with `0xBEEFBEEF`.

**Track streaming.** Three track sections form the active window, and a fourth buffer loads the next one ahead. Streaming follows the camera director's tracked position and target car, not the drawn camera eye. Distant opponents can switch from full physics to plain movement along the AI path when no collision geometry is loaded for them; distance is one of several conditions.

**Light.** Sun and shade of the tracks are stored in the vertex colours, so changing the light of the level changes only the cars. The PC version has no light that comes from lamps. HP2Menu recolours the vertex colours in memory and draws lit parts of the track a second time.

**Particles.** The car particle effects (sparks, smoke, spray and others) share one fixed array of 450 entries at `0x6D42B0`. In busy races with traffic and police, it runs full. HP2Menu moves it to a larger block by rewriting the 19 constants that describe it. World particles have their own system.

**Replays.** The game does not record car positions. Each 16-byte record holds the 8-byte driving command of a player, streaming data and one reference coordinate, the X position of the watched car. Records are written 30 times a second. The game plays a replay back by resetting the track and simulating the race again. When the car's X position no longer matches the recorded one exactly, the game stops the replay; it also stops when the recording ends or streaming fails. Traffic and AI decisions use their own random number generator, whose seed the replay restores. A second, general generator is also used by radio chatter, sounds and particles; whether replays stay repeatable across all its users is not confirmed.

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

MIPS is the processor of the PlayStation 2, so the `.o` files show that the PC version shares its resource pipeline with the console version; where each asset came from is not known. The executable links them itself at runtime (dynamic loader and symbol pool). Undefined symbols in them, such as `gVehicleDamageZoneAmounts` or `gFogParameters`, are bound to variables of the executable through `EAGL::RegisterSymbol` (`0x551E20`). The symbol tables are complete: a car's `skeleton.o` names its bones, for example `WHEEL_FRONT_LEFT`, `DAMAGE01` to `DAMAGE10`, `LIGHT_COP_R`, `EXHAUST_1` and `copjoint`.

[`tools/hp2re.py`](../tools/hp2re.py) extracts archives and dumps the object files.

## Developer switches

The executable has a table of 77 command-line switches at `0x6A5038` (`NFSHP2.exe -switch [value]`). The switch flags live at `0x83A5C0`. A parser for an `args.ini` file exists (`0x533760`), but the retail build never calls it.

36 switches still have code that reads them. Examples, derived from the code:

| Switch | Effect |
|---|---|
| `-money N` | Sets the points in the profile. Writes to the savegame. |
| `-opentree` | Skips the lock check in the career event tree |
| `-hp`, `-cop` | All cars load their `car_hp.ini` or `car_cop.ini`, whatever the game mode |
| `-maxdamage` | Cars start fully damaged |
| `-helicoptersOnly` | The police choose helicopters in the strategies of the higher pursuit levels |
| `-ghost` | Skips car-to-car collision checks |
| `-car <name>`, `-skin <n>` | Forces a car and paint job |
| `-nomovie`, `-nomusic`, `-nosnd`, `-nofrontend` | Turns off intro, music, sound, front end |
| `-server`, `-dedicated` | Network and dedicated server |

41 switches are parsed, but no code that reads them was found. Their names still hint at what existed internally: `splitscreen`, `playercop`, `e3_demo`, `aidebug`, `texview`, `testbed`, `IamDrew` and others.

## Hidden INI keys

`AI\AIChaseDefs.ini`, section `[roadblock]`, read by `AIChase::LoadChaseDefs` (`0x4ACBE0`):

| Key | Default | Effect |
|---|---|---|
| `freezeCops` | 0 | 1 = several police distance and idle checks treat the player as out of reach, so the police stay idle. Also stops AI racers. |
| `startPursuitLevel` | -1 | Sets the input value of the pursuit level table |
| `startPursuitStrategy` | -1 | Sets the first pursuit strategy, which the random selection can replace later |
| `spikestripSize` | 1.0 | |
| `secondsMinBackupWait`, `secondsMaxBackupWait` | | Waiting time for backup |

`netprefs.ini`, section `[Settings]`: `showFps`, `showDiagnostics`, `showPlayerData`, `showCarData`, `showFEDiags`, `guiMode`.

The effects are derived from the code and have not been tested key by key.

## Cut content

- **Vehicles.** Models, textures and data for an ambulance (`tamblnce`), a fire truck (`tfiretrk`) and a school bus (`tschlbus`) ship unused in the `Cars` folder. Their model and physics setup is unfinished: in the game, they float above the road. [HP2Menu](https://github.com/lucylicious23/HP2Menu) puts them into traffic.
- **Speech.** The speech index `speechdr.viv` lists 1,431 banks in folders named `unused`: 6,243 recordings, about 209 minutes, whose audio is missing from the PC release. They include an easter egg, unlock and course record lines, supervisor radio, tow truck and ambulance calls, weather requests and 215 location callouts such as Prison, Casino and Airport. [`tools/cut_speech.py`](../tools/cut_speech.py) lists them.
- **Pause menu.** The game offers replays in the end-of-race menu (*View Replay*). The pause menu contains a second entry, a "Quit To Replay" button with a working function and text in every language. The developers hid and disabled it.
- **Screen droplets.** The particle engine can draw drops on the camera lens. No effect in the shipped data uses it.
- **Wet asphalt.** The surface table has an entry for wet asphalt with its own spray and lower grip. No use of it was found in the tracks.
- **Snow.** `particle.mpb` holds a complete snow effect, `emitter_snow`. Its name is missing from the list of effects the game loads, so it never appears. The surface table has ice and snow with about a tenth of the normal grip, and the lobby menu lists *Snowing*. No file contains a snow texture.
- **Sun glow.** A drawing function, a picture and settings for a sun exist, but nothing calls the function. Even when it is called, the code makes the sun fully transparent.
- **Lobby options.** The multiplayer lobby menu has finished option lists for time of day and weather. No code was found that reads the chosen values.

## Bugs in the original

- **Car loader.** The PC loader writes `FrontAntiRoll` and `RearAntiRoll` into the anti-dive and anti-squat fields (`0x421015`, `0x421030`). Anti-roll bars stay at zero. Correcting it changes the handling noticeably (tested through HP2Menu); how much of the soft feel it explains has not been measured.
- **Crown Victoria (latent).** The AI picks an opponent's paint job in `VehicleInfoManager::SelectRacerSkin` (`0x430650`) from the paint entries of the car's model. The Crown Victoria has no racer paint entry, so the function returns a random paint of another car, and an opponent in a Crown Victoria crashes the game. HP2Menu never assigns it to opponents.
- **Car shadows at a low sun.** Car shadows are projected along the level's sun position. When the sun is near the horizon, they stretch across the map.
- **Headlights.** The PC version switches the headlight glows off in code (`0x42C08A`). Eight models have headlight bones but do not use them. All 41 models have bones for the tail lights, but the 17 traffic models have no light data, so traffic never shows brake lights.
- **Rear-view mirror.** The mirror and the reflections on the cars are drawn after the fog has been switched off. They show no fog, and with a dark sky they stay bright.
- **Opponents and spike strips.** The code of the opponents contains a reaction to flat tyres, but nothing ever tests them against spike strips.
- **Engine sound.** The engine computes its volume in integers several times. At low volume settings (from about a quarter, depending on the car), quiet layers round down to zero and the game stops them.

## Limits

- This is not the original source code. Variable names, structures and class layouts are reconstructed.
- Thousands of functions still have only automatic names.
- Effects of switches and keys marked as derived from the code have not been tested in the game.
