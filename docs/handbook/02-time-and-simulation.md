# 2. Time and simulation

## Contents

- [The simulation clocks](#the-simulation-clocks)
- [The timer](#the-timer)
- [Frame updates](#frame-updates)
- [The simulation step](#the-simulation-step)
- [The countdown](#the-countdown)
- [Pause and slow motion](#pause-and-slow-motion)

## The simulation clocks

The game maintains a target time, a simulation tick and a race clock. They serve different purposes.

The target time determines how much simulation work is due. The simulation tick counts completed steps. The race clock advances only while the race clock is running.

| Address | Name | Type | Meaning |
|---|---|---|---|
| `0x7221D0` | `g_simAbort` | `int` | Abort simulation processing |
| `0x7221DC` | `g_simTick` | `int` | Simulation tick |
| `0x7221E0` | `g_raceClockTicks` | `int` | Elapsed race time |
| `0x7221E4` | `g_runningRaceStepCounter` | `int` | Steps since race start |
| `0x7221E8` | `g_raceStartTick` | `int` | Scheduled start |
| `0x7221EC` | `g_simPaused` | `byte` | Simulation paused |
| `0x7221ED` | `g_raceStarted` | `byte` | Race started |
| `0x7221EE` | `g_raceClockRunning` | `byte` | Race clock enabled |
| `0x7221F0` | `g_simClock` | `float` | Target time in seconds |
| `0x7221F4` | `g_timeScale` | `float` | Rate of target-time advancement |
| `0x7221F8` | `g_simulationOrResetInProgress` | `byte` | Simulation or reset in progress |
| `0x722C30` | `eagl_gTimeFactor` | `float` | Simulation time exposed to other systems |

The distinction matters during the countdown, pause, replays and network sessions.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can stop the race clock while the car continues to move.

## The timer

The callback at `0x543930` advances the simulation's target time.

A counter selects every other timer callback. On the selected callbacks, provided the game is unpaused, the target time increases by the time scale multiplied by `1/60` second.

The constant at `0x65D4E0`, `g_simTickDuration`, is approximately `0.01666667`.

The design corresponds to a timer running at approximately 120 callbacks per second and a normal target frequency of 60 Hz.

The callback supplies time to the simulation. The actual simulation work takes place in the frame update.

## Frame updates

`Sim::FrameUpdate` at `0x4D02F0` calculates a target tick from the simulation clock.

While the current tick is behind, it performs the following work.

1. Process pending input.
2. Update the simulation time exposed to EAGL.
3. Check the pause and abort states.
4. Call `Sim::Step`.
5. Advance the simulation tick if the game remains unpaused.
6. Advance the race clock if it is running.
7. Check whether another step is due.

Each call can process at most 15 steps, equivalent to 0.25 seconds of simulation. The clock is read again after every step. Code that runs inside a step can therefore move the clock ahead and make the loop go on, up to the limit of 15.

This limits the amount of work that a single frame can spend catching up after a delay.

### A pause inside a step

Item 5 has a side effect. After `Sim::Step`, the branch at `0x4D037F` skips the tick and the race clock while the game is paused. If the pause begins during the step, the work of the step has been done, but its number is used again afterwards. The same tick then runs twice.

The crash camera pauses in this way. It calls `Sim::Pause` from inside the step in which the hit happens.

A normal pause from the menu begins between two steps and is not affected. For the effect on replays, see [Replay system](13-replay-system.md#two-causes-of-a-broken-replay).

**Derived from the code.**

| Render rate | Approximate simulation steps per frame |
|---:|---:|
| 120 FPS | Alternating between 0 and 1 |
| 60 FPS | 1 |
| 30 FPS | 2 |
| 20 FPS | 3 |
| 15 FPS | 4 |
| 10 FPS | 6 |

### The GUI update

The active race interface is `SimGUIInterface`, with vtable `0x660F48`.

Its update method, `SimGUIInterface::Update` at `0x48ED10`, handles the current dialog and pending result before advancing the simulation.

The normal race path therefore runs through the GUI update, `Sim::FrameUpdate` and `Sim::Step`.

The timer and rendering have separate timing responsibilities. The simulation steps do not run in a thread of their own: HP2Menu's live diagnostics show the same thread for the frame and for the simulation step (tested in the game).

## The simulation step

`Sim::Step` at `0x4D00A0` receives the simulation tick. Its lowest bit determines which work takes place.

The main simulation runs at 60 Hz. Much of the AI, vehicle dynamics and effects processing runs on odd ticks at 30 Hz.

| Order | Work | Address | Frequency |
|---:|---|---|---|
| 1 | Countdown and race start | `0x4D00A0` | 60 Hz |
| 2 | Pending simulation events | `0x4CF4B0` | As required |
| 3 | Normal track streaming | `0x439F40` | 60 Hz |
| 3a | Replay streaming | `0x43A3F0` | During playback |
| 4 | Session and vehicle state | `0x4E5050` | 60 Hz |
| 5 | Prepare collision world | `0x43DE90` | 30 Hz |
| 6 | Update AI | `0x4CA810` | 30 Hz |
| 7 | Prepare active bodies | `0x4D5700` | 30 Hz |
| 8 | Prepare active cars | `0x41C3C0` | 30 Hz |
| 9 | Driver controls and vehicle dynamics | `0x4C6DA0` | 30 Hz |
| 10 | Body integration and collision | `0x4D5340` | Called at 60 Hz |
| 11 | Helicopter follow-up update | `0x4CA850` | 60 Hz |
| 12 | Update active cars | `0x41C430` | 30 Hz |
| 13 | Update world object cells | `0x4D88A0` | 30 Hz |
| 14 | Vehicle audio | `0x519F00` | 30 Hz |
| 15 | Vehicle particles | `0x41D020` | 30 Hz |
| 16 | General effects | `0x4A4980` | 60 Hz |
| 17 | Camera directors | Virtual calls | 60 Hz |
| 18 | Race rules | Race vtable | 60 Hz |

This is the normal offline path. Network and dedicated server states can omit parts of the update.

`Physics::StepBodies` receives the tick phase. It can integrate vehicle movement on every tick while reserving more expensive contact work for the appropriate phase.

For example, tick 100 updates streaming, session state, body movement, helicopters, effects, cameras and race rules. Tick 101 also updates the collision world, AI, driving commands, vehicle dynamics, world object cells, audio and vehicle particles.

This division explains why a 60 Hz simulation can produce about 30 recorded driving commands per second.

## The countdown

| Address | Meaning |
|---|---|
| `0x722038` | Countdown length |
| `0x7221E8` | Scheduled start tick |
| `0x7221ED` | Race started |
| `0x7221EE` | Race clock running |

The normal countdown uses 300 ticks, or five seconds.

In an offline race, the game schedules the start by adding the countdown length to the current tick. It starts the race when the current tick is strictly greater than the scheduled tick.

A network session has a separate start synchronisation path.

**Tested in the game.** The [race controls](https://github.com/lucylicious23/HP2Menu) can change or skip the countdown.

## Pause and slow motion

### Pause

The paused branch of `Sim::FrameUpdate` can still update the camera directors.

This allows a camera to move while the rest of the simulation remains still. It is useful for photo mode.

### Slow motion

`g_timeScale` controls how quickly the target time advances.

| Value | Effect |
|---:|---|
| `1.0` | Normal speed |
| `0.5` | Half speed |
| `0.25` | Quarter speed |
| `0.1` | One tenth speed |
| `0.0` | Target time stops advancing |

The simulation retains its fixed time steps. A lower time scale causes fewer steps to run per real second.

This is why slow motion looks jerky in the PC version. At a third of the speed only 20 steps per second are left, and loose objects move in every second step only. Every picture in between shows the same positions again. The PlayStation 2 version computes much of its game logic with the real length of a frame instead.

A mod can make it smooth without touching the simulation: it notes the positions after each step, moves cars, objects and cameras between two steps just for drawing, and puts them back afterwards. The places to change are listed under [Race rendering](11-rendering-and-effects.md#race-rendering).

**Tested in the game.** Slow motion drawn this way looks smooth.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supports global time scaling from 0.1× to 2×, bullet time and photo mode.

### Holding other cars still

A separate time-stop implementation records and holds the position and movement of other vehicles so that it can restore them later.

This does not create an independent simulation clock. Helicopters and particles can continue to move.

**Tested in the game.** With the time stop of HP2Menu, only the car of the player moves.

**Not confirmed.** Automatic slow motion on crashes and jumps has not been tested. Independently slowing the AI while preserving normal player physics remains an open question.

[Handbook](README.md) · [Previous: Engine structure](01-engine-structure.md) · [Next: Race flow and profiles](03-race-flow-and-profiles.md)
