# 7. AI and traffic

## Contents

- [The AI system](#the-ai-system)
- [Prototypes and entities](#prototypes-and-entities)
- [Update order](#update-order)
- [Road graphs](#road-graphs)
- [Road measurements](#road-measurements)
- [Path cursors](#path-cursors)
- [Racing behaviour](#racing-behaviour)
- [Skill and attitude](#skill-and-attitude)
- [Rubber banding](#rubber-banding)
- [Live ranking](#live-ranking)
- [Recovery](#recovery)
- [Distant vehicles](#distant-vehicles)
- [Traffic](#traffic)

## The AI system

`AISystem` is at `[G+0x4C]`. Its constructor is `0x4C8110`, its vtable is `0x663688` and its size is `0x14A9C`.

It manages driver prototypes, race participants, road graphs, neighbours, rankings, traffic, police, helicopters and the reactivation of distant vehicles.

| Offset or address | Meaning |
|---|---|
| `A+0x04` | AI graph data |
| `A+0x148C4` | Local player entities |
| `A+0x148CC` | Ranked driver count |
| `A+0x148D0` | Ranked entity array |
| `A+0x148F0` | AI update scheduler |
| `A+0x14978` | Traffic management |
| `A+0x149CC` | Glue slowdown |
| `A+0x149D8` | Glue speedup |
| `A+0x14A08` | Driver skill influence |
| `A+0x14A0C` | Overall speed factor |
| `A+0x14A40` | Police threat radius |
| `A+0x14A48` | Arrest radius |
| `A+0x14A4C` | Arrest speed |
| `A+0x14A50` | Arrest time |
| `A+0x14A54` | Radar time factor |
| `0x703288` | `g_aiPrototypes` |
| `0x70333C` | `g_aiPrototypeCount` |
| `0x7033E0` | `g_aiEntityList` |

## Prototypes and entities

`AI::RegisterProtos` at `0x4C5B50` prepares prototypes from configuration data including `AI\AIRacers.ini`.

The reconstructed prototype groups include:

| Base or group | Examples |
|---|---|
| `AI::Proto` | Common prototype facilities |
| `CarProto` | `AIRacerProto`, `AIPlayerProto` |
| `CopProto` | `AICopProto`, `PlayerCopProto` |
| `TrafficProto` | `TrafficCarProto` |
| Other groups | `PerpProto`, `SpikestripProto`, helicopter prototypes |

A prototype supplies the starting attributes. An instance holds the changing state of a particular participant.

### Runtime classes

| Class | Vtable | Purpose |
|---|---|---|
| `AIPlayer` | `0x663730` | Human racer |
| `AIRacer` | `0x662DB8` | AI opponent |
| `AINetCar` | `0x662C90` | Network vehicle |
| `Perp` | `0x663080` | AI fugitive |
| `AICop` | `0x6625B0` | AI police officer |
| `PlayerCop` | `0x6632D0` | Human police officer |
| `TrafficCar` | `0x663870` | Traffic vehicle |
| `AIHelicopter` | `0x662918` | Police helicopter |
| `AIChase` | `0x66253C` | Shared pursuit |

### Entity list

`AISystem::Initialize` at `0x4C8270` creates an entity list of `0x271C` bytes.

| Offset | Meaning |
|---|---|
| `+0x00` | Entity count |
| `+0x04` | Up to 50 entity pointers |
| `+0xCC` | Pairwise distance matrix |

### Common entity fields

| Offset in `E` | Meaning |
|---|---|
| `+0x08` | Neighbour count |
| `+0x0C` | Neighbour pointers |
| `+0xD4` | Entity active |
| `+0xD8` | Entity list index |
| `+0xDC` | Embedded path cursor |
| `+0x140` | Driver name or vehicle-path identifier |
| `+0x164` | Model ID |
| `+0x168` | Skin selector |
| `+0x16C` | Colour ID, also used for radio |
| `+0x170` | Car pointer |
| `+0x194` | Control mode |
| `+0x199` | Special driver control state |
| `+0x19C` | Activation time |

Later fields depend on the class. For example, `E+0x240` holds race position for a racer and a speed value for a traffic vehicle.

## Update order

`AISystem::Update` at `0x4CA810` processes the following systems in order.

1. `ChaseManager::Update` manages police assignments and pursuits.
2. `AIEntityList::Update` updates spatial relationships and neighbours.
3. `AISystem::UpdateRacerRanking` sorts the racers.
4. `TrafficManager::UpdateSpawning` considers another traffic spawn.
5. `AISystem::AssignPerpsToPlayers` updates target assignments.
6. The helicopter manager is accessed.

`AIUpdateScheduler::UpdateControls` at `0x4C6DA0` then schedules driver updates.

The scheduler can distribute work according to the entity class, update interval and active state. A 30 Hz scheduling pass does not guarantee that every entity generates a fresh command on every pass.

## Road graphs

Each level variant has an `aipaths.dat` file under `tracks\<environment>\levelNN`.

The examined installation contains 24 such files.

Each file holds two graphs, one after the other. The first is the road network. The second belongs to the helicopter, and its edges are called `Helipath_center`. See [Helicopters](08-police-and-pursuits.md#helicopters).

The road network consists of nodes and edges. An edge can represent a main route, alternative road or another available connection.

The files of one environment differ in how the roads are joined. On Parkland and Alpine, the two that were compared, `level00` and `level03` hold a closed circuit without dead ends, for lap races in both directions. `level02` and `level05` hold an open network with dead ends. A tool that follows the roads needs the file of the race it looks at.

The graph base is `A+0x04+graphIndex×0xA460`. An identified edge area begins at `graph+0x41E0`.

### Edge layout

| Offset | Meaning |
|---|---|
| `+0x14` | First graph node |
| `+0x18` | Second graph node |
| `+0x20` | Route category or preference |
| `+0x24` | Sample count |
| `+0x28` | Sample array |
| `+0x2C` | Edge length |

`0x4BA7B0` adds an edge to a graph. It joins two edges at a node when their ends are less than one metre apart on each axis.

In memory a graph has a list of pointers to its edges at `graph+0x3D28` and their number, a 16-bit value, at `graph+0x41D8`.

### Road sample

Each road sample occupies `0x20` bytes.

| Offset | Meaning |
|---|---|
| `+0x00` | Position in AI coordinates |
| `+0x0C` | Positive lateral boundary |
| `+0x10` | Negative lateral boundary |
| `+0x14` | Preferred racing line offset |
| `+0x18` | Advised speed |
| `+0x1C` | Distance along the edge |

Road width is the positive boundary minus the negative boundary.

The graph supplies more than a centre line. It describes the available road width, a preferred line and an advised speed.

## Road measurements

An examination of all 24 `aipaths.dat` files covered 410 category 1 edges in the first graph, containing 11,415 road samples.

| Measurement | Median | 5th–95th percentile |
|---|---:|---:|
| Horizontal sample spacing | 16.66 m | 8.33–33.40 m |
| Positive boundary | 9.37 m | 4.93–15.09 m |
| Negative boundary | −9.46 m | −14.09 to −5.18 m |
| Preferred line offset | −0.63 m | −7.80 to +6.21 m |
| Advised speed | 62.58 m/s | 44.70–89.41 m/s |

The median advised speed corresponds to about 225 km/h.

Looking ahead by a fixed number of samples gives very different distances. Five intervals of eight metres cover 40 metres. Five intervals of 33 metres cover 165 metres.

This is why a distance-based road sampler is useful for AI, autopilot and camera placement.

## Path cursors

Each vehicle entity has a cursor beginning at `E+0xDC`.

| Entity offset | Meaning |
|---|---|
| `+0xE0` | Previous sample |
| `+0xE4` | Previous direction |
| `+0xE8` | Previous edge |
| `+0xEC` | Current sample |
| `+0xF0` | Current direction |
| `+0xF4` | Current edge |
| `+0xF8` | Next sample |
| `+0xFC` | Next direction |
| `+0x100` | Next edge |

### Path functions

| Address | Purpose |
|---|---|
| `0x4CCC90` | Refresh the path tracker |
| `0x4CCBC0` | Update the current sample from vehicle position |
| `0x4BE050` | Resolve a relative sample |
| `0x4BE320` | Count samples available ahead |
| `0x4BE800` | Get current sample index |
| `0x4BE810` | Get current edge |
| `0x4BE990` | Sample a distance ahead |
| `0x4BF880` | Build the road frame |
| `0x4BF9E0` | Obtain a world pose |
| `0x4CCE60` | Calculate lateral position |
| `0x4CCF60` | Calculate road alignment |
| `0x4CD1B0` | Find a suitable spawn point |

### A next edge that leads back

`PathTracker::SelectNextEdge` at `0x4BDD60` lists all edges at the end of the current edge. If the remembered next edge is among them, it keeps that edge and returns. It does not check whether the edge starts there or also ends there.

This goes wrong when a car changes from one road to a parallel road that ends at the same junction, for example from the main road to a short cut. The next edge may still be the main road, which now lies ahead in the wrong direction. The car turns into it, but opponents always drive forwards (`0x4C5650`), so the target jumps back at once.

A distant opponent without physics then swings between two points about two metres apart. It stays there until the race is over.

**Seen in the game.** In a recorded sprint race an opponent swung like this for three and a half minutes, right after an arrest had put it onto a short cut.

**Reproduced offline.** The game's own functions gave the same two points on the same graph. All 24 graphs together have 273 such changes of road, and 239 of them ended this way.

If the next edge does not start at the end of the current one, clear the three fields from `+0xF8` and call `0x4BDD60` again. It then picks an edge that leads on.

### `PathCursor::SampleAhead`

The method at `0x4BE990` takes 28 bytes of explicit arguments.

Its parameters provide a target position, speed, sample and road frame, a requested distance, the current AI-space position and a reverse-direction adjustment.

The road frame occupies `0x54` bytes. It contains seven three-component vectors.

| Vector | Purpose |
|---|---|
| Centre | Interpolated road centre |
| Tangent | Direction along the road |
| Flat tangent | Horizontal road direction |
| Lateral | Direction across the road |
| Positive edge | Offset to one road edge |
| Negative edge | Offset to the opposite edge |
| Racing offset | Preferred line offset |

The sampler projects the current position onto the road tangent, follows the requested distance through the samples and interpolates the position, directions, road boundaries and advised speed.

It constructs the target from the road centre and preferred line offset. The advised speed has a lower limit of about 10 m/s in the examined path.

AI coordinates use the opposite Z sign from world coordinates. Converting between the two spaces requires negating Z.

## Racing behaviour

`AIRacer::vf40` at `0x4C3990` dispatches the opponent's current driving state.

`E+0x258` holds the state and `E+0x25C` records when it changed.

| State | Reconstructed behaviour | Processing |
|---:|---|---|
| 0 | Starting grid | `0x4C3990` |
| 1 | Normal racing | `0x4C4330` |
| 2 | Wrong orientation or recovery | `0x4C3CF0` |
| 3 | Starting acceleration | `0x4C3990` |
| 4 | Stuck or unusually slow | `0x4C3B80` |
| 5 | Inactive racing or stopping | Virtual slot `+0xAC` |

The initial acceleration phase can continue for 360 simulation ticks after the scheduled start, equivalent to six seconds.

### Normal racing

`AIRacer::DriveRaceRoute` at `0x4C4330` combines several calculations.

| Address | Work |
|---|---|
| `0x4C4180` | React to other vehicles |
| `0x4BE990` | Find a road target and advised speed |
| `0x4C4BB0` | Apply skill, Glue and speed factors |
| `0x4A67C0` | Adjust for obstacles |
| `0x4A54D0` | Calculate steering |
| `0x4A50E0` | Calculate throttle and brake |

The controller also adjusts speed for steering demand.

### Steering around obstacles

`AICar::AvoidObstacles` at `0x4A67C0` uses a planner with 40 lanes. Each lane is one metre wide and holds one value.

| Address | Function |
|---|---|
| `0x4B5A80` | `AvoidancePlanner::Initialize` |
| `0x4B7670` | Add the weight of an obstacle |
| `0x4B61C0` | `AvoidancePlanner::GetSolution` |

| Offset | Meaning |
|---|---|
| `+0x00` | 40 lane values, `float` |
| `+0x2B4` | Speed |
| `+0x2B8` | Planning time in seconds |
| `+0x31C` | Lane of the car |

Opponents plan 5 seconds ahead and police cars 6 seconds. The weights come from the `[Observations]` section of `AI\racetune.ini`: 3 for the best line, 1 for the correct side of the road, −30 for walls and −6 to −30 for other cars. A spike strip has −45.

`GetSolution` does not look for the best lane. It starts at the lane of the car and moves left and right only while the next value is no worse than the last. All lanes of a wide strip have about the same value, and the best line often makes its middle slightly better. A car that heads for the middle therefore stays there and drives over the strip, although it has seen it.

**Derived from the code.** **Tested in the game.** Opponents and police cars drive straight over free strips.

### Opponents and the police

Opponents follow simpler police rules than the player. Their pursuits always stay at level 1, spike strips never damage their tyres, and after an arrest they drive on without a penalty.

See [arresting an AI racer](08-police-and-pursuits.md#arresting-an-ai-racer) and [which cars are tested against spike strips](08-police-and-pursuits.md#which-cars-are-tested).

## Skill and attitude

`AIRacerProto::ReadAttributes` at `0x4C6940` reads `skill`, `style`, `attitude` and `color`.

The attitude table begins at `0x6635D8`.

| Value | Name |
|---:|---|
| 0 | Default or unrecognised |
| 1 | `timid` |
| 2 | `cautious` |
| 3 | `neutral` |
| 4 | `aggressive` |
| 5 | `angry` |

The runtime layout differs between racers and fugitives.

| Attribute | `AIRacer` | `Perp` |
|---|---|---|
| Skill | `+0x2C4` | `+0x2E0` |
| Colour | `+0x2C8` | `+0x2E4` |
| Attitude | `+0x2CC` | `+0x2E8` |
| Style | `+0x2D0` | `+0x2EC` |

`AIRacer::vf57` at `0x4C4180` contains reactions to other vehicles.

**Not confirmed.** The individual driver controls for skill, attitude, parking and speed in [HP2Menu](https://github.com/lucylicious23/HP2Menu) have not yet been tested.

## Rubber banding

The game calls its adjustment of AI speed according to race position `Glue`.

`AI\racetune.ini` contains the following settings.

| Key | Purpose |
|---|---|
| `Racer.Glue.slowdown` | Maximum slowdown |
| `Racer.Glue.speedup` | Maximum speedup |
| `slowdown_slack` | Tolerance ahead |
| `speedup_slack` | Tolerance behind |
| `falloff_ahead` | Change in effect ahead |
| `falloff_behind` | Change in effect behind |
| `spread_ahead` | Distribution ahead |
| `spread_behind` | Distribution behind |
| `close_lap_factor` | Lap-dependent influence |
| `winnerboost` | Additional leading-driver parameter |
| `looserboost` | Additional trailing-driver parameter |

The spelling `looserboost` appears in the examined file.

### Normal races

| Difficulty | Slowdown | Speedup | `OverallSpeedFactor` |
|---|---:|---:|---:|
| Beginner | −0.02 | +0.02 | 0.95 |
| Intermediate | −0.02 | +0.02 | 0.97 |
| Advanced | −0.02 | +0.02 | 0.99 |

### Races with police

| Difficulty | Slowdown | Speedup | `OverallSpeedFactor` |
|---|---:|---:|---:|
| Beginner `CopMode` | −0.24 | +0.15 | 0.76 |
| Intermediate `CopMode` | −0.17 | +0.15 | 0.86 |
| Advanced `CopMode` | −0.15 | +0.15 | 0.93 |

The tuning loader at `0x4C84F0` selects settings according to difficulty and participant configuration.

When AI police are present, the relevant racer settings can come from the `CopMode` sections. The overall target speed is lower and the permitted adjustment is larger.

This can change the behaviour of opponents even before a police car becomes visible.

**Not confirmed.** Keeping the field together to allow more police interaction is a plausible design intention.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can change opponent speed, stop opponents and disable rubber banding.

The road speed, driver skill, car specification, obstacle avoidance and other speed limits still affect the result.

### What this means on the road

With police in the race, an opponent on the highest difficulty aims for 93% of the advised speed. The median advised speed is about 225 km/h, so most opponents drive around 200 km/h. `AIRacer::vf58` at `0x4C4820` fades the speedup out within the slack of ten seconds, so an opponent close behind the player gets almost nothing of the 15%.

**Derived from the code.** The speedup has a ceiling as well. `AIRacer::ComputeDesiredSpeed` at `0x4C4BB0` multiplies the factors for skill, police, rubber banding, surface and the car's own top speed, and `0x4C4D6C` limits the product to 1.0. An opponent therefore never aims for more than the advised speed of the road, or its own top speed if that is lower. The speedup can only make up for the other reductions. A player who drives faster than the advised speed leaves the field behind on every difficulty.

### Rubber banding on the PlayStation 2

**Derived from the code.** The PlayStation 2 version has a far stronger band. `0x1928F0` works out one factor per opponent every 0.3 s, from 30 s after the start. The factor scales the speed the driver aims for, the engine and the tyres (`0x139490`, `0x219F98`).

| Distance to the player | Weakest driver | Best driver |
|---:|---:|---:|
| 1,000 m behind | +20% | +65% |
| 500 m behind | +10% | +45% |
| 200 m behind | +2% | +12% |
| level | 0% | +5% |
| 200 m ahead | −10% | −3% |
| 500 m ahead | −20% | −8% |
| 1,000 m ahead | −30% | −13% |

The tables are at `0x2F0080` and `0x2F00B8` after loading. Skill 0 to 9 blends between them. A difference in speed adds up to 5 points at close range.

A second pair of tables (`0x2F00F0`, `0x2F0130`) spreads the field by places. The first driver behind the player gains up to 2 points, the third loses 8 and the seventh 23. The difficulty multiplies this by about 1.1, 1.7 or 2.1 (`0x2F0308`).

## Live ranking

`Racer::GetRaceProgress` at `0x4C2B10` combines physical lap count and remaining distance.

The approximate progress value is:

`(physicalLap+1)×routeLength−remainingDistance`

`AISystem::UpdateRacerRanking` at `0x4C7EF0` sorts the drivers. The leading driver has position zero.

| Field | Meaning |
|---|---|
| `A+0x148CC` | Number of ranked drivers |
| `A+0x148D0` | Ranked driver pointers |
| `E+0x240` | Current live position |

**Tested in the game.** [Teleporting to the leader](https://github.com/lucylicious23/HP2Menu) can use this ranking even when the leader is currently moving without full vehicle physics.

Official race results use the separate [participant records](03-race-flow-and-profiles.md#progress-and-lap-registration).

## Recovery

The AI checks road path validity, body activity, ground contact, orientation relative to the road tangent, current movement and elapsed time.

| Address | Purpose |
|---|---|
| `0x4C3890` | Detect an orientation requiring recovery |
| `0x4C3CF0` | Correct the racer's orientation |
| `0x4C3B80` | Handle a stuck racer |
| `0x4A5790` | Shared orientation recovery |
| `0x4163A0` | Reset the car |

`racetune.ini` supplies different recovery settings by difficulty.

| Difficulty | `ManualResetTime` | `FastResetDist` |
|---|---:|---:|
| Beginner | 6 s | 300 |
| Intermediate | 5 s | 250 |
| Advanced | 4 s | 200 |

## Distant vehicles

The game distinguishes the activity of a driver entity from the activity of its rigid body.

| Field | Meaning |
|---|---|
| `E+0xD4` | Entity active |
| `B+0x2D8` | Full physics active |
| `B+0x2D9` | Additional body activation state |

`AIEntity::DisableVehiclePhysics` at `0x4A6090` clears the two body activity fields.

`AIRacer::vf03` at `0x4C3570` includes a distance test of 300 metres together with further race conditions.

### Kinematic movement

`AIEntity::UpdateVehicle` at `0x4A5F60` chooses between full dynamics and simplified movement.

The simplified path uses `AICar::MoveKinematically` at `0x4A6060` and `AIEntity::KinematicMove` at `0x4CC960`.

It converts the target into world coordinates, finds the direction to the target, clears the normal linear and angular body velocities and advances the position by approximately `desiredSpeed/30` along that direction.

It also supplies the car's forward speed.

The driver can therefore continue along the route even with the physics body inactive.

The function never turns the car. It keeps the direction it had when its physics were switched off, so an arrow on a map seems to slide sideways. The PlayStation 2 version also simplifies distant opponents, from 120 m away and 30 s after the start (`0x190B20`), but its `BeltMover` (`0x204098`) turns them along the line.

### Reactivation

The main reactivation functions are `AIRacer::vf36` at `0x4C5A40` and `AIEntity::TryActivateVehicleOnRoad` at `0x4A60D0`.

They find a suitable road point, calculate a possible vehicle position, check the loaded ground geometry, check alignment, activate the body, rebuild rotation and dynamics and restore speed.

Forcing the body active where no suitable collision mesh is loaded can cause invalid ground contact and repeated resets.

Coming back to full physics moves the car. `0x4A60D0` puts it onto its lane, three metres above the ground. A mod that watches positions can mistake this for the recovery after an accident. A real recovery goes through `Car::Reset` at `0x4163A0`, which starts the countdown at `C+0x708`. The return to full physics sets that field to 0.

**Not confirmed.** Keeping every opponent under full physics throughout a race would also require changes to the [track streaming system](10-tracks-and-streaming.md).

## Traffic

The traffic manager begins at `A+0x14978`.

| Offset | Meaning |
|---|---|
| `+0x04` | Registered vehicle count |
| `+0x08` | Eight entity pointers |
| `+0x28` | Last successful spawn tick |
| `+0x2C` | Spawn interval in seconds |

The registration function at `0x4CC3B0` contains a comparison against 24. The surrounding layout only provides eight suitable pointer positions. The comparison alone cannot establish a capacity of 24 traffic vehicles.

### Construction

| Address | Action |
|---|---|
| `0x430090` | Count traffic models |
| `0x4300B0` | Select a traffic model |
| `0x4CB410` | Construct the traffic entity |
| `0x4A8100` | Validate the model ID |
| `0x430100` | Get skin count |
| `0x4A7F20` | Validate the skin |
| `0x4A8070` | Get the model folder |
| `0x4CC3B0` | Register the traffic car |
| `0x41C1D0` | Load the car |

### Recycling and spawning

The game prepares traffic cars at level load and reuses them during the race.

| `TrafficCar` offset | Meaning |
|---|---|
| `+0x170` | Car |
| `+0x234` | Last recycling time |
| `+0x238` | Active spawn state |
| `+0x23C` | Individual reuse delay |
| `+0x240` | Traffic speed |
| `+0x244` | Direction |
| `+0x248` | Tick until which the car makes way, see below |

`TrafficManager::Initialize` at `0x4CC3D0` calculates the basic interval.

| Traffic setting | Interval |
|---|---:|
| 2 | 10 s |
| 3 | 5 s |
| Other active setting | 20 s |

The function then adds one second for every participant: the sum of the rules fields `+0xAC`, `+0xB0` and `+0xB4`. A single race with opponents and police therefore waits considerably longer than the table suggests.

`TrafficManager::UpdateSpawning` at `0x4CC480` tests whether the current tick has reached the last successful spawn tick plus the interval multiplied by 60.

`TrafficCar::TrySpawnNearPlayer` at `0x4CBED0` attempts to place a car. `Class_00663870::vf03` at `0x4CB620` handles recycling.

The spawner walks the road ahead of the player in steps of ten samples (`PathCursor::CountSamplesAhead`, `0x4BE320`). It stops where `GroundCache::ResolveGroundFace` at `0x43B140` finds no loaded ground and uses the last place before that. A new car thus starts at the far end of the loaded track, at 3 m/s.

The branch at `0x4CC11E` selects between same-direction and opposing traffic using a random comparison against 0.75. Up to that value the car faces the player.

The number of cars has a second limit. The geometry cache in `VehicleResource::AcquireGeometry` at `0x432D30` has room for 12 different vehicles and does not check its end, so a larger pool with more models would write past it.

### Making way for sirens

Traffic pulls over for police cars. `0x4CB6B0` decides and `TrafficCar::vf40` at `0x4CBA30` carries it out.

A car makes way while the current tick is below `E+0x248`, or when a police car with its siren on is within 50 m on the same or a neighbouring road edge. It then wants to drive 6.7 m/s (15 mph) and aims for the edge of the road. Once it is more than 0.75 of the way from the centre to the edge, it stops.

At racing speed 50 m are little more than a second, so the player usually arrives before the road is clear.

### Traffic on the PlayStation 2

The PlayStation 2 version handles traffic differently, which explains why its roads feel busier. `0x2227E0` moves its cars around instead of waiting for a free one.

| Property | PC | PlayStation 2 |
|---|---|---|
| Cars | 4 | 6 |
| Time between two placements | 5, 10 or 20 s plus one second per participant | 1 to 11 s, `(1 − density) · 15 + 1` |
| Density by option | – | 0.33, 0.667, 1.0 |
| Distance of a new car | End of the loaded track | At least 250 m |
| Opposing traffic | 75 % | 50 % |
| Speed | From 3 m/s | 24.6 m/s (55 mph) |

In recorded races of comparable length, an average of 0.5 moving traffic cars were within 400 m of the player on the PC, against 4.6 on the PlayStation 2.

It also makes way much earlier (`AIActionPullOver`, `0x1C8400`):

| Property | PC | PlayStation 2 |
|---|---|---|
| Distance of the siren | 50 m | 3.5 s at its own speed, at least 100 m |
| Helicopter | No reaction | Within 150 m |
| Behaviour | 24 km/h, then stops at the edge | Drives on at about 44 km/h, 2 to 4 m from the edge |

This is why the denser traffic is easier to live with there. In the recorded races one of 37 traffic cars that came past was hit on the PlayStation 2, and one of 11 on the PC with a similar number of cars on the road.

This matters for the police as well. In the recorded PlayStation 2 race most wrecked police cars had run into traffic. The closing speed decided the outcome: below 57.5 m/s all seven continued, above it nine of eleven were wrecked.

**Derived from the code; numbers of cars and wrecks measured in recorded races.**

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can change traffic direction, redistribute traffic, adjust density and remove traffic. The small pool limits the visible effect of higher density settings.

[Handbook](README.md) · [Previous: Input and driver control](06-input-and-driver-control.md) · [Next: Police and pursuits](08-police-and-pursuits.md)
