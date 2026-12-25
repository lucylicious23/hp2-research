# 5. Driving physics

## Contents

- [Rigid bodies and units](#rigid-bodies-and-units)
- [Physics updates](#physics-updates)
- [Vehicle specifications](#vehicle-specifications)
- [Derived values](#derived-values)
- [Engine](#engine)
- [Gearbox and drivetrain](#gearbox-and-drivetrain)
- [Wheels](#wheels)
- [Tyre templates](#tyre-templates)
- [Tyre forces](#tyre-forces)
- [Road surfaces](#road-surfaces)
- [Brakes and ABS](#brakes-and-abs)
- [Suspension](#suspension)
- [The suspension loader error](#the-suspension-loader-error)
- [Aerodynamics](#aerodynamics)
- [Gravity](#gravity)
- [Collisions](#collisions)
- [Punctures](#punctures)
- [Recovery and reset](#recovery-and-reset)
- [Comparison with the PlayStation 2 version](#comparison-with-the-playstation-2-version)

## Rigid bodies and units

The vehicle simulation includes four separate wheels, front and rear tyre specifications, engine torque curves, gear ratios, clutch state, load transfer, drag, downforce, suspension, ABS and collision impulses.

The rigid body is `[C+0x6E8]`.

| Address | Meaning |
|---|---|
| `0x6E2778` | `g_physicsBodyFreeFlags` |
| `0x6E27A0` | `g_physicsBodyPool` |

The pool contains 40 bodies of `0x2E0` bytes each.

| Offset in `B` | Meaning |
|---|---|
| `+0x005` | Body-dependent integration selection |
| `+0x008` | World linear velocity |
| `+0x014` | World angular velocity |
| `+0x028` | Kind of body, `0xD7` for a barrel |
| `+0x03C` | Break-away energy. While it is not 0 the body is held in place, until something with more kinetic energy hits it |
| `+0x048` | Derived or transposed rotation |
| `+0x070` | Vehicle orientation component |
| `+0x1D0` | Copied drag value |
| `+0x1EC` | Last position with ground below it |
| `+0x1FC` | `GroundCache` |
| `+0x208` | Ground normal |
| `+0x214` | Current ground face |
| `+0x248` | Acoustic zone |
| `+0x24A` | Surface material |
| `+0x250` | Speed-related state |
| `+0x254` | Contact or instability counter |
| `+0x2A8` | World position |
| `+0x2B4` | Rotation matrix |
| `+0x2D8` | Full body physics active |
| `+0x2D9` | Additional activation state |
| `+0x2DC` | Temporary collision suspension |

### Coordinates

World Y points upwards. The local vehicle axes are X for lateral movement, Y for vertical movement and Z for forward movement.

The inverse vehicle rotation converts world velocity into local velocity.

`C+0xC60` holds signed forward speed. Reverse movement produces negative values.

| Conversion | Factor |
|---|---:|
| m/s to km/h | 3.6 |
| m/s to mph | 2.23699 |

Some rotation calculations use turns. One turn per second equals 360° per second. A value of `0.5` represents 180° per second and `0.25` represents 90° per second.

`Math::SinTurns` and `Math::CosTurns` are at `0x5FF3D0` and `0x5FF3E0`.

**Tested in the game.** Vehicle rotation experiments through [HP2Menu](https://github.com/lucylicious23/HP2Menu) confirmed the importance of this unit.

The engine's angular velocity uses a different conversion. RPM equals angular velocity multiplied by `60/(2π)`.

## Physics updates

| Function | Address | Time step |
|---|---|---|
| `Body::IntegrateRotation` | `0x444440` | 1/30 s |
| `Body::IntegrateRotationB` | `0x444680` | 1/60 s |

The normal vehicle path uses the second integrator. Other body types can use the 30 Hz path.

`Physics::StepBodies` at `0x4D5340` runs on every simulation tick. The more expensive contact and collision work depends on the tick phase.

`Car::UpdateDynamics` at `0x424F70` performs much of the vehicle-specific work at 30 Hz.

The function published as `Car::Substep` at `0x427460` calculates steering for an individual wheel. It reads the owner, wheel index, steering flag, wheelbase, track width and steering command.

Its four calls correspond to the four wheels. They do not establish four complete physics time steps per vehicle update.

## Vehicle specifications

`Car::LoadSpec` at `0x415030` loads a specification embedded in the car. The call at `0x415081` supplies `C+0x1F4` as the specification object.

The specification occupies `0x428` bytes, from `C+0x1F4` through `C+0x61B`.

### Load functions

| Address | Function |
|---|---|
| `0x422BD0` | `CarSpec::OpenPhysicsIni` |
| `0x420020` | `CarSpec::LoadBasic` |
| `0x4218B0` | `CarSpec::LoadEngine` |
| `0x421120` | `CarSpec::LoadTransmission` |
| `0x422060` | `CarSpec::LoadBrakeRecord` |
| `0x4222C0` | `CarSpec::LoadTyreAttachment` |
| `0x422550` | `CarSpec::LoadTyreRecord` |

### Specification areas

| Offsets in `C` | Contents |
|---|---|
| `0x1F4`–`0x28F` | Body, aerodynamics, steering and suspension |
| `0x290`–`0x307` | Engine |
| `0x308`–`0x38F` | Transmission |
| `0x390`–`0x4A3` | Front tyres |
| `0x4A4`–`0x5B7` | Rear tyres |
| `0x5B8`–`0x5C7` | Front brakes |
| `0x5C8`–`0x5D7` | Rear brakes |
| `0x5D8`–`0x61B` | Horn and other vehicle data |

### Body and aerodynamic settings

| Offset | INI field | Purpose |
|---|---|---|
| `+0x1F4` | `AeroDragCoefficient` | Drag coefficient |
| `+0x1F8` | `AeroFrontDownforceCoefficient` | Front downforce |
| `+0x1FC` | `AeroRearDownforceCoefficient` | Rear downforce |
| `+0x200` | `BodyLiftCoefficient` | Body lift |
| `+0x204` | `UnderBodyDragCoefficient` | Underbody drag |
| `+0x208` | `Mass` | Vehicle mass |
| `+0x210` | `WheelBase` | Wheelbase |
| `+0x214` | `FrontTrackWidth` | Front track width |
| `+0x218` | `RearTrackWidth` | Rear track width |
| `+0x21C` | `VehicleHeight` | Vehicle height |
| `+0x220` | `HeightOfGravity` | Centre of gravity height |
| `+0x224` | `FrontGripBias` | Axle geometry and load distribution |
| `+0x228` | `BodyShape` | Body classification |
| `+0x230` | `FrontDriveRatio` | Front drive share |
| `+0x234` | `RearSlideFactor` | Rear sliding behaviour |
| `+0x238` | `driveWheels_0`–`driveWheels_3` | Driven wheels |
| `+0x23C` | `SpeedGovernor` | Speed limiter |
| `+0x240` | `AISpeedFactor` | AI speed factor |

### Steering and suspension settings

| Offset | INI field or intended use |
|---|---|
| `+0x24C` | `TurningCircleRadius` |
| `+0x250` | `TurninRamp` |
| `+0x254` | `TurnoutRamp` |
| `+0x258` | `BaseDampingVelocity` |
| `+0x25C` | `RangeDampingVelocity` |
| `+0x260` | `DampingLimit` |
| `+0x264` | `YawInertiaFactor` |
| `+0x268` | `FrontRollStiffness` |
| `+0x26C` | `RearRollStiffness` |
| `+0x270` | `AntiDive` |
| `+0x274` | `AntiSquat` |
| `+0x278` | `FrontAntiRoll` |
| `+0x27C` | `RearAntiRoll` |
| `+0x280` | Front damper |
| `+0x284` | Rear damper |
| `+0x288` | `TravelFront` |
| `+0x28C` | `TravelRear` |

The anti-dive, anti-squat and anti-roll entries describe the intended layout. The original loader writes the last two values into the wrong fields.

## Derived values

The loaded specification supplies the inputs to further calculations.

| Address | Function |
|---|---|
| `0x415570` | `Car::CalculatePrincipalInertia` |
| `0x415780` | `Car::CalculateShiftSpeed` |
| `0x415A30` | `Car::InitializeDerivedState` |
| `0x415D30` | `Car::RefreshDrivetrainConstants` |
| `0x419550` | `Car::CalculateGearSpeedConversions` |
| `0x419830` | `Car::CalculateBrakeBalance` |
| `0x419A40` | `Car::CalculateHandlingEstimate` |
| `0x419D70` | `Car::EstimateMaximumSpeed` |

Changing a specification field without updating its dependent values can produce an inconsistent car.

`Car::FinishInitialization` at `0x4154E0` performs a broader initialisation. It includes placement and wheel construction. Repeating the full process on a moving car can disturb its motion and geometry.

**Tested in the game.** The [HP2Menu physics editor](https://github.com/lucylicious23/HP2Menu) snapshots the original specification, applies factors to the recorded values and recalculates the relevant derived values. Its reset restores the original specification.

The tested presets are Default, Balanced, Extreme, Chaos, Drift and Tight.

## Engine

### Engine layout

| Offset | Meaning |
|---|---|
| `C+0x290` | `MinRPM` |
| `C+0x294` | `RedLine` |
| `C+0x298` | Four-byte engine audio identifier |
| `C+0x29C` | Torque curve, 25 entries |
| `C+0x300` | Flywheel inertia factor |
| `C+0x304` | RPM warning range |
| `C+0x004` | Current engine angular velocity |
| `C+0x01C` | Cached rev limit |

### Torque curve

`CarSpec::LoadEngine` at `0x4218B0` reads the curve. `EngineSpec::LookupTorque` at `0x41FDE0` interpolates between neighbouring samples.

Samples are 500 RPM apart.

| Index | RPM |
|---:|---:|
| 0 | 0 |
| 1 | 500 |
| 2 | 1,000 |
| 5 | 2,500 |
| 10 | 5,000 |
| 15 | 7,500 |
| 20 | 10,000 |
| 24 | 12,000 |

For example, a speed of 5,250 RPM lies halfway between entries 10 and 11.

The examined Ferrari F50 configuration has the following selected torque values.

| RPM | Torque value |
|---:|---:|
| 1,000 | 327.90 |
| 2,000 | 444.00 |
| 3,000 | 447.60 |
| 4,000 | 501.30 |
| 5,000 | 565.90 |
| 6,000 | 584.60 |
| 7,000 | 564.70 |
| 8,000 | 542.50 |
| 9,000 | 512.80 |
| 9,500 | 480.00 |

The loader can construct a declining curve after the last supplied torque value. The initial factor is approximately `0.8` and can depend on an already declining curve.

Trailing zero entries in a file therefore need not remain zero in memory.

### Rev limiter

`Car::InitializeRPMLimiter` at `0x42A2E0` caps the cached limit at 12,000 RPM.

The torque table also ends at 12,000 RPM. The first table access in `0x41FDE0` can precede a later range check. Raising a limiter arbitrarily would exceed assumptions elsewhere in the calculation.

**Tested in the game.** The [physics editor](https://github.com/lucylicious23/HP2Menu) changes torque, drive force, engine inertia and the rev limit up to 11,500 RPM.

## Gearbox and drivetrain

### Transmission layout

| Offset | Meaning |
|---|---|
| `+0x308` | Automatic transmission enabled |
| `+0x30C` | `NumberOfGears` |
| `+0x310` | `GearShiftDelay` |
| `+0x314` | Eight gear ratios |
| `+0x334` | Eight gear efficiencies |
| `+0x354` | Eight calculated shift points |
| `+0x374` | Rear final drive |
| `+0x378` | Front final drive |
| `+0x37C` | Output factor |
| `+0x384` | Torque converter ratio |
| `+0x388` | Maximum converter speed |
| `+0x38C` | Shift point coefficient |

### Gear numbering

The reverse and neutral positions occupy the first two entries.

| Internal gear | Meaning | Example F50 ratio |
|---:|---|---:|
| 0 | Reverse | 2.790 |
| 1 | Neutral | 0.000 |
| 2 | First | 2.790 |
| 3 | Second | 2.000 |
| 4 | Third | 1.590 |
| 5 | Fourth | 1.320 |
| 6 | Fifth | 1.110 |
| 7 | Sixth | 0.900 |

The F50's `NumberOfGears` is 8 and its `FinalGearRatio` is 3.70.

### Shift delay

`CarSpec::LoadTransmission` at `0x421120` adds 12 to the shift delay for manual transmission.

For a starting value of four, the 30 Hz shift path gives:

| Mode | Effective delay | Approximate duration |
|---|---:|---:|
| Automatic | 4 | 133 ms |
| Manual | 16 | 533 ms |

The automatic path also applies a factor of approximately `0.97` to gear efficiency.

The speed conversion depends on tyre circumference, the selected gear ratio and the final drive. A simplified conversion from road speed to RPM uses `60×finalDrive×gearRatio` divided by the driven tyre circumference.

### Driven wheels

| Field | Meaning |
|---|---|
| `C+0x230` | Front axle torque share |
| `C+0x238` | Wheel 0 driven |
| `C+0x239` | Wheel 1 driven |
| `C+0x23A` | Wheel 2 driven |
| `C+0x23B` | Wheel 3 driven |
| `C+0x374` | Rear final drive |
| `C+0x378` | Front final drive |

`Car::InitializeWheelPhysics` at `0x414A50` copies the drive flags into the wheel objects.

| Wheel | Axle | Runtime flag |
|---:|---|---|
| 0 | Front | `C+0x879` |
| 1 | Front | `C+0x9A1` |
| 2 | Rear | `C+0xAC9` |
| 3 | Rear | `C+0xBF1` |

A drive conversion must account for the wheel flags, torque distribution, final drive, wheel shares and inertia.

Changing `FrontDriveRatio` alone can leave a car with only its rear wheels enabled for drive.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supports front-, rear- and all-wheel drive, adjustable front share, final drive changes and instant shifting.

## Wheels

Four wheel objects are embedded in the car.

`Wheel = C+0x79C+wheelIndex×0x128`

Each occupies `0x128` bytes. `C+0x7E4` lies inside the first wheel.

| Wheel offset | Meaning |
|---|---|
| `+0x00` | Owner car |
| `+0x04` | Tyre specification |
| `+0x08` | Brake specification |
| `+0x0C` | Wheel index |
| `+0x10` | Steering angle state |
| `+0x14` | Slip angle |
| `+0x84` | Surface material |
| `+0x88` | First resulting friction value |
| `+0x8C` | Second resulting friction value |
| `+0xDC` | Steering enabled |
| `+0xDD` | Drive enabled |
| `+0xE4` | Side force of the current step |
| `+0xE8` | Wheel load |
| `+0x10C` | Current grip or scale factor |
| `+0x110` | Copied peak force factor |
| `+0x120` | Tyre class |

## Tyre templates

The game combines vehicle-specific tyre settings with force curves stored in the executable.

The front tyre record is at `C+0x390` and the rear record at `C+0x4A4`. Both occupy `0x114` bytes.

| Tyre offset | Meaning |
|---|---|
| `+0x14` | Rolling resistance factor |
| `+0x18` | Peak force parameter |
| `+0x24` | Force scale |
| `+0x28` | Slip angle scale |
| `+0x2C` | Aligning moment scale |
| `+0x38` | Lateral force curve |
| `+0xA0` | Aligning moment curve |
| `+0x10C` | Traction parameter |
| `+0x110` | Tyre class |

The template table, `g_tyreTemplates`, begins at `0x691890`. Each entry occupies `0xE8` bytes and contains a 28-byte name, a class and two arrays of 25 floats.

The loader adds an initial zero to each curve, producing two runtime arrays of 26 floats.

### All 13 templates

| `TypeCode` | Address | Name | Class | Peak force sample |
|---:|---|---|---:|---:|
| 0 | `0x691890` | Bias Ply | 0 | 3,385 |
| 1 | `0x691978` | Bias Belted | 1 | 8,000 |
| 2 | `0x691A60` | Radial | 2 | 4,200 |
| 3 | `0x691B48` | Performance | 3 | 4,210 |
| 4 | `0x691C30` | Stock Car | 4 | 7,800 |
| 5 | `0x691D18` | Bias Ply Rain | 0 | 3,724 |
| 6 | `0x691E00` | Bias Belted Rain | 1 | 4,039 |
| 7 | `0x691EE8` | Radial Rain | 2 | 4,200 |
| 8 | `0x691FD0` | Performance Rain | 3 | 5,182 |
| 9 | `0x6920B8` | Eagle GTS | 4 | 4,408 |
| 10 | `0x6921A0` | High Performance | 3 | 5,700 |
| 11 | `0x692288` | T7000 Radial | 2 | 4,200 |
| 12 | `0x692370` | MVD HP Radial Type II | 3 | 8,425 |

Several templates belong to the same class. The class stored at `+0x110` cannot uniquely identify the original `TypeCode`.

All 226 active `TypeCode` entries examined in the vehicle INIs selected type 10.

**Tested in the game.** The [physics editor](https://github.com/lucylicious23/HP2Menu) can select the other templates independently for each axle.

**Not confirmed.** No weather-dependent selection of the rain templates has been established.

## Tyre forces

| Address | Function |
|---|---|
| `0x427680` | `Wheel::CalculateSlipAngle` |
| `0x4277D0` | `Car::TyreGripScale` |
| `0x423F30` | `TyreSpec::CalculateLateralForce` |
| `0x424080` | `TyreSpec::CalculateAligningMoment` |

The wheel calculation uses local forward and lateral velocity, yaw rate, axle position, track width and wheel steering angle.

The force lookup uses the absolute slip angle multiplied by its scale and 180. The resulting curve coordinate is limited to 25.

The factor 180 belongs to the recovered calculation. Treating every internal angular quantity as radians would give misleading results.

### Load sensitivity

The normal load is divided by 4,000 and limited to the range 0–2.5. Calling the result `q`, the load scale is approximately:

`(1.24533−0.242574×q)×q+0.00726`

The game limits this result to 0–1.65.

This changes the relationship between wheel load and lateral force. Doubling a wheel's load need not double its usable cornering force.

**Tested in the game.** Grip, lateral force, slip angle and traction can be adjusted per axle.

## Road surfaces

`g_surfaceMaterials` at `0x6943A8` contains 23 records of `0x30` bytes.

`Surface::LookupFriction` at `0x43E400` falls back to entry zero for an invalid index.

The loader at `0x43E000` reads `tracks\RumbleValues.ini`. Its destination addresses identify the surface names and indices.

### Surface record

| Offset | Meaning |
|---|---|
| `+0x00` | Material identifier, also used for contact sparks |
| `+0x04` | First friction value |
| `+0x08` | Second friction value |
| `+0x0C` | Burnout rumble strength |
| `+0x10` | Normal rumble strength |
| `+0x14`–`+0x1C` | Unidentified integer and two floats |
| `+0x20` | Sliding particle emitter |
| `+0x24` | Speed-dependent particle emitter |
| `+0x28` | Minimum emission speed in m/s |
| `+0x2C` | Speed range to full emission intensity in m/s |

The two friction values correspond to the higher and lower friction states used by the tyre calculation.

### Material indices

A dash indicates a friction value that has not been recorded here.

| Index | Material | First friction | Second friction |
|---:|---|---:|---:|
| 0 | `NODRIVE` | 1.00 | 0.95 |
| 1 | `PAVED` | 1.00 | 0.95 |
| 2 | `GRAVEL` | 0.80 | 0.65 |
| 3 | `GRASS` | 0.70 | 0.50 |
| 4 | `LEAVES` | 1.00 | 0.95 |
| 5 | `DIRT` | 0.80 | 0.55 |
| 6 | `WATER` | 0.50 | 0.30 |
| 7 | `WOOD` | 0.95 | 0.85 |
| 8 | `ICE` | 0.10 | 0.08 |
| 9 | `SNOW` | 0.10 | 0.08 |
| 10 | `Cobble` | — | — |
| 11 | `Stairs` | — | — |
| 12 | `Slabs` | — | — |
| 13 | `RRTrack` | — | — |
| 14 | `WetPaved` | 0.50 | 0.30 |
| 15 | `Garbage` | — | — |
| 16 | `MetalGrating` | 0.90 | 0.80 |
| 17 | `GroovedPavement` | 0.90 | 0.60 |
| 18 | `Concrete` | — | — |
| 19 | `MetalPlate` | — | — |
| 20 | `OilSlick` | — | — |
| 21 | `CombedDirt` | 0.80 | 0.50 |
| 22 | `Tar` | 0.10 | 0.06 |

The per-wheel scale combines the peak force factor with a current wheel factor limited to approximately 0.95–1.05. It scales both friction values.

The normal non-player branch can substitute surface 1 for the detected material. This allows AI grip to differ from player grip on some surfaces.

**Not confirmed.** The frequency and practical extent of this substitution need controlled driving tests.

### Surface effects

`Car::UpdateWheelEffects` at `0x4171A0` reads the material of each wheel. Contact effects also use `0x416A40`.

Above the configured speed threshold, `Car::EmitSurfaceParticles` at `0x41F9B0` receives an intensity based on the excess speed divided by the configured range, capped at one.

For non-local vehicles, the emission path has a camera-distance limit of 150 metres.

Intensity scales launch velocity, growth and rotation. The definition's `+0x08` field controls the number of particles.

With the delay check enabled, emission depends on `tickDelay` and the simulation tick divided into groups of four.

### Wet asphalt

`WetPaved`, index 14, shares its two friction values with water. It uses emitter 7 for spray.

Emission begins at about 2.24 m/s, or 5 mph. Full intensity requires a further 13.4 m/s, or 30 mph.

Water and wet asphalt use spray. `DIRT` and `CombedDirt` use emitter 1 for dust. `LEAVES` uses emitter 9.

The wet asphalt material appears to receive little or no use in the examined tracks.

**Tested in the game.** [HP2Menu's weather system](https://github.com/lucylicious23/HP2Menu) borrows spray from material 14 for hard surfaces with a friction value of at least 0.85 and no existing spray.

### Less grip in rain and snow

Lower friction values in the surface table are the wrong tool for this. The friction value only sets the upper limit of the tyre force (`Wheel::LimitCombinedForce`, `0x427C50`). `TyreSpec::CalculateLateralForce` at `0x423F30` grows more slowly than the wheel load, and downforce adds load with speed. At speed the tyre rarely reaches the limit. With the values of the Ferrari 360, 8% less friction gives only 1 to 2% less cornering grip. Surfaces with much lower friction, such as ice at 0.10, are clearly felt because their limit lies below the tyre curve.

The limit has to follow what the tyre can do at its current load. `Car::UpdateGroundDynamics` at `0x426600` offers two places for this, right after the first call and right before the last.

| Order | Call | Function |
|---:|---|---|
| 1 | `0x42665C` | `Car::ApplyDownforce`, `0x424530`. Last change of the wheel loads |
| 2 | `0x42666A` | `Car::UpdateDrivetrain`, `0x4290C0` |
| 3 | `0x426674` | `Car::UpdateTyreForces`, `0x4279F0`. Side forces |
| 4 | `0x42667A` | `Car::ApplyWheelBrakes`, `0x424DB0` |

| Direction | Limit at wheel `+0x88` |
|---|---|
| Sideways | Share × peak of the force curve × force scale × load scale × wheel factor ÷ wheel load |
| Along the car | Dry limit × (1 − loss) |
| Braking in a corner | The rest of the ellipse between the two, after the side force at `+0xE4` |

In the calculation with the original formulas, a share of `1 − loss ÷ 0.6` gives the wanted loss of side force, for example 15% less at 0.15.

The two directions need separate limits. Along the car the tyre has no force curve, and the brakes work right up to the limit. With the sideways limit alone, the car also lost about half of its braking force.

**Tested in the game.** HP2Menu limits the tyres this way. By default they lose 15% in rain, 1.4 times as much in a storm and 20% on snow. AI cars get half of it, because they plan their corners for a dry road. In rain it is also half off the road. Cornering and braking both work.

## Brakes and ABS

The active brake records are at `C+0x5B8` for the front and `C+0x5C8` for the rear.

Each record occupies `0x10` bytes.

| Offset | Meaning |
|---|---|
| `+0x00` | State or type |
| `+0x04` | Brake material |
| `+0x08` | Disc diameter in metres |
| `+0x0C` | ABS setting |

`CarSpec::LoadBrakeRecord` at `0x422060` handles these records. `CarSpec::LoadBrakesLegacy` at `0x421CD0` belongs to a different loading path.

A `BrakeDiameter` of 356 becomes 0.356 metres.

| Material | Factor |
|---:|---:|
| 0 | 0.85 |
| 1 | 0.90 |
| 2 | 0.95 |
| Other | 1.00 |

`Car::CalculateBrakeInput` at `0x428660` applies a non-linear response. For a brake input `x` normalised to 0–1, the result is approximately `0.5×(1+x)×x`.

Half pedal travel therefore produces about 37.5% of the full response.

`BrakeSpec::CalculateTorque` at `0x424EF0` uses the brake properties. `Car::ApplyWheelBrakes` at `0x424DB0` distributes braking and `Wheel::ApplyBrakeTorque` at `0x424950` handles individual wheel braking and ABS.

Available longitudinal force depends on the remaining tyre force after lateral force has been accounted for. The approximate limit is the square root of the difference between squared available friction force and squared lateral force, with a lower limit of zero.

A stronger brake can reach this limit earlier. It cannot create more tyre grip.

**Tested in the game.** Brake force, ABS and handbrake changes work through the [physics editor](https://github.com/lucylicious23/HP2Menu).

## Suspension

The main vehicle dynamics update combines suspension orientation, ground contact, wheel load and body movement.

| Address | Function |
|---|---|
| `0x424F70` | `Car::UpdateDynamics` |
| `0x42A310` | `Car::UpdateSuspensionOrientation` |
| `0x425750` | `Car::UpdateWheelGroundContacts` |
| `0x425C30` | `Car::CalculateSupportedWheelLoads` |
| `0x426600` | `Car::UpdateGroundDynamics` |
| `0x426E60` | `Car::ApplyAccelerationLoadTransfer` |
| `0x4271A0` | `Car::ApplySprungLoadTransfer` |
| `0x4280D0` | `Car::CalculateAngularAcceleration` |
| `0x42A6E0` | `Car::ResolveSupportPlane` |
| `0x42A850` | `Car::ResolveSuspensionContact` |

The longitudinal load transfer calculation uses forward acceleration, centre of gravity height, wheelbase and mass.

An approximate per-wheel change is:

`−acceleration×(centreHeight×0.9090909/wheelbase)×mass×0.5`

The `Damper` key initialises separate runtime fields at `C+0x280` and `C+0x284`.

The pitch and roll stiffness calculations also produce cached values at `C+0x154` and `C+0x158`.

**Tested in the game.** Suspension settings, dampers, roll stiffness, centre of gravity, yaw inertia and steering adjustments work through [HP2Menu](https://github.com/lucylicious23/HP2Menu).

## The suspension loader error

The PC vehicle loader contains an error that affects four suspension settings.

- `AntiDive` reduces forward pitch under braking.
- `AntiSquat` reduces rear suspension movement under acceleration.
- `FrontAntiRoll` reduces part of the front roll moment.
- `RearAntiRoll` reduces part of the rear roll moment.

### The incorrect assignments

`CarSpec::LoadBasic` at `0x420020` reads all four settings.

| Write address | Setting | Actual destination | Intended destination |
|---|---|---|---|
| `0x420FBB` | `AntiDive` | `C+0x270` | `C+0x270` |
| `0x420FF2` | `AntiSquat` | `C+0x274` | `C+0x274` |
| `0x421015` | `FrontAntiRoll` | `C+0x270` | `C+0x278` |
| `0x421030` | `RearAntiRoll` | `C+0x274` | `C+0x27C` |

The last two writes overwrite the first two. `CarSpec::CarSpec` at `0x41FE80` initially sets the intended anti-roll fields to zero, where they remain.

The incorrect destination offsets are encoded at `0x421017` and `0x421032`. The intended low offset values are `0x78` and `0x7C` in place of `0x70` and `0x74`.

### Evidence from the physics calculations

`Car::UpdateSuspensionOrientation` uses the first two fields.

| Read address | Field | Use |
|---|---|---|
| `0x42A33E` | `C+0x274` | Acceleration |
| `0x42A359` | `C+0x270` | Braking |

During acceleration, the pitch multiplier is one minus anti-squat. During braking, it is one minus anti-dive.

The game limits the multiplier to 0–1 and stores it at `C+0x1C4`.

`Car::CalculateAngularAcceleration` uses the other two fields.

| Read address | Field | Use |
|---|---|---|
| `0x428142` | `C+0x278` | Front roll moment |
| `0x428229` | `C+0x27C` | Rear roll moment |

These calculations use one minus the respective anti-roll value.

### Porsche 911 Turbo example

The examined `911t` configuration has front and rear roll stiffness values of 2,700 and 2,800. Both anti-dive and anti-squat are 0.38. The front and rear anti-roll values are 0.85 and 0.75.

| Field | Original loader | Corrected loader |
|---|---:|---:|
| Anti-dive | 0.85 | 0.38 |
| Anti-squat | 0.75 | 0.38 |
| Front anti-roll | 0.00 | 0.85 |
| Rear anti-roll | 0.00 | 0.75 |

The resulting multipliers are:

| Calculation | Original | Corrected |
|---|---:|---:|
| Pitch under braking | 0.15 | 0.62 |
| Pitch under acceleration | 0.25 | 0.62 |
| Front roll contribution | 1.00 | 0.15 |
| Rear roll contribution | 1.00 | 0.25 |

**Tested in the game.** The [loader correction](https://github.com/lucylicious23/HP2Menu) changes vehicle handling.

**Not confirmed.** Its exact contribution to the soft handling of the PC version remains unmeasured. Steering filters, tyre curves, yaw inertia, rear sliding behaviour and the individual car settings also affect the result.

The error alone cannot explain every handling difference between platforms.

## Aerodynamics

### Drag

`Car::ApplyAeroDragAndLift` at `0x424660` uses a drag calculation proportional to:

`speed²×area×dragCoefficient×0.601`

The tyre attachment loader at `0x4222C0` can increase the drag coefficient for tyres wider than 215 mm.

The approximate addition is `(widthMM−215)×0.00004`, limited to 0–0.005.

### Downforce

`Car::ApplyDownforce` at `0x424530` uses a factor of `absoluteForwardSpeed×gravity×0.5`.

The front and rear coefficients produce per-wheel downforce. The total is twice the front value plus twice the rear value.

In this path, downforce increases linearly with speed.

For example, a front coefficient of 9, a speed of 50 m/s and gravity of 9.81 give 2,207.25 additional load per front wheel.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can change downforce, remove drag and disable the speed governor.

## Gravity

The game stores gravity as a global scalar.

| Address | Meaning |
|---|---|
| `0x694C1C` | `g_gravity`, normally 9.81 |
| `0x6E9AA0` | `g_invGravity` |
| `0x442930` | `Physics::CacheInvGravity` |

Static analysis identified 32 direct reads of the gravity value.

It affects wheel loads, suspension, downforce, drivetrain estimates, collision prediction, body integration, helicopter projectile calculations and network prediction.

`Body::PreparePhysicsStep` at `0x444930` applies acceleration along world Y. The relevant calculation includes `0x444A42`.

### Changing direction

The original scalar cannot express an arbitrary gravity direction.

[HP2Menu](https://github.com/lucylicious23/HP2Menu) applies an additional velocity correction when active bodies are prepared at `0x4D5728`. The time step at `0x65D690` is approximately `0.03333334`, or 1/30 second.

Ground contacts and suspension still assume the original vertical direction. Sideways gravity can therefore make a vehicle slide or tip in unusual ways.

**Tested in the game.** Gravity strength from 0.1× to 3× and alternative directions, including sideways, upwards, tilted and weightless settings, have been tested.

## Collisions

The main collision path finds candidate pairs, checks overlap, calculates contacts, separates bodies and changes their velocities through impulses.

It then communicates the consequences to the vehicle, damage, audio and AI systems.

| Address | Purpose |
|---|---|
| `0x4D5340` | Main body update |
| `0x4D5520` | Body pair check |
| `0x4D41C0` | Separate overlapping bodies |
| `0x4D1290` | Calculate body pair impulses |
| `0x4D4E30` | Ground support and contact |
| `0x428BC0` | Vehicle collision consequences |
| `0x428E90` | Directional damage |

Body separation accounts for mass. Impulse calculation uses an effective reduced mass when both bodies can move.

Contact position, impact direction, velocity, rotation and other body properties also influence the outcome.

Cars hardly spring back from each other. The original function was run outside the game with two cars of 1.7 tonnes, at 2 to 15 m/s and up to 1.8 metres beside the middle. Between 0 and 3 per cent of the speed came back.

Each body keeps a record of the last contact of a step at `B+0x25C` ([layout](08-police-and-pursuits.md#collision-detection)). The driver and `CarDamage::ProcessCollision` read it later in the same step and divide the impulse by a mass.

### Weight in collisions

The solver only knows the mass from the car's data sheet. Traffic is far lighter than it looks.

| Car | Mass in the PC version |
|---|---:|
| Every traffic car except the four below, vans and pick-ups included | 861 kg |
| Bus, school bus, fire engine, ambulance | 3,000 kg |
| Crown Victoria as a police car (`car_cop.ini`) | 875 kg |
| Crown Victoria in `car.ini` | 1,587 kg |

861 kg is the figure of the Lotus Elise. The `car.ini` of the SUV still begins with the comment "Lotus Elise Statistics", so its sheet was copied and never filled in.

The PlayStation 2 version uses 1,250 kg for traffic, 3,500 kg for the buses and 1.5 to 2 tonnes for [police cars](08-police-and-pursuits.md#comparison-with-the-playstation-2-version). In a collision every car counts as at least 1,300 kg (`0x1D8298`, `0x1D8318`), and only 40 per cent of the change in rotation is kept (`0x32EA48`, `0x19CFF8`). This is why cars there are harder to push aside.

**Calculated with the original function.** A Diablo hits a standing van in the middle at 180 km/h. With the PC weight it keeps 112 km/h, with 1,300 kg for the van and 1,700 kg for the Diablo 100 km/h.

### The direction of a push

`Physics::SeparateBodyPair` at `0x4D41C0` finds out whether two boxes overlap, and moves them apart by a thirtieth of a metre at a time along the line between their centres. The direction of the last overlap is then used for the push. Three things go wrong with it.

- **Fast bodies are found too late.** A step is 1/30 s. At 230 km/h a car travels 2.1 m in it and can be deep inside the other one when the overlap is found. The nearest way out is then often sideways. The car slides off instead of being stopped.
- **The direction can be the wrong way round.** The function first tests the middle of each side of both boxes (`0x4D3280`, `0x4D34C0`), then their corners. The two tests give opposite signs. When the middle of a side is found last, `0x4D1290` takes the two bodies for parting and gives no push at all. That happens when one car runs into another almost exactly in line with it. At an angle of a few degrees a corner is found instead and the push is right.
- **The push can go straight up.** Two bodies on the same road stand at almost the same height, so the shortest way apart can be over the top. The push then acts along the vertical axis and does nothing to the movement along the road.

**Tested with the original functions** outside the game, a car at 230 km/h against a body of ten tonnes, with twelve different starting distances:

| Contact | Speed lost |
|---|---:|
| In the middle, in line | 0 km/h |
| 0.5 m beside the middle, in line | 0 to 183 km/h, moved aside by up to 0.8 m |
| 1 m beside the middle, in line | 0 to 184 km/h |
| 0.5 m beside the middle, turned by 30 degrees | 153 to 183 km/h |

**Seen in recorded races.** A car went through a ten-tonne body at 230 km/h without losing speed and was moved 1.2 m aside. Another ran straight into the back of an opponent 20 km/h faster, who gained 2 km/h.

**The upward push, tested with the original functions** on sloping ground. Two cars side by side were steered into each other at up to 6 m/s and at different angles. Between 43 and 93 per cent of the pushes had no effect sideways. A car at 150 to 210 km/h against a ten-tonne body standing flat on the road drove through it in 64 to 74 of 80 tries, even with the contact worked out at the moment of the first touch. The same thing happened twice in a recorded race: the body moved 1.5 cm and the car lost 1 km/h.

The PlayStation 2 version goes back to the moment of the first touch. It halves the time of the step eight times (function before `0x1D4950`), moves both bodies to that moment and works out the push there.

### Ghost mode

The global `-ghost` switch affects vehicle pair checks. Road and wall collisions have additional paths.

The game also uses `B+0x2DC` for temporary collision suspension, including after a reset.

**Tested in the game.** The [individual ghost mode](https://github.com/lucylicious23/HP2Menu) temporarily uses this field during the relevant collision pass and restores it afterwards. Other vehicles can continue colliding with one another.

Vehicle weight changes have also been tested.

## Punctures

`C+0x1F10` holds the tyre mask and `C+0x1F14` records the first puncture tick.

| Mask | Wheel |
|---|---:|
| `0x01` | 0 |
| `0x02` | 1 |
| `0x04` | 2 |
| `0x08` | 3 |

| Address | Function |
|---|---|
| `0x429050` | `Car::IsTireDamaged` |
| `0x429070` | `Car::DamageTire` |
| `0x4290A0` | `TyreMask::Clear` |
| `0x4277D0` | `Car::TyreGripScale` |
| `0x4295E0` | `Car::ApplyDrivenWheelTorque` |
| `0x519020` | `Sound::Play3D` |

A puncture has three important physical effects.

1. The affected wheel's lateral force falls to about half its normal value.
2. A wheel-speed coupling factor falls to about 0.3.
3. The drivetrain becomes progressively more restricted.

The time-dependent calculation uses elapsed simulation ticks divided by 600.

After about ten seconds, the corresponding drive speed limit falls to approximately 0.89406 m/s, or 3.22 km/h.

The player's controls have a second limit. `AIPlayer::vf40` at `0x4C14C0` compares the time since the first puncture with 600 ticks, at `0x4C156B`. From then on it sets bit `0x02` of the driving command, the handbrake, in every step. After exactly ten seconds the car can therefore no longer be driven.

Nothing repairs the tyres during the race. `TyreMask::Clear` runs when a racer is prepared and when an [AI racer is released after an arrest](08-police-and-pursuits.md#arresting-an-ai-racer). A spike strip is meant to end the pursuit of the player.

**Derived from the code.**

The police also read the tyre mask during [radar detection and escape processing](08-police-and-pursuits.md#radar-and-detection).

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can puncture an individual tyre, an axle or all tyres through the original spike strip damage path. The original sound and tyre repair also work.

## Recovery and reset

| Address | Function |
|---|---|
| `0x416900` | `Car::CheckStuck` |
| `0x416030` | `Car::RecoverIfUnstable` |
| `0x4163A0` | `Car::Reset` |
| `0x4164D0` | `Car::SetSpeed` |
| `0x425A80` | `Car::ResetDynamics` |
| `0x442DD0` | `Body::SyncAfterPlacement` |
| `0x4160E0` | `Car::PlaceOnRoad` |

The stuck check considers whether the race has started, whether a reset is already active, whether more than 599 race ticks have elapsed, the car's orientation, its speed and its angular velocity.

An orientation value below 0.5 at `B+0x70` can indicate a critical orientation.

The timer at `C+0x704` can be set to `0x60`, or 96 counter steps.

A missing ground face at `B+0x214` can produce stuck reason 2. This explains the repeated resets caused by moving a vehicle beyond the loaded track.

Recovery during a pursuit has additional restrictions. Relevant settings include `playerBustResetCopDist=10.0` and `playerBustResetSpikeDist=30.0`.

**Tested in the game.** Returning a vehicle to the road, stopping it, launching it, turning it around and flipping it upright work through [HP2Menu](https://github.com/lucylicious23/HP2Menu). Driving on two wheels remains difficult to control.

See [track streaming](10-tracks-and-streaming.md#long-distance-teleportation) for the complete placement sequence.

## Comparison with the PlayStation 2 version

EA Black Box wrote its own car physics. The addresses in the last column refer to the European program `SLES_507.31`.

| Topic | PC | PlayStation 2 | |
|---|---|---|---|
| Steps per second | 30 | About 230 | `0x137D90` |
| Steering lock | Falls to `DampingLimit` between two speeds | A table: 45° at rest, 13° at 64 km/h, 8° at 128, 5.5° at 192, times a factor per car | `0x13B630` |
| Counter-steering | Same limit | From 7° of slip on, as far as the car stands across, up to 45° | `0x13B630` |
| Sideways force of a tyre at 4,000 N and 2° | About 1,440 N | 4,650 N | `0x1A4D28` |
| Grass | 70% of the grip | 96% | `0x318F60` |
| Driving force against sideways force | Equal | Driving force counts 1.5 times | `0x1A4EE0` |
| Fewer than two wheels on the road | Nothing | Rotation is damped strongly above 0.4 rad/s | `0x139518` |

The race option *Handling* chooses between *Classic* and *Extreme*, and *Extreme* is the default (`0x31AAEC`). Classic has 85% of the grip and adds up to 70% to the rear tyres when the car slides (`0x137C88`). Extreme gives this help only for two seconds after a collision with another car, and has 85% of the rear grip below 30 mph.

The effect was measured by running `Car::UpdateDynamics` of the PC version outside the game on a flat road. With full lock at 120 km/h, a BMW M5 reaches its turning rate after 0.3 s and slides at 13°. With the steering and tyre rules of the PlayStation 2 version in the same car it takes 0.1 s and 6°.

**Derived from the code. Measured offline**, not yet confirmed by driving.

[Handbook](README.md) · [Previous: Vehicles](04-vehicles.md) · [Next: Input and driver control](06-input-and-driver-control.md)
