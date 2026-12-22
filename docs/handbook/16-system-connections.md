# 16. How the systems connect

## Contents

- [Camera, streaming and recovery](#camera-streaming-and-recovery)
- [Driving commands and replays](#driving-commands-and-replays)
- [Road graphs and cameras](#road-graphs-and-cameras)
- [Ground surfaces, sound and weather](#ground-surfaces-sound-and-weather)
- [Paint and police radio](#paint-and-police-radio)
- [Punctures and pursuits](#punctures-and-pursuits)
- [Difficulty](#difficulty)
- [Lighting and shadows](#lighting-and-shadows)
- [Particles and screen effects](#particles-and-screen-effects)
- [Free roam and route endings](#free-roam-and-route-endings)
- [Reusing existing systems](#reusing-existing-systems)

## Camera, streaming and recovery

The camera director tracks a car. The track manager uses the tracked position to select the active sections.

The active sections supply the `mesh.sim` data. A rigid body queries those meshes and stores its current ground face at `B+0x214`.

The recovery system considers a missing face a reason to reset the vehicle.

This explains why moving the visible camera, moving the car and loading a different part of the track are three separate operations.

A long-distance teleport must coordinate all three.

See [the streaming window](10-tracks-and-streaming.md#the-streaming-window) and [recovery](05-driving-physics.md#recovery-and-reset).

## Driving commands and replays

The driver produces a `DriveCommand`.

One path sends it to the replay recorder. Another sends it through the input dispatcher, filters, drivetrain and vehicle physics.

The resulting X position becomes a reference for later replay synchronisation.

A direct change to the physical vehicle can leave the command stream unchanged. Playback then reaches a different position and stops.

Using the normal reset input instead of directly changing the body allows the replay to reproduce the reset.

See [input processing](06-input-and-driver-control.md#input-processing) and [replay synchronisation](13-replay-system.md#synchronisation).

## Road graphs and cameras

`PathCursor::SampleAhead` at `0x4BE990` provides the road centre, direction, edge offsets, racing line and advised speed.

These values support several independent systems.

| System | Use of the road data |
|---|---|
| Opponent AI | Steering target and speed |
| Autopilot | Corner prediction and braking |
| Jump camera | Roadside placement |
| Cinema camera | Road corridor and shot selection |
| Police and traffic | Spawn positions |
| Race progress | Distance along the route |

The shared road data allows a camera to anticipate the route even when the vehicle has not reached that part of the road.

See [path cursors](07-ai-and-traffic.md#path-cursors).

## Ground surfaces, sound and weather

The upper four bits of `GroundFace+0x3B` identify an acoustic zone.

The audio system uses the result to select an environment preset. Zone 4 normally represents a covered area.

The same information can help a camera recognise a tunnel or prevent rain from appearing beneath a roof.

The lower four bits of the same byte help the original jump camera reject an incompatible road surface.

See [ground surface information](10-tracks-and-streaming.md#ground-surface-information) and [acoustic zones](12-audio-and-music.md#acoustic-zones).

## Paint and police radio

A driver entity stores a separate colour ID at `E+0x16C`, alongside the model and skin selection.

The police radio chooses speech using the event context and vehicle information.

Changing a graphical paint texture alone can therefore leave the internally reported vehicle colour unchanged.

A complete live paint change would need to account for model materials, resource ownership and the relevant vehicle metadata.

## Punctures and pursuits

A spike strip produces a wheel contact mask. The vehicle stores the result at `C+0x1F10`.

The damaged tyre state affects:

- Lateral tyre force
- Wheel-speed coupling
- Available drive over time
- Radar detection
- Threat handling during the escape countdown
- The puncture sound

A single damaged tyre can therefore change the car's handling, trigger a pursuit and make escape harder.

See [punctures](05-driving-physics.md#punctures) and [the escape countdown](08-police-and-pursuits.md#the-escape-countdown).

## Difficulty

The setting at `GR+0xC0` influences several systems independently.

| System | Difficulty-dependent behaviour |
|---|---|
| Racing AI | Overall speed and skill influence |
| Recovery | Reset time and distance |
| Glue | Permitted slowdown and acceleration |
| Radar | Speed-dependent detection range |
| Police threat | Base threat radius |
| Pursuit | Starting level and progression |
| Immunity | Time after a pursuit |
| Fugitive damage | Minimum and maximum impact thresholds |

A race with police can also select different racer tuning before any active pursuit begins.

See [rubber banding](07-ai-and-traffic.md#rubber-banding) and [pursuit levels](08-police-and-pursuits.md#pursuit-levels).

## Lighting and shadows

The world light manager contains separate sky and ground ambient values, sun colour, sun position and vehicle lighting direction.

The vehicle lighting direction affects paint highlights. The sun position determines the projected shadow.

A low vehicle light can create a convincing sunset while an equally low shadow direction produces an excessively long projection.

Controlling the shadow direction separately preserves the lighting effect and limits the shadow length.

None of these values changes the track. Its sun and shade are [stored in the vertex colours](10-tracks-and-streaming.md#baked-light). A convincing night therefore needs four things together: fog, vehicle lighting, recoloured track light and lamps.

The rear-view mirror and the reflections are drawn after the fog has been switched off. They do not follow a change of the fog.

See [vehicle shadows](11-rendering-and-effects.md#vehicle-shadows).

## Particles and screen effects

A particle starts with a definition and a position in the world.

The viewport renderer checks its position relative to the camera. Under suitable conditions, an undrawn particle can create a screen-space splatter.

That splatter has its own lifetime, but still depends on the original definition.

The shipped effects omit the art setting needed to activate this path. Supplying the missing definition and material allows the existing renderer to produce lens droplets.

See [screen droplets](11-rendering-and-effects.md#screen-droplets).

## Free roam and route endings

Skipping the finish condition allows the race to continue. The AI graph still ends at its original destination.

An opponent reaching the end of a sprint can fail to find a suitable next edge, continue towards a barrier, collide and reset.

A complete free-roam implementation needs additional behaviour for route endings. Turning around or returning to a suitable earlier position are possible approaches.

The preferred solution remains unconfirmed.

See [Free Run](03-race-flow-and-profiles.md#free-run).

## Reusing existing systems

The following examples show how [HP2Menu](https://github.com/lucylicious23/HP2Menu) combines existing engine facilities.

| Feature | Original systems used |
|---|---|
| Autopilot | Driving commands, road sampling and steering |
| Free camera | Camera director and camera block |
| Cinema camera | AI paths, jump camera and ground projection |
| Night | Fog, ambient light, baked track light and headlights |
| Rain | Vehicle particles, streaks, splatters, acoustic zones and tyre limits |
| Snow | Vehicle particles, loaded track textures, baked track light and tyre limits |
| Lamps on every car | Skeleton bones and the lamp function |
| Light on the road | Draw calls of the track, drawn a second time |
| Police backup | Prepared police pool and `ChaseManager` |
| Police in Free Run | Participant count of the race classes |
| Wreckable police cars | Impact record of the body and release from a pursuit |
| Free spike strips | Strip manager with a substitute location |
| Helicopter without police | Helicopter manager with a substitute pursuit |
| Individual ghost mode | Temporary collision suspension |
| Long-distance teleport | Streaming, `GroundCache` and native vehicle placement |
| Replay | Input recording, level reset and playback |
| 3D overlays | EAGL matrices and the existing Direct3D 8 scene |
| Engine sound replacement | Original sound bank loader |
| Unused vehicles | Static model table and runtime catalogue |

The individual chapters distinguish the tested parts of these features from their remaining limitations.

[Handbook](README.md) · [Previous: Cut content](15-cut-content.md) · [Next: Address reference](17-address-reference.md)
