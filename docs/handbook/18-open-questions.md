# 18. Open questions

## Contents

- [Vehicle physics](#vehicle-physics)
- [Replay synchronisation](#replay-synchronisation)
- [Weather and rendering](#weather-and-rendering)
- [Track streaming](#track-streaming)
- [Vehicle loading](#vehicle-loading)
- [Career progress](#career-progress)
- [AI and police](#ai-and-police)
- [Other runtime tests](#other-runtime-tests)
- [Development history](#development-history)

## Vehicle physics

### How much does the suspension loader error affect handling?

The incorrect assignments and their effect on the calculated multipliers are established. The handling correction has been tested.

A controlled comparison is still needed to measure its contribution to the driving behaviour.

Useful measurements include:

- Maximum roll angle
- Maximum pitch angle
- Steering response time
- Settling time after a change of load
- Braking distance
- Speed through the same corner
- Wheel load distribution
- Differences between keyboard and controller input

The comparison should cover the original loader, the corrected loader and a separately retuned suspension.

See [the suspension loader error](05-driving-physics.md#the-suspension-loader-error).

### How often does the AI use paved-road grip?

The non-player tyre calculation contains a branch that substitutes surface 1.

Its behaviour across different car classes, road materials and vehicle activation states has not been measured systematically.

### What do the three input mode flags mean in every path?

The effects of `0x2000`, `0x4000` and `0x8000` are partly understood. The exact relationship between device type, direct input, filtering and recorded controller commands remains open.

## Replay synchronisation

### Why can controller recordings diverge?

The replay reader's X comparison is known. The first cause of divergence in a controller-only race remains unknown.

A useful comparison would follow the live and replay states from the first accepted command.

| Data | Reason to compare it |
|---|---|
| Eight input bytes | Identify genuine command differences |
| Complete 16-byte record | Account for streaming metadata |
| Exact reference X | Find the first physical divergence |
| Throttle history | Check gradual input processing |
| Brake history | Check deceleration differences |
| Smoothed steering | Find a change in steering state |
| Transmission state | Check gear and automatic behaviour |
| Start tick | Compare initial timing |
| First command tick | Check the beginning of input processing |

### Why did a wet-road replay stop?

The replay implementation can reproduce the selected grip adjustment. A recording made with rain still stopped early.

The relationship between particle processing, random state, grip, input and other race changes remains unresolved.

### Can the original file and theatre paths be completed?

The memory record format and playback controls are known. The surviving filename and theatre functions do not establish a complete save and restore implementation.

Further work would need to identify the required race configuration, resource selection, starting conditions and version information.

### Can the replay buffer support a full hour?

The [extended recording feature](https://github.com/lucylicious23/HP2Menu) has space for 108,000 commands. A complete recording and playback beyond the original 12-minute limit still requires a running-game test.

### Can playback run behind the open results screen?

The results interface renders the world and processes simulation frames. The feasibility of running a new replay underneath it while preserving the original result state remains open.

### Can the game rewind safely?

A general rewind system would need to restore substantially more state than the existing command records contain.

## Weather and rendering

### Is there an active original weather consumer?

`GameRules+0xEC` and `GameRules+0xF0` hold the night and weather options.

A complete examination of their readers could establish whether they survive solely as race options or also affect an overlooked level or graphics path.

No working historical `Tr.ini` weather controller has been identified.

### Does the original sun glow work?

The game retains an object, initialisation code and a drawing function.

The remaining questions concern:

- Resource availability across levels
- The intended sun position
- Matrix conventions
- Visibility checks
- Behaviour with the sky disabled
- Dependencies on the original LOD settings

### Which track lights respond to the surviving controls?

Only six examined compartments contain substantial `lightglow.dat` files.

The [track light controls](https://github.com/lucylicious23/HP2Menu) need tests in those sections.

### Can reflection strength be changed independently?

The sphere map scale affects sampling coordinates. A separate reliable control for final reflection strength has not been established.

The experimental reflection freeze also needs a test with dynamic environment mapping active.

### Can the snow and GameCube fog resources be reused?

`emitter_snow` is a complete record that only needs an entry in the loader's list. In the game it works, but with the settings of HP2Menu 0.35 it looked more like steam than snow.

The game also loads some `Ngc` settings. Whether they can supply a complete alternative fog configuration remains open.

## Track streaming

### What do the remaining draw calls look like?

About 40% of the draw calls in the `comp*.o` files do not match the [known layout](10-tracks-and-streaming.md#visible-geometry).

### Can the active window be enlarged?

Increasing the far clip plane by a factor of four produced no visible improvement in the free camera.

A larger active window would require investigation of:

- The four existing buffers
- The section iteration limits in rendering
- The assignment of collision meshes
- Resource lifetime during window changes
- Prefetch timing and file access
- Additional memory requirements

### Can crossing tracks be resolved reliably?

A world XZ position can correspond to several roads at different heights or to different parts of the same route.

Selecting the appropriate node during long-distance placement remains a problem on some tracks.

### Can camera clipping be reduced further?

Some visible rock and tunnel geometry has no matching collision surface.

The improved acoustic and road-based placement logic still needs wider testing across different tracks. Custom camera positions and views from the police helicopter remain untested.

## Vehicle loading

### Can more vehicles be loaded during a race?

The ordinary loading and cache paths are understood in considerable detail.

The following operations remain unresolved.

- Remove a single graphical model independently.
- Reuse a specific model pool entry.
- Release shared geometry without disturbing other vehicles.
- Register a new driver entity and all neighbour relationships.
- Connect the new vehicle to audio.
- Update participants, starting positions and results.
- Preserve correct behaviour during a level reset.

Duplicating a loaded vehicle and loading an arbitrary new model during a race remain open.

### Do 24 vehicles run stably?

The game itself never uses more than 16, because of its [model pool](04-vehicles.md#the-model-pool-is-the-first-limit). Nine values enlarge that pool. A free run with twelve police cars works in HP2Menu. Whether geometry cache, memory and frame rate hold up with a full field still needs a test.

### Can a pursuit hold more than three officers?

The list in `AIChase` has room for three. About a dozen functions use it, so moving it to a larger array looks possible.

### Can the game support more than 24 cars?

The existing model pool, geometry cache, participant arrays, AI distance matrix, rankings, audio and race management impose independent limits.

A general expansion remains an extensive engineering problem.

### Can paint jobs be changed reliably during a race?

A complete implementation needs to manage skin references, shared materials, graphical state and the separate colour metadata used by other systems.

## Career progress

### Can every career field be edited?

The temporary event records occupy `0x260` bytes. Persistent event records use a stride of `0x270`.

The following details still need to be established.

- Location of each career tree within the profile
- Permanent medal records
- Completed branches
- Leaderboards
- Series progress
- Best times
- Recalculation of dependent unlocks

The `-opentree` switch affects event access. Its use does not resolve persistent career editing.

Restoring a profile backup through the game's own loading path also requires a practical test.

## AI and police

### Which officer states are normally reachable?

The game contains names for nine officer states. Complete ordinary entry paths for `pursuitAcceleration` and `AwaitingReassignment` remain unclear.

### Can a wrecked officer leave a pursuit?

The game measures every impact of a police car and has a damage calculation for AI fugitives. It has no function for removing one officer. The steps for doing it from a mod are known now, see [Taking one officer out of a pursuit](08-police-and-pursuits.md#taking-one-officer-out-of-a-pursuit). HP2Menu 0.37 uses them, and they work in the game.

### How exactly is the threat radius reduced?

The position factor and base radii are known. The denominator in the position-dependent expression still needs to be tied to the correct race participant count in every mode.

### What does the finish immunity calculation measure?

The check uses `C+0x740`, remaining route distance and `SecondsImmunityBeforeFinish`. The exact interpretation of the vehicle field remains open.

### Can support be controlled independently in every pursuit state?

Backup, roadblocks and helicopters can be requested successfully. The remaining questions concern resource conflicts, persistent parameter overrides and the complete suppression of helicopter attacks and spike strip effects.

### Can arbitrary spike strips use the original hit logic?

The original strips rely on a roadblock location reference. The contact test only checks that the reference is set, so a small substitute object may be enough. HP2Menu 0.37 places strips this way, and they work.

### Can AI speed be controlled independently?

Individual driver settings, full physics for distant opponents and a separate AI time scale remain incomplete or untested.

A general solution would need to respect both the AI scheduler and the available collision geometry.

## Other runtime tests

The following [HP2Menu features](https://github.com/lucylicious23/HP2Menu) still need complete running-game verification.

| Feature | Open observation |
|---|---|
| Career tree access | Whether every intended locked event starts |
| Profile restoration | Correct application of a saved backup |
| Extended replay | Complete playback beyond the original limit |
| Controller replay | Exact reproduction of a controller-only drive |
| Wet replay | First cause of divergence |
| Helicopter camera | Stability throughout a deployment |
| Helicopter without a pursuit | Flight, attack and departure in Free Run |
| Police in Free Run | Complete police force after the race start |
| Snow | Appearance, grip, snow spray and frame rate |
| Custom cinema camera locations | Selection and visibility across tracks |
| Individual AI settings | Measurable behaviour per driver |
| Persistent police parameters | Effect and reset behaviour |
| Track lights | Visible result in sections with actual data |
| Sun glow | Visible, correctly placed sun |
| Reflection freeze | Behaviour with dynamic reflections |
| Victory fireworks | Final appearance and repeated race behaviour |
| Time stop | Restoration of previous vehicle movement |
| Automatic slow motion | Trigger timing and recovery |
| Rain audio | Suitability of track water sounds |
| Missing speech browser | Correct bank counts and estimates |
| Developer switches | Individual effects and timing |
| Intro skipping | Remaining brief front-end restart |
| Vehicle formations | Stability of the different formations |
| Two-wheel driving | Sustained control after tipping the car |
| Teleport checkpoints | Restoration of heading and speed |

## Development history

The surviving resources show several areas of shared development, unfinished work and disabled behaviour.

The remaining historical questions include:

- When were the individual features removed or disabled?
- Which systems were complete in internal builds?
- Which resources originated in earlier projects or shared engine libraries?
- Did the PC team plan full feature parity with another platform?
- What was the intended purpose of the `falcon` entry?
- Did a separate tow truck ever exist as a complete PC model?
- Which internal tools and debug displays were removed before release?

Shared formats and similar features provide evidence of common technology. They cannot establish identical implementations or the reasons behind individual development decisions.

[Handbook](README.md) · [Previous: Address reference](17-address-reference.md) · [Next: Method](19-method.md)
