# 11. Rendering and effects

## Contents

- [Renderer and drawing order](#renderer-and-drawing-order)
- [Matrices](#matrices)
- [Fog](#fog)
- [Lighting](#lighting)
- [Vehicle shadows](#vehicle-shadows)
- [Sky and sun glow](#sky-and-sun-glow)
- [Environment reflections](#environment-reflections)
- [Vehicle lights](#vehicle-lights)
- [Track lights](#track-lights)
- [Vehicle particles](#vehicle-particles)
- [Particle definitions](#particle-definitions)
- [The particle pool](#the-particle-pool)
- [Streaks](#streaks)
- [Screen droplets](#screen-droplets)
- [Weather](#weather)
- [World particles](#world-particles)
- [Skid marks](#skid-marks)
- [Detail and visibility](#detail-and-visibility)
- [The small map](#the-small-map)
- [Interface pictures](#interface-pictures)

## Renderer and drawing order

The PC renderer uses EAGL and Direct3D 8.

| Address | Meaning |
|---|---|
| `0x722C04` | EAGL render context |
| `0x722C08` | Main world viewport |
| `0x722C0C` | Secondary viewport |
| `0x722C10` | Overlay viewport |
| `0x847068` | `IDirect3DDevice8*` |

The original executable uses the Direct3D 8 interface even when a separate graphics wrapper is present.

### Race rendering

The published symbol table assigns `Race::RenderFrame` to both `0x4D7E10` and `0x4D7710`.

The outer function at `0x4D7E10` iterates the player viewports. The function at `0x4D7710` draws a viewport.

The outer function is called from `0x48ED67` during a race, `0x48AE17` in a replay, `0x48A2A7` at the end of a race, `0x489FE7` with the results and `0x4876D7` on the starting grid. Between these calls and the simulation nothing else moves the scene. What it draws comes from three places:

| Content | Position | Rotation |
|---|---|---|
| Car, with wheels, shadow and lamps | Rigid body `+0x2A8` | Rigid body `+0x2B4`, 3 × 3 |
| Loose object, helicopter | Object `+0x1C` | Object `+0x28`, 3 × 3 |
| Camera in use | Controller `+0x08` | Target `+0x14`, view angle `+0x20`, up vector `+0x40` |

The rigid bodies lie in a pool of 40 at `0x6E27A0`, `0x2E0` bytes each. The byte at `0x6E2778` plus the index is 0 for a body in use.

The world-render call at `0x4D7ECE` is an important point for lighting changes.

The approximate drawing order is:

1. Prepare the camera and main viewport.
2. Prepare rendering state.
3. Update track fog.
4. Begin the fog phase.
5. Draw track sections.
6. Prepare the secondary viewport.
7. Draw skid marks.
8. Draw global and spatial world objects.
9. Draw vehicles.
10. End the fog phase.
11. Draw track lights.
12. Run the vehicle glow and secondary pass.
13. Draw vehicle particles.
14. Draw world particles.
15. Process the particle queue.
16. Run the sun pass.
17. Complete the remaining world passes.
18. End the world viewport.
19. Update the rear-view mirror and the [reflections](#environment-reflections).
20. Draw screen particle effects.
21. Complete rendering.

The order determines which camera, fog and projection state is available to each effect.

## Matrices

`ViewPort::RegisterSymbols` at `0x562030` registers the EAGL matrix symbols.

| Address | Meaning |
|---|---|
| `0x846678` | `eagl_EAGL__ViewPort__gpViewMatrix` |
| `0x8465B8` | Projection matrix |
| `0x846638` | `eagl_EAGL__ViewPort__gpViewProjection` |

These addresses contain the 4×4 float matrices directly.

The view matrix transforms a world point into camera space. The projection matrix produces clip coordinates, from which the renderer obtains screen coordinates.

`ViewPort::BeginScene` at `0x550060` installs the matrices. `ViewPort::EndScene` at `0x550260` completes the scene.

`ViewPort::TestSphere` at `0x550310` performs a visibility test.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) draws AI paths, road edges, police radii, vehicle boxes and speed arrows immediately before the main scene ends at `0x4D7922`. The original test reported no noticeable loss of frame rate.

## Fog

The active PC race fog comes from the level's `drvpath.ini`.

| Address | Function |
|---|---|
| `0x4389B0` | `Track::ReadDrivePathConfig` |
| `0x43A780` | `Track::InitializeFog` |
| `0x43A720` | `Track::UpdateViewportFog` |
| `0x436230` | `FogSystem::BeginPhase` |
| `0x436240` | `FogSystem::EndPhase` |
| `0x436340` | `FogSystem::SetImmediate` |
| `0x436390` | `FogSystem::SetAndRamp` |
| `0x436490` | `FogSystem::RampFloat` |
| `0x436640` | `FogSystem::Apply` |

The settings distinguish sunlight and base fog. Relevant keys include `SunFogDensity`, `SunFogSkyDensity`, `SunFogColorR`, `SunFogColorG`, `SunFogColorB` and their `BaseFog` equivalents.

An examined Alpine effects record uses a world density of 0.1, a sky value of zero and RGB values of 40, 40 and 43 for both groups.

### Environment values

| Environment | World density | Sky multiplier |
|---|---:|---:|
| Alpine | About 0.10 | 0 |
| Mediterranean | About 0.16 | 0 |
| Parkland | About 0.20–1.00 | About 0.003–0.03 |
| Tropics | About 0.08 | 0–0.006 |

### `FogSystem`

The object is `[G+0x80]`.

| Offset | Meaning |
|---|---|
| `+0x04`–`+0x40` | Interpolation state |
| `+0x44` | Alpha |
| `+0x48` | Red |
| `+0x4C` | Green |
| `+0x50` | Blue |
| `+0x54` | Fog start |
| `+0x58` | Fog end |
| `+0x5C` | Density |
| `+0x60` | Sky fog multiplier |
| `+0x64` | Table fog mode |
| `+0x68` | Vertex fog mode |
| `+0x70` | Fog phase of the frame is running |
| `+0x71` | Quality-dependent enable flag |

`FogSystem::Apply` switches the fog on only when its second argument, `+0x70` and `+0x71` are all set. `BeginPhase` sets `+0x70`. `EndPhase` clears it and switches the fog off. Whatever is drawn after the end of the phase has no fog.

World fog uses density multiplied by 0.01. Sky fog uses density multiplied by the sky multiplier and 0.04.

The renderer then limits the result. A world density of 0.10 therefore gives approximately 0.001 at the next stage.

### Render state functions

| Address | State |
|---|---|
| `0x559F20` | Fog enabled |
| `0x559F60` | Table fog mode |
| `0x559FC0` | Vertex fog mode |
| `0x55A020` | Start |
| `0x55A030` | End |
| `0x55A040` | Density |
| `0x55A0A0` | Colour |
| `0x5677C0` | EAGL fog application |

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) changes fog colour, density, sky fog and the enable state, including on low graphics settings. It can replace the values immediately before application and restore them afterwards.

## Lighting

The world lighting manager is `[G+0x38]`.

| Offset in `W` | Type | Meaning |
|---|---|---|
| `+0x0C` | `float[3]` | Ambient light from the sky |
| `+0x18` | `float[3]` | Ambient light from the ground |
| `+0x24` | `float[3]` | Sun position |
| `+0x30` | `float[4]` | Projected shadow colour and alpha |
| `+0x40` | `float[3]` | Normalised vehicle lighting direction |
| `+0x4C` | `float[3]` | First light colour |
| `+0x58` | `float[3]` | First light direction |
| `+0x64` | `float` | First light intensity |
| `+0x68` | Record | Second light |
| `+0x84` | Record | Third light |

Each light record occupies `0x1C` bytes.

| Address | Function |
|---|---|
| `0x542F60` | `WorldLightManager::vf03` |
| `0x542F90` | `WorldLightManager::SetDefaults` |
| `0x5430F0` | `WorldLightManager::ReadLighting` |
| `0x543570` | `WorldLightManager::GetLight` |

### Sun position

`lighting.ini` contains sections including `[ambientsky]`, `[ambientground]`, `[sun]` and `[shadowcolour]`.

The examined example contains sky RGB values of 196, 170 and 162, ground values of 48, 41 and 40, and sun values of 254, 226 and 207.

Its sun position is approximately `(-691.71, 589.632, 2726.86)`. The shadow colour is black with alpha 180.

The effective sun position can also come from `level.dat`.

| Field or function | Meaning |
|---|---|
| `LevelManager+0x4C` | Level object record count |
| `LevelManager+0x64` | Record table |
| `0x4D9A20` | `LevelManager::GetRecord` |

Class 4 identifies the sun record. The raw level data contained such a record in 23 of the 24 examined level variants. `Parkland\level03` was the exception.

The game can fall back to `[sun]` when a suitable level record is missing.

### Vehicle lighting

The loader also looks for separate fields including `carposition_x`, `carposition_y` and `carposition_z`.

Some configuration files contain spelling variations. The strings requested by the loader determine which entries it recognises.

The sun position at `W+0x24` and vehicle lighting direction at `W+0x40` can differ.

**Tested in the game.** Changing these values moves car shadows and changes the highlight on the paint. Vehicle brightness and ambient colour also respond.

The track lighting is [baked into the vertex colours](10-tracks-and-streaming.md#baked-light) and into a few shadow pictures. A bright patch on a building therefore remains visible during a dark lighting setting, unless the vertex colours are changed too.

### Positional lights

The EAGL symbol `gpPositionalLightSources` stands for an array of 28 values at `0x722B80`. The function at `0x4D58B0` fills it once at startup, and `0x4D66F0` registers the symbol. None of the extracted model files refers to it.

The PC version therefore has no light that comes from a lamp. Its lamps are pictures only. Neither the road nor the cars get any light from them.

**Derived from the code.** HP2Menu lights the road by [drawing the lit parts again](10-tracks-and-streaming.md#the-four-main-materials).

## Vehicle shadows

The renderer supports projected vehicle shadows and a simpler textured ground shadow.

`VehicleRenderer::DrawBody` at `0x413890` calls `VehicleRenderer::DrawShadow` at `0x432080` from `0x4138A4` and `0x4138AD`.

`ShadowManager::DrawVehicleShadow` at `0x542540` selects the relevant path.

| `L+0x05` | `L+0x06` | Result |
|---:|---:|---|
| 0 | 0 | No vehicle shadow |
| 0 | 1 | Simplified ground shadow |
| 1 | 1 | Normal shadow paths |

The renderer also checks shadow geometry, distance, ground surfaces, graphics settings and the current rendering state.

### Long shadows at a low sun

`ShadowManager::DrawProjected` at `0x5427D0` uses `W+0x24`.

When the sun's Y component is at least 1,000, it multiplies that component by three. Otherwise, it multiplies it by four. It then normalises the direction.

The projection calculation at `0x5429A0` depends on the reciprocal of the dot product between the ground normal and the projection direction.

As the direction approaches the ground plane, the denominator approaches zero. Even a small change in road slope can greatly increase the shadow length or reverse its direction.

On flat ground at a sun elevation of one degree, the fourfold Y adjustment gives a shadow-to-height ratio of approximately:

`1/(4×tan(1°)) ≈ 14.3`

This explains the extreme shadows observed during sunset and night lighting.

### Shadow correction

The [HP2Menu correction](https://github.com/lucylicious23/HP2Menu) limits the minimum elevation of the shadow direction separately from the lighting direction.

Its default minimum is 15°, with an additional limit to avoid raising a lower original level setting unnecessarily.

**Tested in the game.** The correction keeps low-sun vehicle shadows under control while allowing low vehicle lighting.

## Sky and sun glow

### Sky

The sky drawing path uses `EAGLObject::Draw` at `0x54E390` and considers a field at `sky+0xC8`.

The render context stores its background colour at `+0x30`.

The original setup at `0x4D6BE0` and `0x55EDB0` includes the value `0xFF3A4D3A`, a dark olive green. Disabling sky geometry can expose this background.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can hide the sky and control the background colour.

### Sun glow

| Address | Function |
|---|---|
| `0x436D30` | `SunGlow::Initialize` |
| `0x437010` | `SunGlow::Draw` |
| `0x540660` | `Glow::DrawWorld` |

A sun glow object exists at `Track+0xA4`. The game also contains references to `[SunGlow]` and `sun.fsh`.

The normal sun call at `0x4D78FE` reaches `Track::DrawSunPass` at `0x439A60`, then `PersistentTrack::SunPassStub` at `0x4389A0`.

The latter returns without drawing the sun glow.

No active ordinary direct caller of `SunGlow::Draw` has been identified.

Calling it is not enough. `Glow::DrawWorld` treats the sun in a special way.

| Offset in the sun object | Meaning |
|---|---|
| `+0x00` | Position, 2,000 units from the camera |
| `+0x18` | The glow that is handed to `Glow::DrawWorld` |
| `+0xEC` | Colour |
| `+0x105` | Set for the sun: the glow stands relative to the camera |

For a glow with this flag, the code at `0x540919` writes zero to the opacity of the current viewport at `0x6A6658` and reads it back at once. The sun is always drawn fully transparent.

The size and colour come from `[SunGlow]` in `lighting.ini`. The Mediterranean tracks use a size of 1,500, for example. The picture `sung` in `sun.fsh` exists in all four areas.

**Tested in the game.** With the original method called after the normal sun pass, nothing was visible. This fits the code.

**Tested in the game.** Drawn as an ordinary glow in the direction of the light, 2,000 units from the camera, the glare is visible. The 3×3 constant at `0x66EAE0`, which the track lights use, suits this call. It is only a glare without a disc. The sun itself is painted into the sky picture.

The PlayStation 2 version draws its sun over the finished picture (`0x1252B0`). A block in each track (`0x34202`) lists up to six layers. On a screen 640 pixels wide, a sunny track uses these four:

| Picture | Strength | Size | Colour | Turned |
|---|---:|---:|---|---:|
| `SUNCENTER` | 1.0 | 60 | 255, 200, 100 | 0° |
| `SUNCENTER` | 0.5 | 320 | 130, 110, 25 | 0° |
| `SUNMAJORRAYS` | 0.7 | 800 | 159, 122, 75 | 0° |
| `SUNMAJORRAYS` | 0.32 | 800 | 166, 119, 72 | 90° |

All layers are added to the picture and dimmed together: the game reads a square of 32 × 32 pixels around the sun from the depth buffer and counts how much of it is sky. The rays also turn slightly as the sun moves across the screen. Overcast tracks have no layers.

* A colour value of 128 leaves the picture as it is, 255 doubles it.
* The first layer is drawn with the depth of the horizon, so walls and trees cover it pixel by pixel. The others are drawn in front of everything.
* `SUNMAJORRAYS` is a soft star with six wide arms on a picture of 256 × 256 pixels. Its middle lies 8 pixels to the right of the centre of the picture and 6 above it. The block shifts these layers by 9 and 28 pixels to make up for that. A mod with its own picture must not shift it.
* The opacity of that picture falls to a third within a fifth of its size. What the eye sees is therefore a shine around the sun and not long beams.

The PC version runs on the Direct3D 8 of Windows, which has no visibility queries. The free part of the sun can be measured with a second render target that shares the depth buffer of the world: a black square, then a white one at the depth of the sun, copied into a small surface and read a few pictures later.

Each environment of the PC version still contains a `sun.ini` with a sun and lens flares. It names `.ssh` pictures, the format of the console, and nothing in the program reads it.

## Environment reflections

`VehicleManager::SelectRenderQuality` at `0x431280` selects the reflection configuration.

| Mode | Meaning |
|---:|---|
| 0 | Lowest or disabled configuration |
| 1 | Static or reduced environment reflections |
| 2 | Dynamic environment reflections |

The active selection is stored at `VM+0x13D78`.

The rendering path calls `EnviroReflection::Update` at `0x53E7E0` from `0x4D7985`.

### Faces and the rear-view mirror

The same object draws the reflections on the paint and the rear-view mirror. Each picture is one face with a record of `0x6C` bytes. The function at `0x53EBF0` draws a face, `0x53E7C0` returns its texture.

| Face | Use | Drawn |
|---:|---|---|
| 2 | Rear-view mirror, fetched by `HudRearView::vf19` at `0x476A00` | Every second frame |
| 0, 5, 1 and 3 | Reflections on the cars | In the frames between, only in mode 2 |

The mirror contains the track, the world objects, the vehicles and their second pass. The other faces contain only the current track section, through `Track::DrawReflection` at `0x4399A0`.

| Call | Draws |
|---|---|
| `0x53EC99` | Track sections in the mirror |
| `0x53ECDD` | Second vehicle pass in the mirror |
| `0x53EC85` | Track section in the reflections |

`Race::RenderFrame` calls all this after `FogSystem::EndPhase`. The mirror and the reflections therefore never have fog, and at night the sky in them stays bright. Changed textures, such as snow, do appear in them.

**Tested in the game.** The missing fog and the bright night sky are visible in the rear-view mirror.

**Tested in the game.** Starting the fog phase again around these calls gives the mirror the fog of the scene and a dark sky at night.

### Sphere mapping

The resource symbol `gSphereMapScale` corresponds to the published variable `eagl_gSphereMapScale` at `0x6D20A0`.

`VehicleRenderer::UpdateConstants` at `0x412F00` supplies a value of about 0.85.

The examined paint vertex shader uses this parameter to scale reflection sampling coordinates. The final colour weighting takes place later.

It has not been established as a direct percentage control for reflection intensity.

**Not confirmed.** [HP2Menu's reflection freeze](https://github.com/lucylicious23/HP2Menu) suppresses updates to the dynamic environment map. It requires dynamic reflections and remains untested.

## Vehicle lights

### Glow controller

The vehicle glow controller begins at `M+0x50`.

| Controller offset | Meaning |
|---|---|
| `+0x44` | Definition count |
| `+0x48` | Glow groups |
| `+0x2E8` | Definitions |
| `+0x2EC` | Initialisation state |
| `+0x300` | Skeleton and bone information |

Groups have a stride of `0xA8`. Definitions have a stride of `0xF8`.

| Address | Function |
|---|---|
| `0x4307C0` | `VehicleGlow::Load` |
| `0x430900` | `VehicleGlow::LoadDefinitions` |
| `0x430CF0` | `VehicleGlow::AttachGroup` |
| `0x430EB0` | `VehicleGlow::UpdateBones` |
| `0x430FA0` | `VehicleGlow::Draw` |
| `0x431090` | `VehicleLightController::SetState` |
| `0x42C040` | `VehicleModel::UpdateLightStates` |
| `0x42C010` | `VehicleModel::DrawGlows` |
| `0x540AC0` | `Glow::DrawVehicle` |

### Headlights

At `0x42C08A`, the normal PC renderer explicitly supplies the disabled state for glow group 2.

The Ferrari F50 and Vauxhall VX220 already associate their front light points with headlight definitions.

The F50 uses `LIGHT_HEAD_LEFT1` and `LIGHT_HEAD_RIGHT1`.

Another eight models have usable headlight bones.

| Model | Headlight bones |
|---|---|
| Porsche 911 Turbo | Present |
| Ferrari 550 Barchetta | Present |
| Ford Crown Victoria | Present |
| Lamborghini Diablo VT | Present |
| Ferrari 360 Spider | Present |
| Opel Speedster | Present |
| Dodge Viper GTS | Present |
| BMW Z8 | Present |

Global bone IDs 22 and 23 are resolved through the table at `0x692C20` and the function at `0x42EFB0`.

The Speedster and Z8 also contain suitable unused glow definitions.

The F50's `lightglow4` has a size of about 0.2 metres and alpha 128. This makes the original effect relatively faint.

| Definition offset | Meaning |
|---|---|
| `+0x0C` | Size parameter |
| `+0x10` | Additional size parameter |
| `+0x14` | Six quad vertices |
| `+0xD4` | Packed colour |
| `+0xE3` | Alpha byte |
| `+0xE8` | Floating-point alpha |

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can enable the original light groups on the ten identified models and increase their size and brightness.

The horn bit `0x200` can briefly enable or brighten the headlight group.

Other models have no headlight bones, so the original light groups alone cannot provide universal support. The lamp function itself can, see the next section.

### Lamps for every car

The bones for the rear are complete: all 41 car models have `LIGHT_TAIL_LEFT1` and `LIGHT_TAIL_RIGHT1`, bones 25 and 27, traffic included. Bones 26 and 28 mark a second pair on some of them. The 17 traffic models have no light definitions at all. Their controller holds a definition count of zero, and `VehicleGlow::Draw` returns at once. That is why traffic never shows brake lights in the PC version.

The lamp function itself does not need a light group. `Glow::DrawVehicle` at `0x540AC0` takes a definition, the camera director, the orientation of the car at `M+0xF40`, a position in the world and a direction.

| Step | How |
|---|---|
| Position | A point in the space of the model, multiplied by the matrix at `M+0x3A0`. The front of a model is at negative z. |
| Direction | `(0, 0, 1)` for the front, `(0, 0, -1)` for the rear, table at `0x693380` |
| Before the first lamp | `0x55CC70` on the object at `0x83EF78` with the controller as argument, then `0x5575C0` with 0 on the object at `0x722C04` |
| After the last lamp | `0x5575C0` with 1 |

More fields of a definition:

| Definition offset | Meaning |
|---|---|
| `+0x00` | Flash frequency, 0 for a steady light |
| `+0x04` | Scale |
| `+0x14` | Corners of the quad. The function draws corners 0, 1, 2 and 2, 3, 0. |
| `+0x74` | Six texture coordinates |
| `+0xDC` | Picture |
| `+0xE0` | Red, green, blue |
| `+0xE4` | Fade with the viewing angle. The quad then stands fixed on the car. |

`VehicleGlow::Draw` is called from one place only, `0x42C02B`, and runs for every visible car.

**Derived from the code.** The places of the tail lamps were read from the skeleton files and checked on pictures of all models. For the headlights of the other models, the places were measured on the models. HP2Menu draws headlights, tail lights and brake lights for all cars this way.

**Tested in the game.** The lamps sit in the right places on player, traffic and police cars, and the brake lights of the traffic work.

### Police lights and siren

The call at `0x42C0D1` updates glow group 1 using the police or siren state.

`C+0x62B` also supplies a separate audio path at `0x51AB08`.

**Tested in the game.** Police lights can remain active while the siren is silent. The sound and visual effects can be controlled independently.

## Track lights

The track configuration loader at `0x4389B0` processes track glow settings.

`PersistentTrack::Load` at `0x4382A0` loads `lightglows.fsh`. The section binding path at `0x437540` processes `lightglow.dat`, then `TrackGlowManager::Initialize` at `0x43E4C0` prepares the instances.

The drawing path proceeds through:

| Address | Purpose |
|---|---|
| `0x4D788D` | Track glow call |
| `0x4399F0` | `Track::DrawGlows` |
| `0x437D10` | `TrackNode::DrawGlows` |
| `0x43E940` | `TrackGlowManager::Draw` |
| `0x540660` | `Glow::DrawWorld` |

Most examined `lightglow.dat` files contain only eight bytes.

Six files contain substantially more data.

| Environment | Section | File size |
|---|---:|---:|
| Alpine | 02 | 292 bytes |
| Mediterranean | 05 | 1,084 bytes |
| Mediterranean | 11 | 2,932 bytes |
| Parkland | 06 | 3,196 bytes |
| Parkland | 15 | 3,724 bytes |
| Parkland | 20 | 3,196 bytes |

The settings `GlowDistScale` at `0x83EF98` and `GlowScale` at `0x6A6648` affect size.

The recovered relationship is approximately `distance/GlowScale+GlowDistScale`.

**Not confirmed.** The [track light controls](https://github.com/lucylicious23/HP2Menu) need a test on a section containing suitable glow data.

## Vehicle particles

The engine has separate vehicle and world particle systems.

Vehicle particles cover smoke, sparks, dirt, glass, explosions and wheel effects. World particles cover environmental effects such as waterfalls, lava and geysers.

### Loading

`CarParticle::LoadDefinitions` at `0x41ED00` processes resources including:

- `Particle\particle.mpb`
- `Particle\particle.fsh`
- `Particle\carfx.ini`
- `Particle\carfx.fsh`

The examined `particle.mpb` is 8,788 bytes long. Its header specifies format 7, an initial collection of 39 records and 36 emitter descriptions.

Parsing all 36 named emitter records reaches the end of the file exactly.

### Vehicle emitter list

The loader's list at `0x65D978` contains 19 entries of `0x10` bytes.

| ID | Emitter |
|---:|---|
| 1 | `emitter_dirt` |
| 2 | `emitter_sparks` |
| 3 | `emitter_gravel` |
| 4 | `emitter_grass` |
| 5 | `emitter_smoke` |
| 6 | `emitter_fire` |
| 7 | `emitter_water` |
| 8 | `emitter_mud` |
| 9 | `emitter_leaves` |
| 10 | `emitter_mulch` |
| 11 | `emitter_glass` |
| 12 | `emitter_crash_debris` |
| 13 | `emitter_exhaust` |
| 14 | `emitter_wood` |
| 15 | `emitter_smokebomb` |
| 16 | `emitter_explosion` |
| 17 | `emitter_burst` |
| 18 | `emitter_bombsparks` |
| 19 | `emitter_wash` |

Every list entry contains a name, ID, material and screen-splatter material.

The loader can also use `carfx.ini`. For example, the MPB includes `emitter_spark`, while the vehicle list requests `emitter_sparks`. The INI contains a matching plural section.

Subtracting 19 from 36 would therefore give an unreliable count of working unused effects.

The list ends with an empty entry. Only two instructions refer to it, at `0x41EDC7` and `0x41EDD0`. Pointing them to a longer copy of the list loads further effects from the MPB file. HP2Menu loads `emitter_snow` this way, with the ID `0x41`.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can trigger the 19 vehicle effects on a selected car, once or continuously.

## Particle definitions

| Property | Value |
|---|---|
| Definition table | `0x6D20F8` |
| Record size | `0x98` bytes |
| Current count | `0x6E2010` |
| Checked upper limit | 32 definitions |

| Offset | Meaning |
|---|---|
| `+0x00` | Name |
| `+0x04` | ID |
| `+0x08` | Particle count |
| `+0x0C` | Lifetime |
| `+0x10` | Delay |
| `+0x14` | Vertical speed |
| `+0x18` | Directional speed |
| `+0x1C` | Lateral speed |
| `+0x20` | Speed variation |
| `+0x24` | Spread |
| `+0x28` | Rotation speed |
| `+0x2C` | Rotation |
| `+0x30` | Rotation variation |
| `+0x34` | Gravity, in units of 1/30 m/s² |
| `+0x38` | Initial rotation |
| `+0x3C` | Share of the car's own speed |
| `+0x40` | Damping |
| `+0x44` | Weight towards the bottom |
| `+0x48` | Initial size |
| `+0x4C` | Growth |
| `+0x50` | Size variation |
| `+0x54` | Initial colour |
| `+0x58` | Final colour |
| `+0x5C` | Colour variation |
| `+0x60` | Material |
| `+0x64` | Streak setting |
| `+0x68` | Rendering distance |
| `+0x6C` | Texture or art entry |
| `+0x70` | Additional effect link |
| `+0x74` | Screen-splatter count |
| `+0x78` | Screen-splatter lifetime |
| `+0x7C` | Screen-splatter material |
| `+0x80` | Screen-splatter size |
| `+0x84` | Screen-splatter variation |
| `+0x88` | Screen-splatter colour |
| `+0x8C` | Screen-splatter probability |
| `+0x90` | Screen-splatter texture |

### Materials

| Address | Material |
|---|---|
| `0x6E1DC0` | Ordinary vehicle particle material |
| `0x6E1D78` | Additive or luminous material |
| `0x6E1D30` | Screen-splatter material |

Sparks, fire, explosions, bursts and bomb sparks use the luminous material.

All 19 entries request the same splatter material.

The material objects are prepared during startup in the range `0x41C5C0`–`0x41C640`. The shared initialisation call includes `0x553410`.

## The particle pool

`CarParticle::Spawn` at `0x41C6A0` allocates a vehicle particle from a shared fixed array.

| Property | Value |
|---|---|
| Start | `0x6D42B0` |
| End, exclusive | `0x6E1CA8` |
| Record size | `0x7C` bytes |
| Entries | 450 |
| Total size | 55,800 bytes |

| Particle offset | Meaning |
|---|---|
| `+0x00` | Definition pointer |
| `+0x04` | Remaining lifetime |
| `+0x06` | Original lifetime |
| `+0x0C` | Position |
| `+0x18` | Velocity |
| `+0x24` | Size |
| `+0x48` | Current colour |
| `+0x58` | Previous position for the first view |
| `+0x64` | Previous position for the second view |
| `+0x70` | Per-view history flags |

The spawn function checks the definition, graphics resources, quality settings, emission delay and available space.

Heavy traffic, crashes and pursuits can fill the original pool. Rain competes for the same entries as smoke, dust, glass and explosions when implemented through this system.

`CarParticle::Update` at `0x41D020` runs at 30 Hz. It handles lifetime, movement, damping, rotation, growth, colour and linked effects.

The examined spark definition requests 30 particles with a lifetime of 20, no tick delay, short streaks and a rendering distance of 130. At one lifetime step per 30 Hz update, 20 steps would last about two thirds of a second.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) relocates the vehicle particle array and updates its 19 associated constants. The larger pool holds 4,096 entries.

## Streaks

The `streaky` setting is at `Definition+0x64`.

`CarParticle::DrawViewport` at `0x41D760` sorts the particles for every view. Definitions with a streak setting other than zero go to `0x41E3B0`. All others go to `0x41DD60`, which draws camera-facing squares, grouped by texture. For these, `Particle+0x24` is half the side length and `+0x30` is the rotation in full turns.

The function at `0x41E3B0` draws a streak as a triangle. Its tip lies at the particle's previous position. Its base extends by the current particle size on either side of the new position.

### Cost

The two drawing functions were run outside the game on a current PC, with the calls to the graphics card left out.

| Work | Time |
|---|---:|
| 1,000 camera-facing squares | 0.14 ms |
| 3,000 streaks | 0.41 ms |
| One search for a free place behind 3,000 used ones | 0.002 ms |

`CarParticle::Spawn` searches the array from the beginning every time. Even so, particles are cheap compared with the 3 to 14 ms of a whole picture.

The renderer stores the previous position relative to the camera separately for each view at `Particle+0x58` and `Particle+0x64`.

The corresponding history flags are at `+0x70` and `+0x71`.

`CameraSystem::InvalidateViewportState` at `0x41D430` clears these flags.

### Camera coordinates

The camera basis comes from `0x40C630`.

The forward direction points from the eye to the target. The right direction is the cross product of up and forward. The corrected up direction is the cross product of forward and right.

The underlying vector helpers include `0x600C1E` for the cross product and `0x5FEF40` for normalisation.

The renderer negates Z. Its depth convention uses the negative forward component, so positive depth can represent a point behind the camera.

As particle movement advances at 30 Hz, the normal streak generally covers no more than one movement step. This helps explain the short, angular appearance of sparks.

**Tested in the game.** The [rain implementation](https://github.com/lucylicious23/HP2Menu) calculates its own streak starting positions. A comparison against 300 camera-relative positions stored by the game matched all 300 samples.

## Screen droplets

The engine has a second particle layer for screen-space splatters.

| Address | Purpose |
|---|---|
| `0x41D760` | `CarParticle::DrawViewport` |
| `0x41D390` | Age screen splatters |
| `0x41D470` | `CarParticle::DrawScreenEffects` |

### Why the original effects produce no splatters

`CarParticle::LoadDefinitions` reads the splatter properties only when `splatterArt` names an entry in the art table at `0x6E1E08`.

A successful lookup supplies the texture at `+0x90` and material at `+0x7C`.

The loader then processes:

- `numSplatters`
- `splatterLife`
- `splatterMaxSize`
- `splatterVariance`
- `splatterARGB`
- `splatterRandom`
- `splatterMaxPerPlayer`

No examined original vehicle effect supplies `splatterArt`.

The spark definition contains values for two splatters, a lifetime of 15, a maximum size of 0.20, zero size variation and a probability value of 0.8. Without the art selection, the loader skips the block.

The water emitter was also observed with a splatter count and material of zero.

The screen drawing and ageing methods remain operational. The normal viewport calls the drawing method even though the original definitions never enable these effects.

### Trigger conditions

The splatter creation path belongs to the branch where the ordinary particle has not been drawn.

A streak with valid position history can continue drawing while its previous depth remains below one. This can prevent it from entering the splatter branch.

Otherwise, the recovered checks include:

- Depth greater than zero and below two, immediately behind the camera.
- Absolute projected horizontal and vertical coordinates below one.
- The relevant graphics setting at `L+0x0D`.
- Available per-emitter allowance for IDs 1–19.
- The random chance at `Definition+0x8C`.

The resulting screen effect has its own lifetime. Its ageing code still reads the original definition, including `+0x78`.

The definition must therefore remain valid until all its screen effects have expired.

## Weather

The original `Tr.ini` weather controller has no confirmed active PC implementation.

[HP2Menu](https://github.com/lucylicious23/HP2Menu) combines the working particle, lighting, fog, ground and camera systems to create weather.

### Rain

The additional rain definition uses ID `0x40` and an existing texture named `0003`.

It uses streaks, a short lifetime, constant colour, no independent acceleration and no internal growth.

The definition remains in the mod's own memory because a level unload clears the original definition table. Existing screen droplets can still hold references to their definition.

The rain volume surrounds the rendered camera and extends approximately 55% forwards.

The first implementation allowed up to 300 drops within the original 450-entry pool. The expanded pool supports up to 1,500 drops.

The placement logic queries the ground and uses acoustic zone 4 to recognise many covered areas.

Additional particles can enter the native splatter region behind the eye, producing droplets on the lens.

### Snow

The game contains no snow textures. None of the 5,566 examined resource files holds one.

What does exist is the snow surface, the `emitter_snow` record and the weather option with the value *Snowing*. See [rain tyres and snow](15-cut-content.md#rain-tyres-and-snow).

HP2Menu combines these parts:

- Flakes are vehicle particles of the square type, placed like the rain. Fast passing flakes become short streaks.
- The [loaded track textures](10-tracks-and-streaming.md#track-textures-in-memory) turn white step by step and thaw again.
- The [baked track light](10-tracks-and-streaming.md#baked-light) loses its colour and its sunny patches, and the painted shadows fade. Without this step it would tint the white textures.
- The tyres lose a fixed share of their grip at every speed, 20% by default. See [less grip in rain and snow](05-driving-physics.md#less-grip-in-rain-and-snow).
- The wheels emit `emitter_snow`.

**Tested in the game.** All parts work together. A grip loss of 30% was too much in the test.

### Time of day and storms

The time-of-day implementation changes fog, ambient light, sun direction, vehicle lighting and the [baked track light](10-tracks-and-streaming.md#baked-light). Without the last one, the tracks stay sunny at night.

A complete day can take between one and 120 minutes of game time. The sun moves from east to west. A moon provides the night direction. Headlights can switch automatically.

Storms use darker lighting, grey sky and dense fog. Lightning changes the vehicle light and fog brightness, sometimes with a second flash.

### Wet roads

The spray comes from the existing `WetPaved` surface, see [wet asphalt](05-driving-physics.md#wet-asphalt). The lower grip does not use the surface table, see [less grip in rain and snow](05-driving-physics.md#less-grip-in-rain-and-snow).

**Tested in the game.** Time of day with matching track light, thunderstorms, lightning, rain, tunnel suppression, lens droplets, road spray, reduced grip in corners and under braking and the larger particle pool work.

An original automatic weather controller, water film or weather-driven tyre selection has not been established.

**Partly tested.** Replay playback applies the recorded wet grip, but a replay with rain still stopped early. The cause remains open.

**Not confirmed.** Rain audio constructed from track water loops remains untested. See [environmental sound points](12-audio-and-music.md#environmental-sound-points).

## World particles

World effects belong to `ParticleSystem` at `[G+0x40]`.

Their quality settings start at `L+0x18`. The global pointer at `0x703040` refers to this area.

| Offset in `L` | Meaning |
|---|---|
| `+0x18` | Emission interval |
| `+0x1C` | Lifetime factor |
| `+0x20` | Size factor |
| `+0x24` | Start of distance fade |
| `+0x28` | End of distance fade |
| `+0x2C` | Squared distance |
| `+0x30` | Second squared distance |
| `+0x34` | Derived interpolation factor |

`WorldParticleLOD::Load` at `0x4A3920` initialises these values.

Section effects include waterfalls, spray, fire, lava and geysers.

`ParticleManager::Update` at `0x4A3C00` contains a path affected by `-noparticles`.

**Tested in the game.** The [world particle controls](https://github.com/lucylicious23/HP2Menu) change density, lifetime, size and range.

**Partly tested.** Victory fireworks made from existing particle effects trigger correctly. Their appearance still needs work.

## Skid marks

The skid subsystem is `[G+0x74]`.

| Field | Meaning |
|---|---|
| `SkidSystem+0x04` | Newest node |
| `SkidSystem+0x08` | Oldest node |
| `SkidNode+0x48` | Mark completed |
| `SkidNode+0x4C` | Older node |
| `SkidNode+0x50` | Newer node |

An active wheel's skid information is at `C+0x8C0+wheelIndex×0x128`.

| Address | Function |
|---|---|
| `0x4183E0` | `Car::UpdateWheelSkid` |
| `0x4CE340` | `SkidNode::Finish` |
| `0x4CE820` | `SkidSystem::Draw` |
| `0x4CED50` | `SkidSystem::RemoveNode` |
| `0x4CDF50` | `SkidNode::Free` |

Preventing new marks, hiding existing marks and deleting marks are separate operations.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can control skid mark visibility and clear existing marks.

## Detail and visibility

The LOD object is `[G+0x8C]`.

| Offset | Meaning |
|---|---|
| `+0x04` | Sun sprite setting |
| `+0x05` | Detailed shadow path |
| `+0x06` | General vehicle shadows |
| `+0x07` | Create skid marks |
| `+0x0C` | Draw skid marks |
| `+0x0D` | Vehicle particle creation |
| `+0x0E` | Additional vehicle particle creation path |
| `+0x14` | Draw vehicle particles |
| `+0x18` | World particle settings |

### Vehicle detail

`VehicleRenderer::UpdateLOD` at `0x432500` is called from `0x42BED1`.

The recovered detail calculation is approximately `100−distanceInMetres`. The model stores a related value at `M+0xC34`.

A telephoto camera can fill the screen with a car 100 metres away. Its distance-based detail calculation still treats it as a distant car.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supplies a reduced distance to the existing calculation. It supports twice or four times the normal detail distance, maximum detail and additional compensation for zoom.

### Cost of drawing a car

The renderer computes the vertices of a car on the processor. The loop at `0x567C70` writes them straight into the locked vertex buffer, which is locked at `0x563210` and unlocked at `0x563710`.

For every vertex, the instruction at `0x567D01` (`mov ebx,[ebx]`) reads one value back from that buffer. The loop then writes the same value to the same place at `0x567DFA` and `0x567E05`. The result does not change.

A locked vertex buffer is usually write-combined memory. Writing to it is fast, but every read has to wait for the memory itself.

| Memory | Original loop | Without the read |
|---|---:|---:|
| Write-combined | 131 to 151 ns per vertex | 3.7 ns per vertex |
| Normal | 3.4 ns per vertex | 5.5 ns per vertex |

These times come from the game's own code, run outside the game on a current PC. All 96,000 bytes of the result were identical.

**Tested in the game.** In a race with several cars nearby and full car detail, 59 to 67% of the whole picture time was spent at this one instruction. The frame rate fell from about 298 to between 65 and 170 fps.

**Tested in the game.** Removing the read and the two writes takes seven bytes. Races that ran at about 300 fps before now reach 600 to 700 fps on the same PC.

After that, no single instruction stands out any more. The time for a picture grows evenly with the number of cars in view.

| Scene, full car detail | Frame rate | Share of the cars |
|---|---:|---:|
| 1 car within 150 metres | 961 fps | 12% |
| 6 cars, clear weather | 390 to 471 fps | 43 to 57% |
| 6 cars, thunderstorm drawn by a mod | 282 fps | 60% |

### Draw distance

The camera's far clip plane is at `Camera+0x38`.

Increasing it leaves the streaming window, vehicle visibility tests, object cells, LOD limits and loaded geometry unchanged.

**Tested in the game.** A fourfold increase produced no visible improvement in the free camera. The complete draw-distance feature remains partly tested.

### Invisible vehicles

`VehicleModel::IsVisible` at `0x42BA50` is called from `0x42B988`.

**Tested in the game.** Suppressing this visibility result hides the vehicle model, its shadow and its glows.

Physics, collisions, smoke and skid marks continue. These are separate systems with their own update and drawing paths.

## The small map

`HudMap` draws the track line first and then one kind of car after the other. Each kind is one call of `0x474250`, which goes through the list of drivers and draws an arrow for every match.

| Address | Purpose |
|---|---|
| `0x474370` | Draw the map |
| `0x474250` | Draw all markers of one kind |
| `0x474611` | The call for the police, kind 3 |
| `0x4741E0` | Filter: is this police car after one of the players? |
| `0x473D20` | Colour of a marker |
| `0x473E30` | Draw one arrow |

Only police cars pass through the filter, and it hides every one that is not after a player. Cars at a roadblock and cars that chase another racer are therefore never shown. The colour function has a dark blue, `0xFF00009F`, for police cars without a pursuit, which the filter makes unreachable in a race.

`0x473E30` reads only two things from the car: the body at `C+0x6E8` and its position at `+0x2A8` of the body. The size of the arrow is at `+0x14` of the style.

**Derived from the code.** The PlayStation 2 version shows all police cars in a pursuit, whoever they are after, and also roadblocks. Parked police cars are hidden there as well (`+0x874` of the car).

The map of the PlayStation 2 version is a flat sheet tilted by 59°, seen through a perspective with the eye 200 units in front of it (`0x1BD1F8`, `0x1BCC58`). It covers 0.44 of the track's size ahead of the player and 0.20 behind. That size is stored with every track, between 1,760 and 3,425 m. The view either stays fixed to the north or turns with the player.

## Interface pictures

The class at `0x469070` turns a picture of `GUIart.viv` into a texture. It accepts only widths and heights that are powers of two (`0x53B7C0`) and otherwise writes "Bad shape width" and draws nothing.

One picture of the game breaks this rule. The dashboard of the Mustang SVT Cobra R with km/h (`h_dash_cobrar.lyr.pcd.fsh`, shape `dkmh`) is 257 pixels wide; all other dashboards and its own mph version have 256. In the front view the dials of this car are therefore missing, and only the needles and digits are left. Dropping the last column repairs it.

**Derived from the code and the file. Seen in the game.**

[Handbook](README.md) · [Previous: Tracks and streaming](10-tracks-and-streaming.md) · [Next: Audio and music](12-audio-and-music.md)
