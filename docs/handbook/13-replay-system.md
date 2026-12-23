# 13. Replay system

## Contents

- [What the game offers](#what-the-game-offers)
- [The replay object](#the-replay-object)
- [Recording format](#recording-format)
- [Recording capacity](#recording-capacity)
- [Starting playback](#starting-playback)
- [Random state](#random-state)
- [Synchronisation](#synchronisation)
- [Autopilot and controller replays](#autopilot-and-controller-replays)
- [Replay streaming](#replay-streaming)
- [Playback controls](#playback-controls)
- [The hidden pause button](#the-hidden-pause-button)
- [Automatic replay](#automatic-replay)
- [Cameras and audio](#cameras-and-audio)
- [Replay files and the theatre](#replay-files-and-the-theatre)
- [Rewind](#rewind)

## What the game offers

The PC version has a working replay. The end-of-race menu offers it as *View Replay* (`kTxtViewReplay2`, callback `EndGame_ViewReplay`), with pause and six playback speeds.

It has a dedicated subsystem, reserved memory, recording and playback routines, separate streaming support, a GUI class, playback speeds, pause and stop controls, and replay-specific audio handling.

Two parts are not reachable in the normal game: a second entry in the pause menu, which is hidden and disabled, and parts of a replay theatre.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) has played complete races through the original replay player on several occasions.

The game recreates the race by processing recorded input. It does not store a complete sequence of vehicle transformations.

## The replay object

The object is `[G+0x84]`.

Its size is `0x48` bytes and its vtable is `Replay::vftable` at `0x665208`.

| Offset | Meaning |
|---|---|
| `+0x00` | Vtable |
| `+0x04` | Recording buffer |
| `+0x08` | Filename, 32 bytes |
| `+0x28` | Buffer cursor |
| `+0x2C` | Recorded or consumed command count |
| `+0x30` | Playback limit |
| `+0x34` | File or special state |
| `+0x38` | Two streaming flags |
| `+0x40` | Two streaming nodes |

## Recording format

The normal record occupies 16 bytes.

| Offset | Size | Meaning |
|---|---:|---|
| `+0x00` | 4 bytes | Command bits, with streaming state in bit 0 |
| `+0x04` | 1 byte | Steering |
| `+0x05` | 1 byte | Throttle |
| `+0x06` | 1 byte | Brake |
| `+0x07` | 1 byte | Eighth command byte |
| `+0x08` | 1 byte | Current streaming node |
| `+0x09`–`+0x0B` | 3 bytes | Unwritten by the normal recorder |
| `+0x0C` | 4 bytes | Reference vehicle X coordinate |

`Replay::RecordDrivingCommand` at `0x532F30` copies the eight-byte command.

It then takes a node from `Track+0x30+4×viewport` and replaces bit 0 according to the streaming state at `Track+0x40+viewport`.

When the reference vehicle and body exist, it also records the X coordinate at `B+0x2A8`.

A recorded input with button bits `0x00000000` can therefore appear in the replay buffer as `0x00000001`. This difference is expected when the streaming flag is set.

### What the recording contains

| State | Recorded |
|---|---|
| Steering, throttle and brake | Yes |
| Handbrake | Yes |
| Reset command | Yes |
| Camera change input | Yes |
| Streaming node | Yes |
| Streaming direction or flag | Yes |
| Reference X coordinate | Yes |
| Complete XYZ position | No |
| Vehicle rotation | No |
| Velocity | No |
| Wheel loads and suspension | No |
| Complete damage state | No |
| Separate opponent command streams | None identified |
| Traffic positions | No |
| Police pursuit state | No |
| Helicopter position | No |
| Roadblock state | No |
| Finished camera movements | No |
| Audio stream | No |
| Complete world snapshots | No |

A replay must recreate the missing state by running the simulation again.

## Recording capacity

The `CLASS_REPLAY` memory pool occupies `0x64000` bytes, or 409,600 bytes.

The normal recording allocation is smaller.

| Property | Value |
|---|---|
| Allocation function | `0x532DD0` |
| Buffer size | `0x54600` bytes |
| Buffer size in decimal | 345,600 bytes |
| Record size | 16 bytes |
| Record capacity | `0x5460`, or 21,600 |

The normal driving controller runs on odd simulation ticks. It typically produces about 30 commands per second.

At that rate, 21,600 records cover 720 seconds, or 12 minutes.

The ordinary writer retains the final index when the buffer fills. This leaves approximately 21,599 normally usable commands. The precise duration depends on player state, countdown behaviour and the number of local input streams.

Additional opponents, police and traffic increase the work required to simulate the race. They do not each add a complete input stream to the normal player recording.

### Extended recording

The [HP2Menu recording extension](https://github.com/lucylicious23/HP2Menu) provides space for 108,000 commands, equivalent to 1,728,000 bytes.

The following original limits appear in the recording and reading paths.

| Address | Original limit |
|---|---|
| `0x532F4A` | `0x5460` |
| `0x532FD3` | `0x5460` |
| `0x532FFA` | `0x545F` |
| `0x53308E` | `0x545F` |
| `0x533095` | `0x545F` |
| `0x5330EE` | `0x5460` |
| `0x533154` | `0x5460` |

**Not confirmed.** Recording and playing back a complete 60-minute race remains untested.

## Starting playback

Result code `0x12` requests replay playback.

`Replay::SealRecording` at `0x533260` copies the recorded command count into the playback limit.

Its apparent false return value does not prevent this assignment. The caller at `0x45C793` does not use it as the deciding success condition.

`FrontEnd::RunReplay` at `0x45D670` then performs the transition.

1. Create the replay interface.
2. Install it in the front end.
3. Set `GR+0x8C` to one.
4. Reset the loaded level.
5. Initialise playback.
6. Run the modal GUI loop.
7. Process playback completion.
8. Release the replay interface.

The order of two operations is particularly important.

| Address | Action |
|---|---|
| `0x45D85E` | Set the replay flag |
| `0x45D868` | Call `Sim::ResetLevel` |

The replay flag is already active when the world resets.

## Random state

`Game::ResetLevel` at `0x53A470` treats recording and playback differently.

A normal reset can generate a fresh seed from the processor timestamp counter. A replay retains the seed at `GR+0x90`.

`AIRandom::Seed` at `0x4CFE60` initialises six words of AI random state at `0x69AA7C`.

The AI random selection routine is at `0x4CFDB0`.

The game also has another random generator.

| Address | Purpose |
|---|---|
| `0x5FFFA0` | `GameRandom::Seed` |
| `0x5FFED0` | `GameRandom::NextUInt` |
| `0x6CD6E0`–`0x6CD6F4` | Secondary random state |

Different systems consume random values for purposes including effects, sound and radio selection.

Reusing the AI seed helps reproduce the race. It does not establish that every random source and call sequence remains identical during playback.

## Synchronisation

`Replay::ReadDrivingCommand` at `0x5330C0` can fail when:

- The consumed command count reaches the playback limit.
- The recording pointer is missing.
- The cursor exceeds the permitted range.
- The current reference X coordinate differs from the recorded value.

### The X comparison

The comparison at `0x533123` uses the current body X coordinate at `B+0x2A8` and the float stored at record offset `+0x0C`.

For ordinary finite values, it requires numerical equality. There is no normal tolerance for a small difference.

The X coordinate serves as a synchronisation check. The replay player does not use the stored value to reposition the car.

After a successful read, the player receives the recorded command. The reader advances the cursor and count and prepares the next streaming state when appropriate.

A failed read reaches `AIPlayer::ReadOrReplayControls` at `0x4A76D0`, which sets `FrontEnd+0x24` to `0x17`.

The replay interface then ends playback.

### Races that go on after an arrest

`ChaseManager::CompleteBustSequence` at `0x4AC630` requests result `0x17` as well when it runs in a replay. In the original this is correct, because the race ends with the arrest. A mod that lets the race continue has to clear the request.

`Race+0x2C`, "results finalised", is no help in deciding whether a race goes on. It is set at the end of the real race, and `Race::Reset` at `0x4FBC40` does not clear it for the playback. `Race+0x8724`, the end tick, is reset and works in both cases.

The arrest scene counts simulation steps, not time (`0x545030`). It takes the same number of steps at any playback speed.

**Derived from the code.** The missing reset was confirmed by the log of a replay that ended after an arrest.

### Two causes of a broken replay

Both change the simulation by a tiny amount, and the exact comparison ends the replay a few steps later.

**A camera that pauses.** The crash camera pauses the game inside a simulation step. The same tick then runs twice, see [A pause inside a step](02-time-and-simulation.md#a-pause-inside-a-step). In a replay with another camera the step runs once. Replays end shortly after a hard hit, a barrel or a roadblock.

**A new display device.** Direct3D 8 can change the control word of the floating-point unit when a device is created or reset, for example after switching to another window. The simulation then computes with another precision. If this happens during the race, the replay differs from the first step after it. In one log the car was off by 0.000004 metres at the second command.

The control word can be saved before the reset and restored afterwards.

**Derived from the code.** Logs of broken replays match both causes. A repair has not been tested in the game yet.

### A controlled failure

**Tested in the game.** A deliberate teleport during recording caused the replay to stop at the corresponding point. The recorded test failed at command 738 of 1,449.

The command stream contained no matching teleport event, so the simulated car reached a different position.

The [replay diagnostics](https://github.com/lucylicious23/HP2Menu) can display the stopping reason, time and preceding menu action.

## Autopilot and controller replays

### Autopilot

The normal input read is at `0x4A7731`. The recording call follows at `0x4A7744`.

Steering, throttle and brake changes made before the recording call can enter the replay.

A direct vehicle reset also changes the world, but it leaves no corresponding command unless the input contains a reset.

The [autopilot](https://github.com/lucylicious23/HP2Menu) therefore uses the normal reset bit `0x20`.

**Tested in the game.** A replay containing four autopilot resets completed all 7,207 commands after this change.

### Controller input

A replay recorded using a modern controller can stop very early.

Several details matter when comparing the live run with playback.

- All eight input bytes
- The stored 16-byte record
- The precise X coordinate
- Throttle and brake filter history
- Smoothed steering
- Gearbox and automatic transmission state
- The initial race tick
- The first accepted driving command

A rounded diagnostic display can show identical numbers for distinct floating-point values.

The streaming use of bit 0 also explains some apparent input differences.

**Not confirmed.** Whether the [two known causes](#two-causes-of-a-broken-replay) explain every broken controller recording is still open. Successful automatic replays driven mainly by the autopilot do not settle this question.

## Replay streaming

| Mode | Function |
|---|---|
| Normal driving | `Track::UpdateStreaming`, `0x439F40` |
| Replay | `Track::UpdateReplayStreaming`, `0x43A3F0` |

`Track::ApplyReplayStreamingState` at `0x43A150` applies recorded node and direction information.

The game maintains streaming information for two local views in the replay object.

If playback cannot reproduce the required streaming state, the track can set `T+0x54F8` and request result `0x17` through the front end.

This gives a second important reason for playback to stop. A correct driving command alone cannot restore a missing track section.

## Playback controls

The native class is `HP2ReplayControls`, with vtable `0x6609D8`.

| Offset | Widget or state |
|---|---|
| `+0x120` | `<PAUSE_PLAY>` |
| `+0x124` | `<SPEED>` |
| `+0x128` | `<EJECT>` |
| `+0x12C` | `<FASTER>` |
| `+0x130` | `<SLOWER>` |
| `+0x134` | Speed index |

`HP2ReplayControls::OnKey` at `0x48A950` handles the original keyboard controls.

| Key | Function |
|---|---|
| Escape | Stop playback |
| Enter | Pause or resume |
| Space | Pause or resume |
| Backspace | Faster |
| Right arrow | Faster |
| Left arrow | Slower |
| Delete | Slower |

`HP2ReplayControls::ChangeSpeed` at `0x48A820` uses `g_replaySpeedTable` at `0x6605C8`.

| Index | Speed |
|---:|---:|
| 0 | 0.125× |
| 1 | 0.25× |
| 2 | 0.5× |
| 3 | 1× |
| 4 | 2× |
| 5 | 4× |

**Tested in the game.** Pause, speed adjustment, stop, the free camera and the [mod menu](https://github.com/lucylicious23/HP2Menu) work during playback.

## The hidden pause button

The original pause menu contains a `Q2Replay.GButton` definition with text key `kTxtQuitToReplay` and callback `Pause_QuitToReplay`.

The callback is at `0x486390`.

`Pause_Enable_QuitToReplay` at `0x4864E0` checks the elapsed race time against the 30-second constant at `0x697A30`.

The normal condition is a race time greater than 30 seconds.

### Why changing visibility alone is insufficient

The other pause buttons receive their text, focus appearance and additional elements through a shared `CHILDREN` definition.

The replay button lacks the necessary layout connection. Simply making it visible can leave an empty or unusable row.

The GUI archive is loaded through `0x526D90`, including a call at `0x45AACE`.

The [restored button](https://github.com/lucylicious23/HP2Menu) supplies the missing connection in the loaded layout. The original GUI loader can then construct the text, focus appearance, tab order and confirmation dialog.

**Tested in the game.** The button initially appeared greyed out. Once enough race time had passed, it opened the confirmation dialog and started playback. The replay could be watched again after it finished.

## Automatic replay

The ordinary race flow can insert a replay between the results and the end-of-race menu.

The relevant call site is `0x45ACFB`. The end menu is `FrontEnd::RunEndGameMenu` at `0x45D350`.

The tested sequence is:

1. Finish the race.
2. Display the original results.
3. Allow the original autosave.
4. Close the results screen.
5. Request `0x12` once.
6. Play the native replay.
7. Return through `0x16`.
8. Display the normal end-of-race menu.

**Tested in the game.** Three documented automatic replays completed 7,140, 6,242 and 11,369 commands respectively.

[HP2Menu](https://github.com/lucylicious23/HP2Menu) can also use its cinema camera during automatic playback.

**Not confirmed.** Running the new replay behind a results screen that remains open is a separate, unfinished feature.

## Cameras and audio

### Cameras

`CameraSystem::ResetDirectors` at `0x411A60` resets the ordinary camera directors and reconnects their targets.

The game can reuse the selected camera ID at `0x6D1E3C+4×viewport`.

The replay uses the normal camera system, so it shows the race with the game's ordinary cameras. A separate automatic television-style director has not been identified. [HP2Menu](https://github.com/lucylicious23/HP2Menu) adds one with its cinema camera.

Controller 4 provides the original roadside camera behaviour.

A free camera can change the rendered view during replay while leaving the recorded driving commands intact.

### Audio

| Address | Purpose |
|---|---|
| `0x51A2F0` | Replay-specific listener velocity |
| `0x51A670` | Player sounds |
| `0x51AF70` | Opponent sounds |
| `0x4348F0` | Engine audio parameters |
| `0x524C40` | Police radio events |
| `0x5246F0` | Police radio state update |

The normal audio path can use body velocity.

During playback, the listener velocity can instead be estimated from the difference between successive positions multiplied by 32.

The police radio also has replay-dependent restrictions that suppress some ordinary events.

## Replay files and the theatre

The default filename string `s_defaultReplayFilename` at `0x6A502C` contains `replay.hp2`.

Several related methods survive.

| Address | Observed behaviour |
|---|---|
| `0x532EB0` | Reset cursors and prepare streaming |
| `0x5331D0` | Copy a filename |
| `0x533210` | Copy a name, clear file state and return false |
| `0x533240` | Restore the default filename |
| `0x533260` | Copy the command count into the playback limit |
| `0x533270` | Set the default name and clear file state |
| `0x5332A0` | Empty operation |
| `0x5332B0` | Conditional state reset |
| `0x5332D0` | Check file state |
| `0x5332E0` | Additional file state check |
| `0x5332F0` | Conditional completion helper |

These functions show that file-related support was planned or partly implemented.

### Replay theatre

`ReplayScreen` has vtable `0x660DD0`.

| Address | Purpose |
|---|---|
| `0x48E190` | Class check |
| `0x48E210` | Class name |
| `0x48E260` | Factory |
| `0x48DD10` | Initialise display and list |
| `0x48DF30` | Handle button events |

The screen contains references to `<REPLAYS>`, `<VIEW>`, `<DELETE>` and Back.

Its list initialisation includes three test replay entries.

**Not confirmed.** No complete enumeration of saved recordings, original file format, version handling, race configuration serialisation or restoration path has been established.

The working in-memory replay format does not establish a working original replay theatre.

## Rewind

Moving the replay cursor backwards would leave the world in its later state.

A general rewind system would have to restore or recreate vehicle positions, wheel loads, velocities, AI, traffic, pursuits, random generators, streaming, cameras and results.

The normal 16-byte recording provides too little state for an immediate arbitrary rewind.

**Not confirmed.** A freely usable rewind implementation remains an open question.

[Handbook](README.md) · [Previous: Audio and music](12-audio-and-music.md) · [Next: Network and multiplayer](14-network-and-multiplayer.md)
