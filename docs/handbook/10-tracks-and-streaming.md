# 10. Tracks and streaming

## Contents

- [Track organisation](#track-organisation)
- [Level and section files](#level-and-section-files)
- [Logical nodes and physical sections](#logical-nodes-and-physical-sections)
- [The track object](#the-track-object)
- [Track textures in memory](#track-textures-in-memory)
- [The streaming window](#the-streaming-window)
- [Long-distance teleportation](#long-distance-teleportation)
- [Ground cache](#ground-cache)
- [Ground surface information](#ground-surface-information)
- [Collision queries](#collision-queries)
- [The drive path](#the-drive-path)
- [World objects](#world-objects)

## Track organisation

The PC tracks use four main environments.

- `tracks\Alpine`
- `tracks\Medit`
- `tracks\Parkland`
- `tracks\Tropics`

The examined installation contains 24 level variants with `aipaths.dat` files.

`tracks\Tracks.ini` supplies the track catalogue. Its entries identify the environment, display name, track ID, loop setting, prices and length.

For example, track 0 uses `Parkland`, display name `kTxtCoastalParklandsT11`, `loop=1` and a recorded length of 7.2. The four examined price fields are zero.

`TrackManager+0x08` holds the selected track index. Its information pointer is at `TrackManager+0x0C+4×trackIndex`.

`TrackInfo+0x18` indicates whether the track is a loop. The race logic uses this distinction when processing laps and open routes.

## Level and section files

A level directory such as `tracks\Alpine\level00` contains several representations of the world.

| File | Purpose |
|---|---|
| `aipaths.dat` | AI road graphs |
| `drvpath.ini` | Section order and effects |
| `level.dat` | Level records and spatial data |
| `level.fsh` | Level textures |
| `level.rob` | Additional level object data |
| `levelG.o` | EAGL level resource |
| `lighting.ini` | Lighting and selected glow settings |

The environment directory contains shared and section-specific files.

| File | Purpose |
|---|---|
| `compNN.o` | Visible section geometry |
| `compNN.viv` | Section archive |
| `persist.viv` | Persistent environment resources |
| `staticenvmap.fsh` | Static environment map |
| `trackenv.fsh` | Environment textures |
| `Tr.ini` | Historical track and weather settings |
| `TrCam.ini` | Camera configuration |
| `sun.ini` | Sun configuration |
| `verb.ini` | Acoustic configuration |
| `audiopts.ini` | Environmental sound points |

### Compartments

A physical section is often called a compartment.

The examined `Alpine\comp02.viv` contains the following resources.

| File | Purpose |
|---|---|
| `lightglow.dat` | Placed light glows |
| `mesh.sim` | Physics and collision surfaces |
| `particle.fsh` | Particle textures |
| `particle.mpb` | Section particle effects |

The accompanying `.o` file contains visible geometry.

Visible geometry and collision surfaces can differ substantially.

### Visible geometry

The `comp*.o` files in the track folders are [ELF objects](01-engine-structure.md#eagl-object-files). Their render methods contain lists of parameters for each draw call:

1. The textures, as references to `EAGL::TAR` symbols at intervals of eight bytes. The symbol names contain the texture name.
2. The vertex count and the position of the vertex data.
3. The index count and the position of the index data.

The indices have 16 bits and form triangle strips. Repeated indices join separate strips. Each vertex begins with its position as three `float` values. Colour and texture coordinates follow. Track vertices contain no normals.

Common vertex sizes are 24, 32 and 40 bytes.

This makes it possible to measure on which slopes each texture lies, and so to separate ground, road and rock without looking at the pictures.

**Derived from the code.** A reader based on this description understands about 60% of the draw calls in the four areas. The remaining ones use a layout that has not been worked out.

### Baked light

Sun and shade are stored in the vertex colours of the track. The renderer multiplies them with the texture. Some shadows are separate pictures that lie on the road like decals.

`EAGLObject::Draw` at `0x54E390` calls one function for every part of a model, `0x55E550`. The calls are at `0x54E52F`, `0x54E773` and `0x54F287`. The function runs a command stream. Command number 4 selects the vertex buffer.

| Offset in the vertex buffer object | Meaning |
|---|---|
| `+0x04` | Direct3D buffer |
| `+0x0C` | Size in bytes |
| `+0x10` | Bytes per vertex |
| `+0x14` | Set to zero by the constructor, no reader found |
| `+0x18` | Source data, which stays in memory |

Because the source stays in memory, a mod can rewrite the colours of a buffer right before it is drawn and restore them exactly later.

**Derived from the code.** HP2Menu 0.36 uses this to let the track light follow the time of day and the weather.

**Tested in the game.** The track light follows the time of day, rain and snow in HP2Menu 0.36.

### The four main materials

The track uses seven materials. Four of them cover almost everything. The vertex format tells them apart.

| Vertex format | Material | Picture |
|---|---|---|
| `0x142` | NamedTexture | texture 0 × vertex colour |
| `0x242` | ShadowTexture | texture 0 × shade in texture 1 |
| `0x342` | BlendedOverlay | texture 0 and texture 1 mixed by the alpha of texture 2 |
| `0x442` | BlendedWithShadow | the same × shade in texture 3 |

Each texture stage has its own coordinate set, and the order of the pictures in the file differs from the stages.

| Material | Stage 0 | Stage 1 | Stage 2 | Stage 3 |
|---|---:|---:|---:|---:|
| ShadowTexture, picture | 1 | 0 | | |
| BlendedOverlay, picture | 1 | 0 | 2 | |
| BlendedOverlay, coordinate set | 1 | 2 | 0 | |
| BlendedWithShadow, picture | 2 | 1 | 3 | 0 |
| BlendedWithShadow, coordinate set | 1 | 2 | 0 | 3 |

After a part has been drawn, these globals still describe it.

| Address | Meaning |
|---|---|
| `0x847944` | Primitive type |
| `0x8474FC` | Number of vertices |
| `0x847504` | Number of primitives |
| `0x847960` | Index object |
| `0x846954` | Direct3D textures, one per stage |
| `0x8465F8` | Model matrix |
| `0x846678` | View matrix |
| `0x8465B8` | Projection matrix |
| `0x846638` | View matrix × projection matrix |

**Derived from the code.** The mixes were read from the shader programs in `EAGL\eaglrm.o` and checked in a separate Direct3D 8 program with four tracks of the game. HP2Menu draws lit parts a second time from this information.

**Tested in the game.** HP2Menu 0.39 lights the tracks this way at night, with headlights and police light bars.

Where a part with a shade picture meets a part without one, the baked vertex colours match only if the shade counts as white. This was measured on about 19,000 vertex pairs on the tracks of all four areas. A mod that fades the painted shade out has to fade it to white. Fading it to the average of the picture leaves dark patches with straight edges.

Neighbouring track sections overlap. Both contain the same piece of road at the same height, built from different numbers of vertices. On the Alpine tracks this was seen between `comp06.o` and `comp08.o`. When both are loaded, the game draws the road twice at that place.

**Derived from the files.** A mod that draws parts again can use the depth test of the game for both copies. In a separate test program with track data this doubled the light on fewer than one in a thousand pixels.

## Logical nodes and physical sections

The route through an environment uses logical nodes. Each node selects a physical compartment.

In `Alpine\level00`, the examined `drvpath.ini` defines nine nodes.

| Logical node | Physical compartment |
|---:|---:|
| 0 | 2 |
| 1 | 1 |
| 2 | 12 |
| 3 | 11 |
| 4 | 10 |
| 5 | 23 |
| 6 | 14 |
| 7 | 4 |
| 8 | 3 |

The next node need not have the next numerical compartment ID.

Different routes can reuse physical sections in different orders and directions.

## The track object

The track is `[G+0x24]`. Its vtable at `0x6653A4` is published as `ConsoleObj_guess::vftable`.

The constructor and field use identify this object as the track manager for the loaded route.

| Offset in `T` | Meaning |
|---|---|
| `+0x04` | Logical node count |
| `+0x08` | Special loading state |
| `+0x0C` | Render call counter |
| `+0x10+4×v` | Initial node for viewport |
| `+0x30+4×v` | Current streaming node |
| `+0x38+4×v` | Requested prefetch node |
| `+0x40+v` | Streaming direction |
| `+0x44+4×v` | Loading readiness |
| `+0x5C` | Loaded `sky.fsh` |
| `+0x60` | Loaded `track.fsh` |
| `+0xA4` | Sun glow object |
| `+0xA8` | Node records |
| `+0x54A8+4×v` | Previous section buffer |
| `+0x54B0+4×v` | Current section buffer |
| `+0x54B8+4×v` | Next section buffer |
| `+0x54C0+4×v` | Prefetch buffer |
| `+0x54F8` | Replay streaming error |

`v` is the viewport index.

The recovered layout accommodates up to 63 logical nodes, with records for two views.

### Node layout

A node record occupies `0xA8` bytes.

`Node = T+0xA8+(2×nodeIndex+viewport)×0xA8`

The embedded mesh begins at `Node+0x84`, equivalent to `T+0x12C+(2×nodeIndex+viewport)×0xA8`.

| Node offset | Meaning |
|---|---|
| `+0x00` | Physical compartment ID |
| `+0x40` | Geometry data |
| `+0x44` | Archive buffer |
| `+0x48` | Streaming state |
| `+0x4C` | Linked EAGL geometry |
| `+0x84` | Mesh management |
| `+0xA4` | Section glow manager |

## Track textures in memory

`PersistentTrack::Load` at `0x4382A0` loads the textures that all sections share. They stay in memory for the whole race.

The FSH archive begins with `SHPI`. Its image count is at `+0x08`, and the entries with name and offset follow at `+0x10`. Each image has a chunk of type `0x69`, found by `0x5E6E30`. On first use, `0x555410` writes the marker `USED` into it, followed by the renderer's own texture record of `0x38` bytes.

| Texture record offset | Meaning |
|---|---|
| `+0x04` | Width |
| `+0x08` | Height |
| `+0x0C` | Mip levels |
| `+0x14` | Format |
| `+0x18` | Direct3D 8 texture |
| `+0x2C` | Pixel data pointer |

The examined track textures are DXT1 (`0x60`) or DXT3 (`0x61`) and contain one mip level.

| Area | Textures in `track.fsh` |
|---|---:|
| Alpine | 240 |
| Mediterranean | 179 |
| Parkland | 205 |
| Tropics | 542 |

The textures are in the managed pool, so a plugin can lock and change them.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) 0.35 uses this to turn ground, road, rock and tree textures white for its snow. The recolouring was checked with the texture files of all four areas, including the exact restoration. In the game the snow keeps a tint, because the light baked into the vertex colours still multiplies the white textures.

## The streaming window

The normal active window contains the previous, current and next sections. A fourth buffer holds a prefetched section.

For forward travel, these normally correspond to nodes `n−1`, `n`, `n+1` and `n+2`.

| Address | Purpose |
|---|---|
| `0x4392C0` | Load the track |
| `0x4389B0` | Read track configuration |
| `0x4395B0` | Initialise the starting window |
| `0x4396A0` | Set a viewport's node directly |
| `0x4397A0` | Get an active mesh |
| `0x439AA0` | Determine streaming direction |
| `0x439B50` | Get the next node |
| `0x439C00` | Get the previous node |
| `0x439D80` | Request prefetch |
| `0x439F40` | Update ordinary streaming |
| `0x43A3F0` | Update replay streaming |
| `0x43A7F0` | Advance the window |
| `0x43A910` | Begin asynchronous loading |
| `0x43A970` | Poll the asynchronous load |

`Track::GetViewportMesh` uses an unusual relative slot order.

| Slot | Section |
|---:|---|
| 0 | Next |
| 1 | Current |
| 2 | Previous |

### What controls streaming

`Track::UpdateStreaming` at `0x439F40` uses the relevant `CameraDirector`.

| Field | Meaning |
|---|---|
| `D+0x120` | Tracked position |
| `D+0x12C` | Tracked vehicle |
| `D+0x130` | Viewport |

`CameraDirector::RefreshTrackedPosition` at `0x40CD00` refreshes the position. The ordinary vehicle position method is `Car::vf00` at `0x41A9A0`.

The normal window follows the tracked car's position and direction relative to the route.

Replay playback uses recorded streaming information. See [replay streaming](13-replay-system.md#replay-streaming).

## Long-distance teleportation

Consider a car in section 4 with sections 3, 4 and 5 active.

Moving the body directly to section 11 leaves the active collision window behind. The body can lose its ground face at `B+0x214`.

`Car::CheckStuck` then requests recovery. If the correct geometry is still missing, the recovered car can immediately require another reset.

**Tested in the game.** The failure appears as repeated blinking and resetting.

### Rebuilding the window

`Track::SetViewportNode` at `0x4396A0` takes a viewport and logical node index.

It releases the previous section resources, selects the new current node, initialises the direction and loading state, and builds the required section window.

### Placement sequence

A complete placement involves more than changing the position vector.

| Order | Action | Address |
|---:|---|---|
| 1 | Determine the destination section | Route and mesh data |
| 2 | Load the streaming window | `0x4396A0` |
| 3 | Check mesh coverage in XZ | `0x43B4F0` |
| 4 | Clear the ground cache | `0x43ABD0` |
| 5 | Project the destination onto the road | `0x43AC70` |
| 6 | Move the vehicle through its entity | `0x4A6380` |
| 7 | Synchronise the body | `0x442DD0` |
| 8 | Reset vehicle dynamics | `0x425A80` |
| 9 | Refresh the AI sample | `0x4CCBC0` |
| 10 | Set the previous remaining distance to `-1.0` | `E+0x234` |
| 11 | Refresh the tracked position | `0x40CD00` |

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supports five waypoints, the start line, the leading racer, the nearest police car, XZ coordinates, long-distance placement and reloading the current track area.

A crossing can still cause the wrong section to be selected.

**Not confirmed.** Restoring a saved checkpoint with its exact heading and speed, and specifying a heading for coordinate placement, remain untested.

## Ground cache

The `GroundCache` begins at `B+0x1FC` and occupies `0x54` bytes.

| Cache offset | Body offset | Meaning |
|---|---|---|
| `+0x00` | `+0x1FC` | Ground plane reference point |
| `+0x0C` | `+0x208` | Ground normal |
| `+0x18` | `+0x214` | `GroundFace` pointer |
| `+0x1C` | `+0x218` | Vertex 0 |
| `+0x28` | `+0x224` | Vertex 1 |
| `+0x34` | `+0x230` | Vertex 2 |
| `+0x40` | `+0x23C` | Vertex 3 |
| `+0x4C` | `+0x248` | Acoustic code |
| `+0x4E` | `+0x24A` | Material and surface flags |
| `+0x50` | `+0x24C` | Viewport that supplied the result |
| `+0x52` | `+0x24E` | Possibly alignment or padding |

`GroundMesh::FindGroundFaceInCell` at `0x43AE10` copies much of this information.

`Body::UpdateGroundAndSafePosition` at `0x442B20` supplies the current position to the ground query.

Caching the last successful ground surface avoids repeating the complete search when a body remains on the same road polygon.

## Ground surface information

Two bytes in a `GroundFace` supply several properties.

| Field | Meaning |
|---|---|
| `+0x3A` | Material and surface flags |
| `+0x3B`, lower four bits | Surface matching group |
| `+0x3B`, upper four bits | Acoustic environment |

The packed byte is read at `0x43AFD2`. The result is stored in the cache at `0x43AFEC`.

The jump camera uses the lower four bits when comparing surfaces. The audio system uses the upper four bits to identify its acoustic zone.

### Surface settings

`tracks\surface.ini` describes properties including amplitude and wave number.

| Surface section | `amplitude` | `wavenumber` |
|---|---:|---:|
| `PAVED_SURFACE` | 0.025 | 0.016 |
| `GRAVEL_SURFACE` | 0.08 | 0.030 |
| `GRASS_SURFACE` | 0.03 | 0.02 |
| `WATER_SURFACE` | 0.15 | 0.03 |

`tracks\RumbleValues.ini` supplies additional feedback values.

The data also contains names for snow, ice and wet asphalt. The existence of a rumble setting does not establish that a normal race uses the corresponding tyre or particle behaviour.

See [road surfaces](05-driving-physics.md#road-surfaces).

## Collision queries

`CollisionWorld::TraceSegment` at `0x43F000` tests a line between two world points.

The identified arguments cover the start, end, normal, hit position, object information, viewport and flags.

The function can return whether the line hit anything, the hit position, the surface normal and information about the object.

Viewport `-1` can consider meshes belonging to all available views.

| Function | Question |
|---|---|
| `GroundCache::ProjectToGround`, `0x43AC70` | What is the ground height beneath this point? |
| `CollisionWorld::TraceSegment`, `0x43F000` | Is there an obstruction between these two points? |

These queries serve different purposes. A road point can have a valid ground height while a camera above it still intersects visible scenery.

## The drive path

`g_GOBManager` at `0x722F88` points to another representation of the route.

| Field | Meaning |
|---|---|
| `GOBManager+0x1C` | Drive path object |
| `DrivePath+0x14` | Point count |
| `DrivePath+0x20` | Array of three-component points |
| `GOBManager+0x20` | Cumulative distances |
| `GOBManager+0x24` | Total distance |
| `C+0x1F30` | Current vehicle drive path index |

Each point occupies 12 bytes.

| Address | Function |
|---|---|
| `0x41A9D0` | `Car::RebuildDrivePathIndex` |
| `0x41AA20` | `Car::UpdateDrivePathIndex` |
| `0x4D8AA0` | `GOBManager::FindNearestDrivePathIndex` |
| `0x4D8B30` | `GOBManager::UpdateDrivePathIndex` |
| `0x4D8CB0` | `GOBManager::GetDrivePathPose` |

The incremental search can fall back to a wider search when the local neighbourhood is unsuitable.

### Three route representations

| System | Purpose |
|---|---|
| `Track` and `drvpath.ini` | Load and draw physical sections |
| AI graphs and `aipaths.dat` | Steering, route selection and race progress |
| GOB drive path | Additional positioning and recovery functions |

## World objects

`World::DrawSpatialObjects` at `0x4D8790` draws global and spatially organised objects.

`GOBManager::UpdateActiveObjectCells` at `0x4D88A0` updates the active cells.

The reconstructed grid uses cells approximately 50 metres across. The normal draw pass considers a radius of three cells around the relevant camera position, giving a seven-by-seven area.

Two important virtual draw calls are at `0x4D87C4` and `0x4D881D`.

For one group of destructible objects, the following addresses are known.

| Property | Address |
|---|---|
| Vtable | `0x65DD34` |
| Draw slot | `0x65DD3C` |
| Draw function | `0x434510` |

Skipping a draw call can hide an object while leaving its collision state intact.

**Not confirmed.** General control of individual world objects and their physical state remains incomplete.

[Handbook](README.md) · [Previous: Camera system](09-camera-system.md) · [Next: Rendering and effects](11-rendering-and-effects.md)
