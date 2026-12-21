# 6. Input and driver control

## Contents

- [DirectInput](#directinput)
- [The driving command](#the-driving-command)
- [Command bits](#command-bits)
- [Input processing](#input-processing)
- [Input filtering](#input-filtering)
- [Human drivers](#human-drivers)
- [Autopilot](#autopilot)
- [XInput and menu navigation](#xinput-and-menu-navigation)

## DirectInput

The original game uses DirectInput for keyboards, joysticks and controllers.

| Address | Meaning |
|---|---|
| `0x8543E8` | `g_keyboardDevice` |
| `0x851CE0` | `g_joystickTable` |
| `0x853E60` | `g_joystickCount` |
| `0x530740` | Joystick processing and initialisation |

Each joystick record occupies `0x10C` bytes.

The configuration files are `Controllers\defaults.ini` and `Controllers\definitions.ini`.

The default configuration treats the keyboard as a device within the same general input system. For example, the right and left keys map to `InputRight` and `InputLeft`, and the up key maps to `InputGas`.

The game builds most of its device list at startup. Modern controllers, particularly some Bluetooth devices, can be incompletely recognised.

## The driving command

The game reduces driving input to eight bytes.

| Offset | Type | Range | Purpose |
|---|---|---|---|
| `+0x00` | `uint32_t` | Bitmask | Buttons and input modes |
| `+0x04` | `int8_t` | −127 to 127 | Steering |
| `+0x05` | `uint8_t` | 0–255 | Throttle |
| `+0x06` | `uint8_t` | 0–255 | Brake |
| `+0x07` | `uint8_t` | Usually zero | Additional command byte |

This `DriveCommand` connects the device input, AI controller, vehicle input dispatcher and replay recorder.

## Command bits

| Mask | Function |
|---|---|
| `0x00000001` | Also used as a streaming flag in replay records |
| `0x00000002` | Handbrake |
| `0x00000004` | Change camera |
| `0x00000008` | Shift up |
| `0x00000010` | Shift down |
| `0x00000020` | Reset vehicle |
| `0x00000040` | Look back |
| `0x00000080` | Look left |
| `0x00000100` | Look right |
| `0x00000200` | Horn or police target selection |
| `0x00000400` | Request backup |
| `0x00000800` | Request a roadblock |
| `0x00001000` | Request a helicopter |
| `0x00002000` | Throttle input mode |
| `0x00004000` | Brake input mode |
| `0x00008000` | Steering input mode |
| `0x00010000`–`0x00800000` | Direct gear selection |

The normal brake uses the separate byte at `+0x06`. The `0x02` bit operates the handbrake.

### Input mode flags

The decoder at `0x52EB20` passes the three mode bits to input events.

The throttle processing at `0x4286F0` shows that a clear `C+0x638` can select gradual filtering for a local car. A set field can allow direct input.

The XInput implementation clears these flags for its injected axes.

**Not confirmed.** The full semantics of all three flags remain unresolved. Calling them universally analogue or digital would oversimplify their behaviour.

## Input processing

| Stage | Function or address | Purpose |
|---:|---|---|
| 1 | `InputManager::BuildCommand`, `0x52E150` | Build a command from devices |
| 2 | `InputManager::ReadDrivingInput`, `0x52E800` | Read the driving command |
| 3 | `AIPlayer::ReadOrReplayControls`, `0x4A76D0` | Select live or recorded input |
| 4 | `Replay::RecordDrivingCommand`, `0x532F30` | Record live input |
| 5 | `VehicleInput::Dispatch`, `0x52D160` | Dispatch the command |
| 6 | `InputManager::DecodeDrivingCommand`, `0x52EB20` | Convert command bits to events |
| 7 | `Class_00664ecc::vf01`, `0x52D1B0` | Receive input events |
| 8 | `Car::ProcessDrivingInputs`, `0x4286F0` | Apply filtering and drivetrain controls |

### Decoded events

| Event ID | Action |
|---:|---|
| 0 | Throttle |
| 1 | Brake |
| 2 | Steering |
| 3 | Camera change |
| 4 | Handbrake |
| 5 | Reset |
| 6 | Shift up |
| 7 | Shift down |
| 8 | Look back |
| 9 | Look left |
| 10 | Look right |
| 11 | Horn |
| 12 | Backup |
| 13 | Roadblock |
| 14 | Helicopter |
| 15–22 | Direct gear selection |

The recorder receives the command before the vehicle's normal input processing. The replay must reproduce the same command sequence and the same filter state.

## Input filtering

### Throttle

`C+0x628` holds the requested throttle and `C+0x62F` holds the processed value.

In the gradual filter path, a large positive difference can increase the processed value by up to 16 per update. Releasing the throttle can reduce it by up to 32.

This gives a digital key a gradual effect even when the requested value changes immediately.

### Steering

The steering byte is normalised by dividing by 127.

Three fields represent distinct stages.

| Offset | Meaning |
|---|---|
| `C+0x640` | Requested steering |
| `C+0x644` | Smoothed steering |
| `C+0x1F38` | Speed-sensitive steering command |

The loader divides the steering ramp settings by 128.

| Setting | Example INI value | Runtime value |
|---|---:|---:|
| `TurninRamp` | 12 | 0.09375 |
| `TurnoutRamp` | 24 | 0.1875 |

`Car::CalculateSpeedSensitiveSteering` at `0x4289A0` further accounts for vehicle speed, the damping threshold and range, the damping limit, current wheel and yaw movement and a non-linear input response.

These stages help explain why keyboard steering can feel delayed.

## Human drivers

The human racer uses an `AIPlayer` entity. Its vtable is `g_vftable_AIPlayer` at `0x663730`.

The common vehicle controller at `0x4A5000` creates an eight-byte driving command and calls the appropriate virtual driver method.

| Driver class | Source of control |
|---|---|
| `AIPlayer` | Input device or replay |
| `AIRacer` | Racing AI |
| `AICop` | Police AI |
| `Perp` | Fugitive AI |
| `TrafficCar` | Traffic behaviour |

This arrangement allows a replacement input source to retain the ordinary player entity and its relationships with the race, HUD, camera, police and replay system.

## Autopilot

The [HP2Menu autopilot](https://github.com/lucylicious23/HP2Menu) generates a normal driving command for the human driver.

| Address | Purpose |
|---|---|
| `0x6637D0` | `AIPlayer` virtual control entry |
| `0x4C14C0` | `AIPlayer::vf40` |
| `0x4A7731` | Live input call |
| `0x52E800` | Read driving input |
| `0x4BE990` | Sample the road ahead |
| `0x4A54D0` | Native steering |
| `0x4A67C0` | Native obstacle avoidance |
| `0x4A5790` | Recover orientation |

An `AIRacer` has additional state for skill, attitude, racing strategy, target speed and recovery. Its methods expect a different object layout from `AIPlayer`.

Using the shared road and steering functions avoids interpreting player fields as opponent-specific state.

### Corner prediction

The autopilot uses several measurements and tuning values.

| Parameter | Approximate value |
|---|---:|
| Road sampling interval | 12.5 m |
| Maximum look-ahead distance | 330 m |
| Sporty lateral acceleration | 10 m/s² |
| Planned braking acceleration | 9 m/s² |

It estimates curvature over a wider range of road headings.

The original AI points are often about 17 metres apart. An earlier lateral acceleration setting of approximately 6.5 m/s² gave conservative corner speeds and early braking.

**Tested in the game.** The autopilot can drive while the player uses a free camera. Speed, style, evasion and sprint-end behaviour can be adjusted.

Using the recorded reset command also allows autopilot recovery events to survive [replay playback](13-replay-system.md#autopilot-and-controller-replays).

## XInput and menu navigation

### Driving

[HP2Menu](https://github.com/lucylicious23/HP2Menu) adds XInput support for Xbox-compatible controllers.

The triggers supply values from 0 to 255. Stick processing removes the configured dead zone, normalises the remaining movement and applies an adjustable power curve. It then converts the result to the native signed steering byte.

### Front end

The GUI has its own navigation and focus system.

| Address | Purpose |
|---|---|
| `0x84BC0C` | Focused widget handle |
| `0x84BC08` | Handle manager |
| `0x5BCAA0` | Resolve a widget handle |
| `0x5925F0` | `GWidget::SendEvent` |
| `0x58F4E0` | `GWidget::FindChild` |
| `0x5A4AB0` | Button keyboard processing |

**Tested in the game.** Driving, controller hot-plugging, the game's menus, Back and Continue actions, adjustable dead zones and the mod menu itself work with XInput.

**Not confirmed.** Re-enumerating arbitrary older DirectInput devices during play remains open. Replays recorded using a controller can still stop near the start.

[Handbook](README.md) · [Previous: Driving physics](05-driving-physics.md) · [Next: AI and traffic](07-ai-and-traffic.md)
