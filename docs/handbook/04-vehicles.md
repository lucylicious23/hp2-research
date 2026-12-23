# 4. Vehicles and their lifecycle

## Contents

- [Vehicle objects](#vehicle-objects)
- [The vehicle catalogues](#the-vehicle-catalogues)
- [Model IDs](#model-ids)
- [Participant slots](#participant-slots)
- [Vehicle construction](#vehicle-construction)
- [Capacity limits](#capacity-limits)
- [The car object](#the-car-object)
- [Variants and paint jobs](#variants-and-paint-jobs)
- [Model resources](#model-resources)
- [Damage](#damage)
- [Driver figures](#driver-figures)
- [Removing vehicles](#removing-vehicles)

## Vehicle objects

A car in a race consists of several connected objects.

| Object | Responsibility |
|---|---|
| Participant slot | Race role, model, skin and starting position |
| Driver entity | Input, AI behaviour, road path and race progress |
| `Car` | Specification, drivetrain, wheel objects, controls and damage |
| `Body` | Physical position, movement, ground contact and collision |
| `VehicleModel` | Geometry, skeleton, paint, visible damage, driver, lights and shadow |

These objects have separate lifetimes and activity flags.

Changing a paint job leaves the driver class unchanged. Hiding a model leaves its rigid body active. Deactivating a body can leave the driver entity moving along its AI path.

## The vehicle catalogues

### Static catalogue

`g_carIdFolderTable` at `0x662338` contains 38 active entries of 12 bytes each.

| Offset | Field |
|---|---|
| `+0x00` | Model ID |
| `+0x04` | Model mask |
| `+0x08` | Folder name pointer |

The final sentinel at `0x662500` has ID `-1`. Its folder pointer still refers to `falcon`.

### Runtime catalogue

`VehicleInfoManager::LoadCatalog` at `0x42F240` processes `Cars\cars.ini` and the individual vehicle files.

The catalogue lives within `VehicleManager`.

| Expression | Meaning |
|---|---|
| `[VM+0x04]` | Vehicle count |
| `VM+0x08+modelId×0x4CC` | Vehicle information record |

The static and runtime catalogues both participate in model selection. A folder on disk alone does not make a vehicle selectable.

### Vehicle class and the choice of opponents

The class code of a model is at `+0x24` of its record, so at `VM+modelId×0x4CC+0x24`. Sports cars use the values `0x26` to `0x2A`.

`0x4FC3E0` chooses the opponents. It takes the lowest class code of the cars that are already chosen and draws the others to match it. A mod that replaces an opponent's model has to compare this code. Otherwise a car of a much faster class can end up in the field.

**Derived from the code.**

## Model IDs

| ID | Folder | Vehicle |
|---:|---|---|
| 0 | `911t` | Porsche 911 Turbo |
| 1 | `barch` | Ferrari 550 Barchetta |
| 2 | `carrgt` | Porsche Carrera GT |
| 3 | `cl55amg` | Mercedes-Benz CL 55 AMG |
| 4 | `clkgtr` | Mercedes-Benz CLK-GTR |
| 5 | `cobrar` | Ford Mustang Cobra R |
| 6 | `corvz06` | Chevrolet Corvette Z06 |
| 7 | `crnvic` | Ford Crown Victoria |
| 8 | `diablovt` | Lamborghini Diablo VT |
| 9 | `elise` | Lotus Elise |
| 10 | `f1` | McLaren F1 |
| 11 | `f1lm` | McLaren F1 LM |
| 12 | `f50` | Ferrari F50 |
| 13 | `hsvcgts` | HSV Coupé GTS |
| 14 | `m5` | BMW M5 |
| 15 | `modenas` | Ferrari 360 Spider |
| 16 | `murcie` | Lamborghini Murciélago |
| 17 | `speedstr` | Opel Speedster |
| 18 | `ts50` | Ford TS50 |
| 19 | `vanq` | Aston Martin Vanquish |
| 20 | `viprgts` | Dodge Viper GTS |
| 21 | `vx220` | Vauxhall VX220 |
| 22 | `xkr` | Jaguar XKR |
| 23 | `z8` | BMW Z8 |
| 24 | `troadstr` | Traffic roadster |
| 25 | `tcoupe` | Traffic coupé |
| 26 | `thatch1` | Hatchback 1 |
| 27 | `thatch2` | Hatchback 2 |
| 28 | `tsedan1` | Saloon 1 |
| 29 | `tsedan2` | Saloon 2 |
| 30 | `tbus` | Bus |
| 31 | `tdevtrk` | Delivery truck |
| 32 | `tminivan` | Minivan |
| 33 | `tpanvan` | Panel van |
| 34 | `tpicktrk` | Pickup |
| 35 | `tsuv` | SUV |
| 36 | `ttaxi1` | Taxi 1 |
| 37 | `ttaxi2` | Taxi 2 |

IDs 24–37 form the conventional traffic model range. Individual catalogue settings can exclude a model. The examined `cars.ini` sets `traffic=false` for `tbus`.

## Participant slots

Regular participant slots begin at `GR+0xF8`. Each occupies `0x54` bytes.

`Slot = GR+0xF8+slotIndex×0x54`

| Offset | Meaning |
|---|---|
| `+0x00` | Human participant |
| `+0x04` | Network player |
| `+0x08` | Police officer |
| `+0x0C` | Additional police role, including roadblock assignment |
| `+0x14` | Starting grid assignment |
| `+0x34` | AI prototype or selection |
| `+0x3C` | Model ID |
| `+0x40` | Skin selector |
| `+0x4C` | Input mode |

`GR+0xA8` holds the regular participant count.

To find the local driver, look for a human participant without the network flag. `GR+0xCC` also identifies the car assigned to the first viewport.

Assuming that the player is always slot zero can select the wrong vehicle.

## Vehicle construction

### Level preparation

| Address | Action |
|---|---|
| `0x53A300` | Initialise global catalogues |
| `0x4313A0` | Prepare the vehicle catalogue |
| `0x42F240` | Load vehicle information |
| `0x502A90` | Create the appropriate race class |
| `0x53A350` | Initialise level subsystems |
| `0x442AE0` | Prepare the physics world |
| `0x431530` | Allocate the vehicle model pool |
| `0x41B110` | Prepare `CarManager` |
| `0x4C8BD0` | Create driver entities |
| `0x502B90` | Initialise the race manager |

### Driver classes

`AISystem::InitializeRace` selects a driver class from the participant data.

| Driver | Construction path | Object size |
|---|---|---:|
| Human racer | `0x4C98F0` | `0x2A0` |
| AI racer | `0x4C9DB0` | `0x2D4` |
| AI fugitive, `Perp` | `0x4C9DB0` | `0x2F0` |
| Network vehicle | `0x4C9AE0` | `0x2D8` |
| Human police officer | `0x4CA0E0` | `0x294` |
| AI police officer | `0x4CA0E0` | `0x784` |
| Traffic car | `0x4CB410` | `0x270` |

### Loading a car

`CarManager::LoadCar` at `0x41C1D0` is a `__thiscall` method with 24 bytes of explicit arguments.

The six arguments describe the folder, skin, driver entity, INI type, manual transmission setting and slot.

The loader performs the following work.

1. Find a free slot if the supplied slot is `-1`.
2. Allocate `0x1F44` bytes for the `Car`.
3. Run `Car::Car` at `0x413B90`.
4. Store the pointer in `CarManager`.
5. Bind the driver entity to the car.
6. Resolve the model ID from its folder name.
7. Load the physics specification.
8. Prepare the body and physics state.
9. Acquire a graphical model.
10. Calculate derived values and initialise the wheels.

`AIVehicleEntity::BindCarAndDeactivate` at `0x4A4F40` stores the vehicle at `E+0x170` and initially deactivates the entity through a virtual method.

## Capacity limits

`CarManager` is available through `[G+0x44]`.

| Offset in `CM` | Meaning |
|---|---|
| `+0x04` | Vehicle count |
| `+0x14` | Array of 24 car pointers |
| `+0x2BC` | Starting positions |
| `+0x3DC` | Starting rotations |
| `+0x700` | Additional grid information |
| `+0x73C` | Starting grid flags |

The car in a particular slot is `[CM+0x14+4×slot]`.

The game has several independent limits.

| Resource | Capacity |
|---|---:|
| `CarManager` slots | 24 |
| `GameRules` participant slots | 24 |
| Race participant records | 24 |
| `VehicleModel` pool | 16 (12 cars and 4 traffic cars) |
| Distinct cached geometries | 12 |
| Skin cache | 68 |
| Physics bodies | 40 |
| AI prototypes | 45 |
| AI entities | 50 |
| Live ranking entries | 8 |
| Traffic pointer slots | 8 |
| Local viewports | 2 |

The AI distance matrix has 1,225 entries. This equals the number of unordered pairs of 50 entities, `50×49/2`.

### The model pool is the first limit

A race never holds more than 16 vehicles, although 24 slots exist. The reason is the pool of car models.

`VehicleManager::AcquireVehicleModel` at `0x4317E0` hands out one `VehicleModel` per vehicle and does not check the capacity. `Race::CountParticipants` keeps racers and police together at 12, which leaves four models for traffic.

The pool is allocated dynamically, with its element count in front of it. The pointer is at `VehicleManager+0x13D74`, the used count at `+0x13D98`. Three functions create it, and each contains the size three times.

| Function | Bytes, `push 0xFE04` | Constructed models, `push 0x10` | Stored count, `mov [eax], 0x10` |
|---|---|---|---|
| `0x4313C0` | `0x431422` | `0x431447` | `0x431452` |
| `0x431530` | `0x43156C` | `0x431592` | `0x43159D` |
| `0x431690` | `0x431732` | `0x431753` | `0x43175E` |

The byte count is `count×0xFE0+4`, so 24 models need `0x17D04` bytes. The models lie in the memory class `CLASS_CARS`, which `Memory::InitClasses` creates with 7 MiB (`push 0x700000` at `0x53BA58`).

**Derived from the code.** With these nine values changed, 24 vehicles fit the slots, the participant records, the physics bodies and the AI entities.

**Tested in the game.** HP2Menu enlarges the pool this way for its large police force. Twelve police cars work. A full field of 24 vehicles has not been tried.

### More than 24 vehicles

Increasing the car pointer array alone would leave the model pool, neighbour lists, distance matrix, rankings, results, audio and grid allocations unchanged.

About 75 places in the code compare a slot number with 24. The participant records lie inside the race setup object, directly followed by other fields.

**Not confirmed.** A general expansion beyond 24 cars would require substantial changes throughout the engine. A larger memory pool alone cannot provide it.

## The car object

`Car` occupies `0x1F44` bytes, or 8,004 bytes. Its vtable is `g_vftable_Car` at `0x65D844`.

| Offset in `C` | Type | Meaning |
|---|---|---|
| `+0x004` | `float` | Engine angular velocity |
| `+0x01C` | `int` | Cached rev limit |
| `+0x060` | `int` | Internal gear |
| `+0x064` | `int` | Shift counter |
| `+0x078` | `float` | Derived drag area |
| `+0x07C` | `float` | Maximum steering angle |
| `+0x0FC` | `float` | Derived brake balance |
| `+0x154` | `float` | Derived pitch spring constant |
| `+0x158` | `float` | Derived roll spring constant |
| `+0x1C0` | `int` | Wheels in contact |
| `+0x1C4` | `float` | Anti-dive and anti-squat multiplier |
| `+0x1DC` | `float` | Slip angle state |
| `+0x1E0` | `float` | Longitudinal aerodynamic force |
| `+0x1E4` | `float` | Aerodynamic pitch moment |
| `+0x1E8` | `float` | Front downforce per wheel |
| `+0x1EC` | `float` | Rear downforce per wheel |
| `+0x1F0` | `float` | Total downforce |
| `+0x1F4` | Structure | Vehicle specification |
| `+0x628` | `byte` | Requested throttle |
| `+0x629` | `byte` | Horn |
| `+0x62B` | `byte` | Siren and police light state |
| `+0x62D` | `byte` | Requested brake |
| `+0x62F` | `byte` | Processed throttle |
| `+0x630` | `byte` | Gear state supplied to other systems |
| `+0x631` | `byte` | Handbrake |
| `+0x638` | `byte` | Throttle input flag |
| `+0x639` | `byte` | Brake input flag |
| `+0x63A` | `byte` | Steering input flag |
| `+0x640` | `float` | Requested steering |
| `+0x644` | `float` | Smoothed steering |
| `+0x6E8` | `Body*` | Rigid body |
| `+0x6EC` | `int` | Vehicle slot |
| `+0x704` | `int` | Stuck timer |
| `+0x708` | `int` | Reset in progress |
| `+0x79C` | Structure | First wheel |
| `+0xC3C` | `float` | Signed speed |
| `+0xC58` | `float` | Local lateral speed |
| `+0xC5C` | `float` | Local vertical speed |
| `+0xC60` | `float` | Local forward speed |
| `+0xC7C` | `float[3]` | Local angular velocity |
| `+0xD2C` | `VehicleModel*` | Graphical model |
| `+0x1F04` | `short` | Vehicle state |
| `+0x1F10` | `byte` | Damaged tyre mask |
| `+0x1F14` | `int` | First tyre damage tick |
| `+0x1F18` | `float` | Accumulated frontal impact damage. From 0.25 on `Car::UpdateExhaust` at `0x4181E0` lets the engine smoke. Repairing the model does not reset it, only `0x428B90` does. |
| `+0x1F1C` | `float[4]` | Additional damage areas |
| `+0x1F2C` | `Car*` | Damage component's owner |
| `+0x1F30` | `int` | Drive path index |
| `+0x1F34` | `AIEntity*` | Driver entity |
| `+0x1F38` | `float` | Speed-sensitive steering command |

The gearbox has its own working gear at `+0x060`. Other systems can use the separate state at `+0x630`.

## Variants and paint jobs

### Physics variants

`CarSpec::OpenPhysicsIni` at `0x422BD0` selects the physics file.

| Condition | File |
|---|---|
| Mode 1 or `-hp` | `car_hp.ini` |
| Mode 3 or `-cop` | `car_cop.ini` |
| Mode 2 | `carracer.ini` |
| Otherwise | `car.ini` |

The loader checks the Hot Pursuit branch first.

### Skin selectors

| Selector | Paint |
|---:|---|
| 0–14 | Ordinary paint jobs |
| 15 | `skincop` |
| 16 | `skinhp` |

The graphical model, paint job, physics file and driver role are separate choices.

A police paint job alone does not give a racer police controls.

### Opponent paint selection

`VehicleInfoManager::SelectRacerSkin` at `0x430650` counts the paint records matching the requested model.

When more than one matches, it chooses among them at random. A single match is returned directly.

For a model without matching racer paint, the ordinary fallback chooses from the total paint catalogue. A separate special-model case returns selector 16.

The selection among matching records is guarded. A model with zero matching racer paints therefore does not cause a division by zero in that calculation.

The Crown Victoria has no ordinary racer paint entry. The fallback can return a paint record belonging to another car. An opponent configured this way can crash the game.

[HP2Menu](https://github.com/lucylicious23/HP2Menu) excludes the Crown Victoria from opponent assignments.

**Tested in the game.** Player vehicle selection, ordinary and special paint jobs, and changes to police and opponent model selection work when applied during race construction. Traffic cars as player vehicles remain experimental.

## Model resources

### Model pool

`VehicleManager::vf03` at `0x431530` allocates `0xFE04` bytes.

This consists of four bytes of array management data and 16 `VehicleModel` objects of `0xFE0` bytes each.

| Offset | Meaning |
|---|---|
| `VM+0x13D74` | Model pool pointer |
| `VM+0x13D98` | Number of models in use |

`VehicleManager::AcquireVehicleModel` at `0x4317E0` obtains a model. `VehicleManager::ReleaseVehicleModel` at `0x431880` handles its release.

### Geometry cache

The resource manager starts at `Q = VM+0x13308`.

Twelve geometry entries begin at `Q+0x0C`, each with a stride of `0x28`.

| Entry offset | Resource |
|---|---|
| `+0x00` | Dynamic model loader |
| `+0x04` | Shadow loader |
| `+0x08` | Skeleton loader |
| `+0x0C` | `car.fsh` |
| `+0x10` | `damage.fsh` |
| `+0x14` | Vehicle geometry |
| `+0x18` | Shadow geometry |
| `+0x1C` | Skeleton |
| `+0x20` | Model ID |
| `+0x24` | Reference count |

`VehicleResource::LoadCarArchive` at `0x432B50` opens the archive. `VehicleResource::AcquireGeometry` at `0x432D30` manages shared geometry.

### Skin cache

| Address or offset | Purpose |
|---|---|
| `Q+0x1EC` | Skin resource table |
| `Q+0x62C` | Further resource table |
| `0x433010` | `VehicleResource::AcquireSkin` |
| `0x433200` | `VehicleResource::ReleaseSkin` |

Both tables have 68 entries with a stride of `0x10`.

**Not confirmed.** A general, reliable paint change during a race remains open. Shared materials, references and vehicle metadata all need to remain consistent.

### Free paint colours

A paint job is one picture in `skin.viv`: 512×512 pixels for drivable cars and 256×256 for traffic cars, always DXT3. The shader takes the base colour from it, and its alpha channel controls reflection and highlights. `gPaintSpecularColour` only changes the highlights.

The paint jobs of one model differ only where there is paint. Comparing them gives a clean mask that leaves out windows, lights, badges, number plates and the interior. The brightness inside the mask contains the painted shading.

**Derived from the files.** Recolouring this area while keeping its brightness gives clean results for the Murciélago and the 911 Turbo. The Carrera GT, CLK-GTR, Cobra R, F1 LM and Crown Victoria have only one ordinary paint job, so they need the Hot Pursuit or police version for the comparison. Doing the same with the loaded skin in memory has not been tried in the game.

## Damage

### Visible damage

The graphical model is `[C+0xD2C]`.

| Offset in `M` | Meaning |
|---|---|
| `+0x14` | Damage rendering enabled |
| `+0x4C` | Damage zone array |
| `+0xFC8` | Boot movement |
| `+0xFCC` | Bonnet movement |

The model has ten graphical damage zones. Each occupies `0x48` bytes.

| Zone offset | Meaning |
|---|---|
| `+0x3C` | Current damage |
| `+0x40` | Maximum damage |

The method at `0x42DA40` is published as `Car::RepairAllDamage`. It operates on the graphical damage structure and accepts a zone and percentage.

The current damage becomes the zone maximum multiplied by the requested percentage divided by 100. Zone `-1` selects all ten zones.

| Zone | Percentage | Result |
|---:|---:|---|
| -1 | 0 | Repair all visible damage |
| -1 | 100 | Apply maximum visible damage |
| 0 | 100 | Damage the bonnet zone |
| 7 | 100 | Damage the boot zone |

### Bonnet and boot

The relevant `vehicle.ini` settings include `bouncehood` and `bouncetrunk`.

On supported models, zone 0 can move the bonnet above 70% damage. Zone 7 can move the boot above 90%.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can repair, wreck and protect cars, change individual damage zones and open supported bonnets and boots. Tests included the BMW M5 and Porsche Carrera GT.

### Other damage systems

| System | Purpose |
|---|---|
| `VehicleModel` | Visible deformation |
| Car damage component | Collision and directional damage |
| Tyre mask | Punctures and their physical effects |
| `Perp` damage meter | Arrest rules for AI fugitives |

Repairing graphical damage alone does not necessarily restore the state of the other systems.

## Driver figures

`VehicleModel::CreateDriver` at `0x42B710` creates a driver. `VehicleModel::ReleaseDriver` at `0x42B7F0` removes it.

The selection at `0x42B7D2` chooses between the ordinary and police driver figures.

**Tested in the game.** The driver figure can be changed through the existing construction path.

## Removing vehicles

No universal function that safely deletes an arbitrary car from every subsystem has been established.

Normal level shutdown involves race instances, AI, pursuit managers, the entity list, car slots, physics bodies, graphical resources and audio.

| Address | Action |
|---|---|
| `0x502BC0` | Remove race instances |
| `0x4C91A0` | Shut down the AI system |
| `0x4CC450` | Clear traffic management |
| `0x4AAA80` | Shut down pursuit management |
| `0x4B4260` | Shut down helicopter management |
| `0x4C79E0` | Shut down spike strip management |
| `0x4B04C0` | Destroy the entity list |
| `0x41B170` | Release cars |
| `0x415E10` | Prepare the car for body release |
| `0x442A10` | Release the physics body |
| `0x4315F0` | Release vehicle models and resources |

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) has removed a police car, five opponents and traffic vehicles from the road. It also supports selecting individual active cars for recovery, repair and other actions.

Removing a car from active play does not demonstrate that its entire allocation can safely be reused for a different model during the race.

[Handbook](README.md) · [Previous: Race flow and profiles](03-race-flow-and-profiles.md) · [Next: Driving physics](05-driving-physics.md)
