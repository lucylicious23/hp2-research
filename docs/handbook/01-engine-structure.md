# 1. Engine structure

## Contents

- [Engine layers](#engine-layers)
- [Startup](#startup)
- [The game object](#the-game-object)
- [Subsystems and classes](#subsystems-and-classes)
- [Memory management](#memory-management)
- [INI files](#ini-files)
- [Archives and textures](#archives-and-textures)
- [EAGL object files](#eagl-object-files)
- [Execution and timing](#execution-and-timing)

## Engine layers

The Windows application prepares the platform, window and command line. The game flow code then handles movies, menus, races and results.

A central `Game` object owns the main subsystems. These include the front end, race management, simulation, vehicles, AI and networking.

EAGL, animation, audio and resource management provide services to these systems. Below them sit the file system, memory allocator, timers and device interfaces.

The lowest layer uses Win32, Direct3D 8, DirectSound, DirectInput and Winsock.

Other libraries in the executable include zlib, libpng 1.0.5 and the GameSpy SDK.

## Startup

| Address | Function | Role |
|---|---|---|
| `0x5C76C1` | C runtime entry | Initialises the runtime |
| `0x537DC0` | `App::WinMain` | Enters the Windows application |
| `0x537770` | `App::Startup` | Prepares the application and platform |
| `0x5333F0` | `Args::ParseCommandLine` | Processes command-line options |
| `0x5398F0` | `Game::Game` | Creates the game subsystems |
| `0x4CF7A0` | `Game::Run` | Runs the main game flow |
| `0x45ADE0` | `Game::RunFrontEnd` | Enters the front end |
| `0x45BC50` | `Game::RunRaceBlock` | Prepares a race |
| `0x4CFF00` | Simulation initialisation | Clears simulation events and flags |
| `0x4D79D0` | `Movie::Play` | Plays movies |

`App::WinMain` checks the Windows environment and the availability of `D3D8.DLL`. It prepares arguments and error handling before passing control to startup.

`Game::Run` handles the intro and the transition between the front end and race blocks. A race block can lead to results, a replay, a restart or a return to the front end.

See [race flow](03-race-flow-and-profiles.md#race-flow).

## The game object

The global variable `g_Game` at `0x83C024` holds the pointer to the central game object.

The initial subsystem area contains 37 pointer positions and occupies `0x94` bytes. One position has no confirmed subsystem assignment.

The table follows the constructor's allocation and assignment order.

| Offset in `G` | Subsystem | Size | Purpose |
|---|---|---:|---|
| `+0x00` | `CRCSystem` | `0x420` | Checksums |
| `+0x04` | `Path_System` | `0x2084` | Directories and paths |
| `+0x08` | `DedicatedConsole` | `0x04` | Dedicated server console |
| `+0x0C` | `NetCryptSystem` | `0x08` | Network subsystem |
| `+0x10` | `Platform_System` | `0x08` | Platform services |
| `+0x14` | `FontsManager` | `0x0C` | Fonts |
| `+0x18` | `LevelManager` | `0xBC` | Level and spatial records |
| `+0x1C` | `AudioLoader` | `0x04` | Audio initialisation |
| `+0x20` | `EnviroReflection` | `0x258` | Environment reflections |
| `+0x24` | `Track` | `0x54FC` | Track sections and streaming |
| `+0x28` | `TrackManager` | `0x98` | Track catalogue and selection |
| `+0x2C` | `Skeleton_System` | `0x61C0` | Skeletons and bones |
| `+0x30` | `Character_System` | `0x70` | Characters and drivers |
| `+0x34` | `VehicleManager` | `0x13DA4` | Vehicle catalogue and models |
| `+0x38` | `WorldLightManager` | `0xA0` | Lighting and sun parameters |
| `+0x3C` | `CEventManager` | `0x1020` | Events |
| `+0x40` | `ParticleSystem` | `0x10` | World particles |
| `+0x44` | `CarManager` | `0x754` | Current cars |
| `+0x48` | `GameRules` | `0x19268` | Rules, options and profiles |
| `+0x4C` | `AI::System` | `0x14A9C` | Drivers, paths, police and traffic |
| `+0x50` | `Audio` | `0x10` | Audio and music control |
| `+0x54` | `Speech` | `0x60` | Speech and police radio |
| `+0x58` | Unidentified | — | No confirmed separate subsystem |
| `+0x5C` | `RaceManager` | `0x0C` | Live race and results |
| `+0x60` | `FrontEnd` | `0x6C` | Interfaces and game flow |
| `+0x64` | `Input_System` | `0x4F4` | Devices and commands |
| `+0x68` | `NetworkGame` | `0xAC` | Network session |
| `+0x6C` | `Server` | `0x190` | Server state |
| `+0x70` | `Client` | `0x85C` | Client state |
| `+0x74` | `SkidSystem` | `0x94` | Skid marks |
| `+0x78` | `CameraSystem` | `0x04` | Camera directors |
| `+0x7C` | `Shadow_Manager` | `0xC0` | Shadows |
| `+0x80` | `FogSystem` | `0x74` | Fog |
| `+0x84` | `Replay` | `0x48` | Recording and playback |
| `+0x88` | `StartLine` | `0x08` | Start line |
| `+0x8C` | `LOD` | — | Graphics quality settings |
| `+0x90` | `FFB` | — | Force feedback |

Some managers are very small because they hold little more than a vtable pointer. The actual data lives in global tables or separately allocated objects.

`CameraSystem` is one example. Its two director pointers are at `0x6D1E2C`.

## Subsystems and classes

Many managers share the virtual function table at `0x65D5E8` during construction. The published name is `GameSubsystem::vftable`.

The game calls subsystem methods during three main stages.

| Function | Address | Purpose |
|---|---|---|
| `Game::InitializeLevel` | `0x53A350` | Prepare a race and its resources |
| `Game::ShutdownLevel` | `0x53A420` | Release the loaded level |
| `Game::ResetLevel` | `0x53A470` | Reset the current level |

A restart can reuse expensive resources that a complete level shutdown would release.

### Class recovery

The executable has no RTTI. Several other sources identify classes and their relationships.

- Allocation names and debug strings
- Error messages and original source file names
- Constructors that install vtables
- Virtual `GetClassName()` methods
- Registered GUI classes and properties
- EAGL symbols
- Shared fields and call patterns

The analysis recovered 464 vtables. Around 115 classes retained names through virtual class-name methods.

Searching the vtables also revealed over 1,700 additional function candidates. A virtual method may have no direct call to its address anywhere in the executable.

### GUI classes

The GUI framework uses classes such as `GWidget`, `GDialog`, `GButton`, `GImage`, `GText` and `GInterface`.

Examples of the reconstructed relationships include the following.

| Base | Derived classes |
|---|---|
| `GWidget` | `GDialog`, `GButton`, `GImage`, `GText`, `MNeedle` |
| `GDialog` | `HP2Pause`, `HP2StartingGrid`, `HP2RaceResults`, `TitleScreen` |
| `GImage` | `EAGLWidget` |
| `EAGLWidget` | `ActorWidget`, `CarWidget` |
| `GText` | `FlashText` |
| `FlashText` | `HudText` |
| `MNeedle` | `HudTachometer`, `HudSpeedometer` |
| `GInterface` | `MainMenu`, `CarSelectScreen`, `TrackSelectScreen`, `LobbyScreen`, `OptionsScreen`, `SimGUIInterface`, `ReplayScreen` |

Around 300 widget files in `FrontEnd\gui\GUI.viv` describe interfaces using sections such as `[Name.Class]` and properties such as `Class.mMember`.

The executable registers property names and supplies the logic behind the widgets. The layout files describe their arrangement and many of their event connections.

## Memory management

`Memory::InitClasses` at `0x53B9E0` creates fixed memory pools. `Memory::Alloc` at `0x53BD70` allocates objects within the appropriate pool. `Memory::FreeObject` is at `0x53BC90`.

| Memory class | Initial size | Typical contents |
|---|---:|---|
| `CLASS_AUDIO` | 10 MiB | Sound banks and buffers |
| `CLASS_TRACK` | 43 MiB | Track sections and geometry |
| `CLASS_LEVEL` | `0x196000` bytes | Level objects and AI |
| `CLASS_UI` | 4 MiB | Front end and widgets |
| `CLASS_CARS` | 7 MiB | Vehicle data |
| `CLASS_RENDER` | `0x732000` bytes | Graphics resources |
| `CLASS_CHARACTER` | `0x17D000` bytes | Driver figures and characters |
| `CLASS_REPLAY` | 400 KiB | Replay data |
| `CLASS_INIFILE` | 64 KiB | INI processing |
| `CLASS_DEBUG` | Initially zero | Debug facilities |
| `CLASS_SCREENSHOT` | Initially zero | Screenshots |
| `CLASS_SAVELOAD` | Initially zero | Savegames |

Language 6, Korean, has larger UI and render pools.

The allocator fills parts of the reserved memory with `0xBEEFBEEF`. Allocation tags identify many of the objects even in the absence of debug symbols.

A runtime `memory.TXT` can show larger blocks, including reservations of 64, 128 and 256 MiB in the examined installation. The original sizes above come from the executable.

Increasing a pool gives the allocator more space. Fixed arrays still impose their own limits. For example, increasing `CLASS_CARS` leaves the model pool, starting grid, participant records, traffic table, AI distance matrix and audio tables unchanged.

See [vehicle limits](04-vehicles.md#capacity-limits).

## INI files

The configuration reader has its vtable at `0x664DF4`, published as `Class_00664df4::vftable`. Its methods identify it as the `IniFile` class.

| Function | Address |
|---|---|
| `IniFile::GetString` | `0x527460` |
| `IniFile::GetInt` | `0x527560` |
| `IniFile::GetFloat` | `0x527650` |
| `IniFile::GetShort` | `0x527960` |
| `IniFile::WriteString` | `0x527DD0` |
| `IniFile::WriteBool` | `0x527F20` |
| `IniFile::WriteShort` | `0x528370` |

A common pattern is to initialise a field with a compiled default and pass its address to the reader. A missing key leaves that default in place.

This creates several distinct cases.

| Observation | Interpretation |
|---|---|
| Key present and read | Normal setting |
| Key absent but read | Hidden setting with a compiled default |
| Key present without an identified reader | Possibly obsolete data |
| Key read and subsequently overwritten | Loader error or superseded setting |

The police backup settings are an example of hidden keys.

```ini
[roadblock]
secondsMinBackupWait=10
secondsMaxBackupWait=15
```

The [suspension loader error](05-driving-physics.md#the-suspension-loader-error) is an example of values being overwritten after a successful read.

## Archives and textures

### VIV archives

The `.viv` files use EA's `BIGF` format. Their headers use big-endian integers.

The header contains the archive size, file count and header size. Each directory entry supplies an offset, file size and name.

| Archive | Contents |
|---|---|
| `Cars\<model>\car.viv` | Geometry, skeletons and textures |
| `Cars\<model>\skin.viv` | Paint jobs |
| `FrontEnd\gui\GUI.viv` | GUI layouts |
| `tracks\<environment>\compNN.viv` | Track section resources |
| `audio\sfx\careng.viv` | Engine resources |
| `audio\speech\english\speechdr.viv` | English speech index |
| `audio\speech\english\radio.viv` | Police radio |

The examined data set contained 3,881 files from 215 VIV archives.

### FSH textures

The `.fsh` files use EA's `SHPI` texture container format. A texture entry describes its format, width, height, mipmaps and other rendering flags.

| Address | Function |
|---|---|
| `0x54E0F0` | `EAGLObject::BindFshTextures` |
| `0x54E170` | `FSH::FindTextureByName` |
| `0x54E260` | `EAGLObject::BindNamedTexture` |
| `0x555780` | `TextureBinding::SetSource` |

The repository includes [tools for examining these resources](../../tools/README.md).

## EAGL object files

The `.o` model and animation files are relocatable ELF objects. Their machine field is `e_machine=8`, which identifies MIPS.

The resource symbols identify EAGL version `4.06.01`, dated 25 June 2002.

The x86 executable loads these objects as resource containers. Its dynamic loader resolves symbols and connects the data to the PC engine. This does not require the PC to execute MIPS instructions.

The format is evidence of a shared console resource pipeline. It cannot establish that the PC and PlayStation 2 versions use identical game implementations.

### Symbol binding

`EAGL::RegisterSymbol` at `0x551E20` registers symbols that resource objects can reference.

Examples include `gVehicleDamageZoneAmounts`, `gFogParameters` and `gSphereMapScale`.

The symbol tables also preserve names of model attachment points, including `WHEEL_FRONT_LEFT`, `DAMAGE01` through `DAMAGE10`, `LIGHT_COP_R`, `EXHAUST_1` and `copjoint`.

### Example vehicle resources

The Ferrari F50 provides a representative example.

| File | Contents |
|---|---|
| `car.o` | Vehicle geometry |
| `carRigid.o` | Rigid geometry variant |
| `carM.o` | Alternative geometry |
| `carRigidM.o` | Alternative rigid geometry |
| `shadow.o` | Shadow geometry |
| `skeleton.o` | Skeleton and attachment points |
| `car.fsh` | Vehicle textures |
| `damage.fsh` | Damage textures |
| `skin00.fsh`–`skin03.fsh` | Ordinary paint jobs |
| `skinhp.fsh` | Hot Pursuit paint job |

**Not confirmed.** The `M` variants may serve mirror rendering or another alternative rendering path.

## Execution and timing

The program has several execution contexts. These include the main game and GUI loop, multimedia timer callbacks, asynchronous file operations and audio callbacks.

The Windows multimedia timer uses a callback at `0x5DBA10`. The game registers its simulation clock callback at `0x543930` through `0x5DBF90`.

The audio library provides its own locking functions at `0x5ECE10` and `0x5ECE30`.

The simulation clock advances independently of the number of frames drawn. During a race, the GUI update calls the simulation catch-up loop, so frames and simulation steps run in the same thread (tested in the game, see [chapter 2](02-time-and-simulation.md)). The complete thread arrangement of all EA libraries remains unconfirmed.

A car's rigid body can already have its new position while its graphical model still holds an earlier transformation. Some materials are shared between models.

This makes the timing of a change important. Useful points include the start or end of a simulation step, participant construction, driving-command collection, camera matrix construction, world rendering and individual audio or GUI callbacks.

See [time and simulation](02-time-and-simulation.md).

[Handbook](README.md) · [Previous: Summary](00-summary.md) · [Next: Time and simulation](02-time-and-simulation.md)
