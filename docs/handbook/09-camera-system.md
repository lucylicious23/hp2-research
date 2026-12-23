# 9. Camera system

## Contents

- [Camera directors](#camera-directors)
- [Camera controllers](#camera-controllers)
- [Camera settings](#camera-settings)
- [The camera block](#the-camera-block)
- [Camera tracking and streaming](#camera-tracking-and-streaming)
- [The jump camera](#the-jump-camera)
- [The crash camera](#the-crash-camera)
- [Camera collision](#camera-collision)
- [Cinema camera](#cinema-camera)
- [The HUD and letterbox](#the-hud-and-letterbox)

## Camera directors

`CameraSystem::CreateDirectors` at `0x4119C0` can create two directors of `0x1D8` bytes each.

`g_cameraDirectors` at `0x6D1E2C` contains the two pointers.

A `CameraDirector` owns a collection of controllers, selects the active controller and connects it to a target vehicle and viewport.

| Offset in `D` | Meaning |
|---|---|
| `+0x004` | Controller list |
| `+0x008` | Controller count |
| `+0x014` | Prepared rendering position data |
| `+0x0A0` | Special camera delay |
| `+0x0A4` | Look-back state |
| `+0x0A8` | Jump camera mode |
| `+0x0AC` | Jump camera active |
| `+0x0AD` | Jump trigger state |
| `+0x0B0` | Saved time scale |
| `+0x0B4` | Jump camera timer |
| `+0x0B8` | Jump threshold |
| `+0x0BC` | Minimum hold time |
| `+0x0C0` | Maximum hold time |
| `+0x120` | Tracked position |
| `+0x12C` | Tracked car |
| `+0x130` | Viewport index |
| `+0x138` | Camera ID stack |
| `+0x164` | Current stack index |

`CameraDirector::SetTarget` at `0x40D1B0` selects a specific car. A null target allows the engine to return to the vehicle assigned to the viewport.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can spectate an active vehicle through this system.

## Camera controllers

| ID | Construction address | Camera |
|---:|---|---|
| 0 | `0x40E970` | Low chase |
| 1 | `0x40F360` | High chase |
| 2 | `0x40FD50` | Bird's-eye view |
| 3 | `0x410520` | Bumper |
| 4 | `0x410F50` | Fixed jump or roadside camera |
| 6 | `0x411510` | Actor-controlled cinematic camera |
| 8 | `0x410B80` | Orbit camera for pause and results |
| 9 | `0x410CE0` | [Crash camera](#the-crash-camera), one turn around the car |
| 10 | `0x4112D0` | Front-end camera |
| 11 | `0x410A50` | Network-related camera |

IDs 5 and 7 appear in special handling. Their availability as ordinary working controller instances remains unconfirmed.

### Controller stack

| Address | Function |
|---|---|
| `0x40C250` | `CameraDirector::FindControllerById` |
| `0x40C300` | `CameraDirector::ActivateController` |
| `0x40C3D0` | `CameraDirector::DeactivateController` |
| `0x40D4C0` | `CameraDirector::PushController` |
| `0x40D530` | `CameraDirector::PopController` |
| `0x40D590` | `CameraDirector::GetActiveControllerId` |
| `0x40D690` | `CameraDirector::CycleDrivingCamera` |

A special camera can temporarily take over by pushing its controller onto the stack. Removing it restores the previous controller.

## Camera settings

`CameraDirector::LoadMasterCameraSettings` at `0x40E730` reads camera parameters from `Cars\Cameras.ini`.

| Setting | Low | High | Bird's-eye |
|---|---:|---:|---:|
| `ArmLength` | 4.79 | 5.77 | 14.00 |
| `ArmHeight` | 1.245 | 1.215 | 3.75 |
| `YawBackTension` | 1.5 | 1.5 | 1.5 |
| `YawOutTension` | 15 | 15 | 10 |
| `PitchBackTension` | 1.5 | 1.5 | 1.5 |
| `PitchOutTension` | 15 | 15 | 10 |
| `FOV` | 77° | 77° | 55° |
| `RotationTension` | 0.71 | 0.71 | 4.00 |

The bumper camera uses a 90° field of view.

The arm settings determine the camera's basic position. The tension settings allow it to respond differently when moving away from and returning to its normal orientation.

## The camera block

The relevant controllers contain a camera block at `controller+0x04`.

The following offsets are relative to that block.

| Offset | Type | Meaning |
|---|---|---|
| `+0x04` | `float[3]` | Eye position |
| `+0x10` | `float[3]` | Look-at target |
| `+0x1C` | `float` | Field of view in degrees |
| `+0x30` | `float` | Aspect ratio |
| `+0x34` | `float` | Near clip plane |
| `+0x38` | `float` | Far clip plane |
| `+0x3C` | `float[3]` | Up vector |

The normalised direction from the eye to the target supplies the forward vector.

### Rendering path

`Race::RenderFrame` at `0x4D7710` prepares a viewport through `CameraDirector::ApplyToViewport` at `0x40D620`.

It finds the active controller, calls `Camera::BuildView` at `0x40C750` through the call site `0x40D644`, then builds the projection through `EAGL::BuildProjection` at `0x54FD80`.

**Tested in the game.** The [free camera](https://github.com/lucylicious23/HP2Menu) changes the camera block immediately before view construction. It supports movement speed, FOV, roll, near clipping, photo mode, saved positions, car-mounted shots and keyframe paths.

## Camera tracking and streaming

The tracked position at `D+0x120` is separate from the camera eye used to draw the scene.

`CameraDirector::RefreshTrackedPosition` at `0x40CD00` updates the tracked position from the associated target.

In normal driving, track streaming follows this tracked position and vehicle movement.

A free camera can change the rendered eye without changing the tracked vehicle. Moving the eye far away can therefore reveal the end of the currently loaded world.

**Tested in the game.** This behaviour is visible when flying away from the car with the free camera.

See [track streaming](10-tracks-and-streaming.md#the-streaming-window).

## The jump camera

The native jump camera uses controller 4.

| Address | Function |
|---|---|
| `0x40DD30` | `CameraDirector::CanStartJumpCamera` |
| `0x40DEB0` | `CameraDirector::UpdateJumpCamera` |

The trigger checks several conditions.

- No jump camera is already active.
- The active driving camera is one of IDs 0–3.
- The player vehicle and driver entity are valid.
- Jump cameras are enabled.
- There is only one local player.
- The game is offline.
- The car has spent enough time without ground contact.
- Temporary collision suspension is inactive.
- Speed and orientation are suitable.

One relevant speed threshold is 22.3515 m/s, or approximately 80.47 km/h.

### Jump settings

| Setting | Value |
|---|---:|
| `JumpThreshold` | 15 |
| `JumpMinimumHold` | 0.75 |
| `JumpMaximumHold` | 5.0 |

| Group | Time scale | FOV | Height parameter | Lead parameter |
|---:|---:|---:|---:|---:|
| 1 | 0.365 | 35° | −20 | 25 |
| 2 | 0.365 | 40° | −20 | 0 |
| 3 | 0.365 | 40° | 0 | 0 |

The lead parameter is loaded and copied. Its complete use in placement remains unconfirmed.

### Finding a roadside position

The native placement logic starts with a look-ahead distance of approximately half a second of vehicle travel.

`PathCursor::SampleAhead` at `0x4BE990` returns the road centre, tangent, boundaries and preferred line.

The camera chooses a road edge according to the vehicle's lateral position. It converts the resulting point into world coordinates by reversing the Z sign.

A copy of the ground cache projects the position onto the road.

The lower four bits of `GroundFace+0x3B` must match between the original and proposed surfaces. This helps reject a camera position on an unsuitable road level, particularly at bridges and crossings.

The final height is approximately the greater of the ground height plus two units and the body's height plus the shot height parameter.

A `look_at_point` behaviour follows the current body position. `CameraLookAtPoint::Update` at `0x408C70` copies this target into the camera block.

The camera remains beside the road and turns to follow the passing car.

## The crash camera

Controller 9 makes one turn around the car while the world stands still. Its settings are in the `[matrix]` section of `Cars\Cameras.ini`.

| Setting | Meaning |
|---|---|
| `MatrixSpeed` | Part of a full turn per camera update, 0.01 in the shipped file |
| `MatrixFOV` | Field of view in degrees |
| `MatrixArmVectorX`, `Y`, `Z` | Distance and height of the camera |

Three events ask for it. All of them concern the player's own car.

| Function | Event |
|---|---|
| `0x4C16B0` | Hits a police car of a roadblock at more than 8.94 m/s (20 mph) |
| `0x4C14C0` | Drives over a spike strip |
| `0x4B4EE0`, through `0x4C1870` | Is hit by a barrel from the helicopter |

The byte at `+0x258` of the player's racer is set by the first event and cleared only when the race is set up (`0x4C14A0`). The camera therefore appears once in a race at most.

`0x40E470` accepts the request if option `0x2A` is on, there is one local player, the game is offline and the car has ground contact. The option is stored at `GameRules+0x970` and is on by default. The director starts the camera four updates later (`+0xA0`).

Switching the controller on calls `Sim::Pause` and `Audio::Pause`, switching it off calls `Sim::Resume`. `0x40A6D0` moves the camera from −0.25 to 0.75 turns, adding `MatrixSpeed` each time, and then removes the controller. The length depends on the number of updates and not on a clock.

The camera has a [sound of its own](12-audio-and-music.md#sounds-of-the-special-cameras).

The PlayStation 2 version has the same camera. It lasts three seconds there and can return after five (`0x161098`, `0x177C88`).

**Derived from the code.**

## Camera collision

The native camera collision function is at `0x40B410`.

It uses `CollisionWorld::TraceSegment` at `0x43F000` to test the space between the target and the desired camera position. A suitable obstruction can bring the eye closer to the vehicle.

The visible world and collision world differ. A rock overhang, tunnel ceiling or decorative object can be visible without supplying a suitable collision surface for this test.

## Cinema camera

The [HP2Menu cinema camera](https://github.com/lucylicious23/HP2Menu) builds on the road sampler, jump camera, ground projection, segment tracing and ordinary camera matrix.

Its camera selection combines fixed roadside shots, chase views, parallel tracking, crane movements and moving shots along the road.

It can cut between shots, apply handheld movement and zoom, and focus on nearby police or opponents.

The implementation has seven shot types. The scenery cutaway is disabled by default.

### Tunnels and rock

The camera can examine points 12, 30 and 55 metres ahead and use acoustic information from the road mesh.

| Acoustic zone | Camera interpretation |
|---:|---|
| 0 | Usually open |
| 3 | Rock, canyon or tunnel approach |
| 4 | Covered area or tunnel |
| 6 | Often a bridge |

**Partly tested.** The cinema camera works, but it can still enter rocks and tunnel ceilings that lack suitable collision geometry.

**Tested in the game.** A view from the actual police helicopter works. The camera takes its position from the [body of the helicopter](08-police-and-pursuits.md#helicopter-layout).

**Not confirmed.** User-defined camera positions per track remain untested.

## The HUD and letterbox

The HUD is a regular GUI widget. The game searches for names including `<HUD>`, `<HUD2PH>` and `<HUD2PV>`.

| Widget offset | Meaning |
|---|---|
| `+0x0C` | Child handles |
| `+0x10` | Child count |
| `+0x38` | Parent widget |
| `+0x3C` | Style and visibility flags |
| `+0x4C` | Widget name |

`GWidget::DrawTree` at `0x591350` skips a widget and its children when the hidden flag `0x02` is set.

`GWidget::SetVisible` at `0x592FE0` changes visibility.

The original letterbox widget is named `<LETTERBOX>` and belongs to `HP2LetterBox`.

A separate `<DEBUG_HUD>` widget belongs to `HP2DebugHud`.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can hide the HUD, enable the original letterbox bars and take PNG screenshots with or without the mod menu.

[Handbook](README.md) · [Previous: Police and pursuits](08-police-and-pursuits.md) · [Next: Tracks and streaming](10-tracks-and-streaming.md)
