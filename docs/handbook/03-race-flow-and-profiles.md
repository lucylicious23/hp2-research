# 3. Race flow, career and profiles

## Contents

- [Race flow](#race-flow)
- [Restart and reload](#restart-and-reload)
- [Game modes and race classes](#game-modes-and-race-classes)
- [Game rules](#game-rules)
- [The active race](#the-active-race)
- [Progress and lap registration](#progress-and-lap-registration)
- [Results](#results)
- [Points](#points)
- [Free Run](#free-run)
- [Career events](#career-events)
- [Profiles and unlocks](#profiles-and-unlocks)
- [Savegames](#savegames)

## Race flow

Several objects share responsibility for a race.

| Object | Responsibility |
|---|---|
| `Game::Run` | Overall game flow |
| `FrontEnd` | Active interface and dialogs |
| `GameRules` | Selected options and participants |
| `RaceManager` | Creation and ownership of the race |
| `Race` | Rules for the current race type |
| `AISystem` | Drivers and AI participants |
| `CarManager` | Vehicles |
| `Replay` | Recording and playback |

The front end controls the transition between interfaces.

| Offset | Meaning |
|---|---|
| `F+0x24` | Pending result code |
| `F+0x28` | Active interface |
| `F+0x68` | Blocking state |
| `Interface+0xDC` | Dialog or interface-specific state |

The central dispatcher is at `0x45ABC0`, published as `Game::RunRaceFlow`. Its receiver in `ECX` is the `FrontEnd` object.

### Result codes

| Code | Destination or action |
|---|---|
| `0x00` | Initial entry to the starting grid |
| `0x06` | Exit the application |
| `0x08` | Intro or corresponding front-end return |
| `0x10` | Leave the race flow |
| `0x11` | Restart the loaded race |
| `0x12` | Start replay playback |
| `0x13` | Leave the race or event |
| `0x14` | Enter the driving interface |
| `0x15` | Normal race results |
| `0x16` | End-of-race menu |
| `0x17` | End replay playback in the replay interface |
| `0x18` | Unload and reload the race |
| `0x19` | Tournament-related return |
| `0x1A` | Hot Pursuit return |
| `0x1B` | Championship return |
| `0x1C` | Cop versus Perp results |
| `0x1D` | Network-related return |

The meaning of a result depends partly on the interface that receives it. An unhandled `0x17` reaching the outer dispatcher follows its default path.

A normal race passes through `0x00`, `0x14`, `0x15` and `0x16`. The player can then restart, enter a replay or return to the front end.

The outer game flow may translate `0x13` according to game mode and race type.

## Restart and reload

### Restart

Result `0x11` resets the currently loaded level.

`Sim::ResetLevel` at `0x4CF650` calls the input helper at `0x532A10`, `Game::ResetLevel` at `0x53A470` and `Sim::ResetClocks` at `0x4CFF50`.

A restart resets race progress, vehicle positions, controls, much of the AI state, pursuits, clocks, the starting grid and cameras.

### Reload

Result `0x18` causes a more extensive shutdown and reload.

This matters for changes to vehicle models, paint resources, physics files, derived physics values, sound banks and participant configurations.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can restart and leave a race through the native game flow. Garage changes generally take effect when the next race starts from the main menu.

## Game modes and race classes

`GR+0x94` holds the game mode. `GR+0x98` holds the race type.

### Game modes

| ID | Mode | Menu callback |
|---:|---|---|
| 0 | Quick Race | `0x47AE20` |
| 1 | Single Challenge | `0x47AE90` |
| 2 | Hot Pursuit | `0x47AEE0` |
| 3 | Top Cop | `0x47AF00` |
| 4 | Championship | `0x47AF20` |
| 5 | Multiplayer | `0x47AF40` |

The menu registers these callbacks at `0x47B1C0`. The test at `0x5361F0` groups modes 2–4 as career modes.

### Race types

The base race vtable is at `0x6648E8`, published as `Class_006648e8::vftable`. It contains at least 48 virtual entries.

Some of the less common class descriptions remain provisional.

| Internal ID | Race type or behaviour | Vtable |
|---:|---|---|
| 0 | Single race | `0x664A98` |
| 1 | Lap Knockout | `0x6645E0` |
| 2 | Tournament | `0x6649B0` |
| 3 | Time trial | `0x664C18` |
| 4 | Speed trap or quota behaviour | `0x664828` |
| 5 | Free Run | `0x664460` |
| 6 | Cop versus Perp | `0x664220` |
| 7 | Timed pursuit or race event | `0x6646A0` |
| 8 | Generic race | `0x6642E0` |
| 9 | Event decided by the first arrest | `0x664760` |
| 10 | Quota Challenge | `0x664828` |
| 11 | Timed police event | `0x664158` |
| 12 | Timed event | `0x6643A0` |
| 13 | Another timed event variant | `0x664520` |

IDs 4 and 10 share an implementation.

### Selected virtual methods

| Vtable offset | Base function | Purpose |
|---|---|---|
| `+0x00` | `0x4FE490` | Update the race |
| `+0x08` | `0x4FD440` | Finalise results |
| `+0x0C` | `0x4FD1E0` | Schedule the end |
| `+0x10` | `0x4FE4B0` | Check the end condition |
| `+0x14` | `0x4FE270` | Calculate positions and awards |
| `+0x18` | `0x4FDF40` | Evaluate event criteria |
| `+0x1C` | `0x4FBD90` | Count participants |
| `+0x20` | `0x4FBCD0` | Initialise ranking criteria |
| `+0x38` | `0x4FCE00` | Build participant slots |
| `+0x3C` | `0x4FBD60` | Initialise the race |
| `+0x44` | `0x4FBC40` | Reset participant and lap data |
| `+0x48` | `0x4FBD10` | Reset race state |
| `+0x58` | `0x5005B0` | Read race time |
| `+0x64` | `0x4FF340` | Check for unfinished human participants |
| `+0x74` | `0x4FE670` | Check whether a participant is racing |
| `+0x78` | `0x4FEBC0` | Register a lap |
| `+0x7C` | `0x4FEE00` | Register an arrest |
| `+0x80` | `0x4FEF20` | Register an escape |
| `+0x88` | `0x4FBB90` | Copy the race |
| `+0x8C` | `0x4FF490` | Check whether points are enabled |
| `+0xA0` | `0x5008C0` | Read remaining time |
| `+0xA8` | `0x5003E0` | Read participant position |
| `+0xB4` | `0x500660` | Check the final lap or approach to the finish |

## Game rules

`GameRules::GameRules` at `0x5350E0` constructs one of the largest central objects in the game.

| Offset in `GR` | Meaning |
|---|---|
| `+0x8C` | Replay active |
| `+0x90` | Simulation seed |
| `+0x94` | Game mode |
| `+0x98` | Race type |
| `+0xA8` | Regular participant count |
| `+0xAC` | Number of AI police cars |
| `+0xB0` | Number of human players or views |
| `+0xB4` | AI racer count |
| `+0xB8` | Traffic car count |
| `+0xBC` | Opponent vehicle class |
| `+0xC0` | Difficulty |
| `+0xC8` | Traffic setting |
| `+0xCC` | Vehicle slot for view 0 |
| `+0xD0` | Vehicle slot for view 1 |
| `+0xD4` | Allow pursuits of AI racers |
| `+0xDC` | Track ID |
| `+0xE0` | Direction |
| `+0xE4` | Lap count |
| `+0xE8` | Number of races |
| `+0xEC` | Night option |
| `+0xF0` | Weather option |
| `+0xF4` | Police enabled |
| `+0xF8` | Participant slots |
| `+0x908` | Options block |
| `+0x9B8` | First driver profile |
| `+0x1910C` | Option pointer table |
| `+0x19208` | Current event ID |

`GameRules::GetOption` at `0x536270` uses the internal option lookup table.

### Participant counts

The regular participant count combines human players, AI racers and AI police cars. Traffic is managed separately.

| Configuration | Typical allocation |
|---|---|
| Without police | Up to eight racers in total |
| With police | Usually up to six racers in total |
| AI police | Up to eight regular officers |
| Regular participants | Often limited to 12 in total |
| Traffic enabled | Usually four additional vehicles |

These are normal race configurations. The underlying arrays have separate [capacity limits](04-vehicles.md#capacity-limits).

## The active race

`[G+0x5C]` gives the race manager. Its `+0x04` field points to the live race and `+0x08` holds a second race instance used for results.

| Offset in `R` | Meaning |
|---|---|
| `+0x0000` | Vtable |
| `+0x0004` | Ranking criteria |
| `+0x002C` | Results finalised |
| `+0x0034` | Mode-specific time limits |
| `+0x00A4` | Tables with the points for each award |
| `+0x0248` | Participant records |
| `+0x5EE8` | Position matrix by lap and participant |
| `+0x8468` | Positions awarded per lap |
| `+0x85F8` | Calculated result ranks |
| `+0x8658` | Medals and event evaluation |
| `+0x86B8` | Versus points |
| `+0x8718` | Remaining versus rounds |
| `+0x8721` | Points enabled |
| `+0x8724` | Scheduled end tick |
| `+0x8728` | Race time at completion |
| `+0x872C` | Best human lap time |
| `+0x8730` | Completion counter |
| `+0x8738` | Game mode |
| `+0x873C` | Race type |
| `+0x8744` | Start of class-specific fields |

The scheduled end tick is `-1` while no end has been scheduled.

## Progress and lap registration

### Physical progress

The racer entity tracks its position on the route.

| Offset | Meaning |
|---|---|
| `E+0x234` | Remaining route distance, on a circuit only to the end of the current lap |
| `E+0x238` | Physical lap counter |
| `E+0x23C` | Highest lap reached travelling forwards |
| `E+0x240` | Live position |
| `E+0x254` | Finished |

The physical lap counter starts at `-1`. The first crossing of the start line advances it to zero.

On a circuit the remaining distance starts again at every crossing of the line. The distance to the finish of the whole race is therefore:

`E+0x234 + (laps−1−E+0x238) × routeLength`

The number of laps is at `GR+0xE4`. The length of the route is stored in the driving graph at `graph+0x41E0`, where the graph starts at `A+0x04` for graph index 0. A value of `-1.0` means that the graph has no length.

**Tested in the game.** A rule meant for the last 2 km of a race took effect at the end of the first lap when it used `E+0x234` alone.

### Official participant records

Each participant has a separate record at `R+0x248+slot×0x3DC`.

| Offset in `P` | Meaning |
|---|---|
| `+0x004` | Slot index |
| `+0x008` | Best lap time |
| `+0x00C` | Last registered lap |
| `+0x010` | Completed laps |
| `+0x01C` | Arrests made |
| `+0x020` | Times arrested |
| `+0x024` | Successful escapes |
| `+0x038` | Cumulative lap times |
| `+0x1C8` | Positions by lap |
| `+0x370` | Knockout elimination order |
| `+0x374` | Arrest or elimination time |
| `+0x37C` | Police resources used |
| `+0x3A8` | Finish time |
| `+0x3AC` | Arrested or temporarily excluded |
| `+0x3AD` | Additional inactive state |
| `+0x3AE` | Network-related exclusion |
| `+0x3B0` | Participant type |
| `+0x3B4` | Points earned, five sums |
| `+0x3C8` | Number of awards, five counts |

Changing the live position alone cannot guarantee a win. The results system uses the official participant records.

### Detecting a lap

`Racer::UpdateRaceProgress` at `0x4C2C20` compares the old and new remaining distances.

On a circuit, a change from below 10% of the route length to above 90% indicates a forward crossing of the line. The reverse transition can reduce the physical lap counter.

Previously registered lap results remain in the official records.

An unknown previous distance of `-1.0` tells the game to establish a new reference. This prevents a teleport from the last section to the first from registering a false lap.

**Tested in the game.** [HP2Menu's teleport controls](https://github.com/lucylicious23/HP2Menu) use this behaviour.

### Registering a lap

The base method at `0x4FEBC0`, `Class_006648e8::vf30`, receives the slot, lap and race time in ticks.

It checks the configured lap count, track type, validity of the lap, previous registrations, finishing order and the race class's completion rules.

For a registered lap numbered `lap`, the position entry is at:

`R+0x5EE8+4×(24×(lap−1)+slot)`

The first driver receives position zero internally.

The race object has space for 100 lap entries. The offline logic can already schedule an end when lap 99 is reported.

## Results

The game considers eliminations, arrests, completed laps, finish times and the comparison rules of the race class.

| Address | Function or action |
|---|---|
| `0x5006C0` | `Race::FinishParticipant` |
| `0x502D30` | `RaceManager::CloneRaceForResults` |
| `0x4FD560` | `Race::BuildResults` |
| `0x4FFF70` | `Race::EstimateRemainingTimes` |
| `0x4FE270` | `Race::ComputeResults` |
| `0x503790` | `RaceParticipant::HasFasterFinishTime` |

**Tested in the game.** The [instant win feature](https://github.com/lucylicious23/HP2Menu) reports missing laps with projected times through the original lap and result processing. Its confirmed scope is normal races.

Live lap changes, difficulty changes and instant loss have also been tested.

## Points

Every participant has an account of five sums and five counts. `0x503290` adds an award to a sum and raises its count by one. `0x503270` reads a sum.

| Index | Award | Paid by | Amount from |
|---:|---|---|---|
| 0 | Finishing place | `Race::BuildResults` | `0x5393E0(place, difficulty)` |
| 1 | Leading a lap | `0x4FEBC0` | `0x539540(difficulty)` |
| 2 | Escape from a pursuit | `0x4FEF20`, in the versus class `0x4F9840` | `0x5394F0(level, difficulty)` |
| 3 | Medal bonus | `Race::BuildResults` | – |
| 4 | Arrest in a timed police event or a speed trap race ("Tickets Issued") | `0x4FA1C0`, `0x4FB470` | `0x539590(difficulty)` |

The amounts are plain numbers in the race object. `0x539230` fills the tables at `R+0xA4` when the object is constructed.

| Award | Easy | Medium | Hard |
|---|---:|---:|---:|
| First place | 1000 | 1500 | 2000 |
| Second place | 750 | 1000 | 1500 |
| Third place | 500 | 750 | 1000 |
| Leading a lap | 50 | 75 | 100 |

`0x4FE810` decides whether a race pays points at all. Split screen, network sessions and mode 5 do not, and the race itself can switch them off through `R+0x8721`.

An escape is reported by `ChaseManager::UpdateActiveChase` at `0x4AC0D0` as soon as `AIChase::UpdateEscapeTimer` returns 2.

### From the race to the profile

1. During the race the counter in the HUD adds up all five sums. It is a `HudText` of type 7 (`+0x140`), handled in `HudText::UpdateRaceValue` at `0x475970`. When the total differs from the last one at `+0x84`, the text flashes.
2. `Race::Finalize` copies the race with `RaceManager::CloneRaceForResults`. `Race::BuildResults` then works on the copy at `raceManager+0x08` and adds the points for the finishing place there.
3. `Race::ApplyProfileRewards` at `0x4FF5C0` adds the sums to the NFS points of the profile, and to separate totals for the race type and the game mode.
4. The reward page at `0x488FF0` lists the sums with their counts.

NFS points buy cars and tracks. The text table also contains "Bonus Points" (`0x5CF`), which the reward page never shows.

### Points on the PlayStation 2

The PlayStation 2 version pays for far more and in larger amounts. Its table is at `0x2FBBF0`.

| Event | Points |
|---|---:|
| Finish in first, second, third place | 10000, 5000, 2500 |
| Taking a place for the first time, first to seventh | 5000, 2000, 1000, 750, 500, 250, 100 |
| Escape | 2000 |
| Clean lap | 2000 |
| Leading the first lap, any other lap | 1500, 1000 |
| Clean fifth of a point-to-point race | 500 |
| Dodged roadblock | 500 |
| Top speed | 1000 |
| Jump | 250 per second in the air |

Wrecking a police car pays nothing.

**Derived from the code. The awards, the copy and the transfer to the profile were checked by running the game's own functions outside the game.**

## Free Run

Free Run is an existing race type.

| Property | Value |
|---|---|
| Race type | 5 |
| Vtable | `0x664460` |
| Front-end setup | `0x46C150` |
| Constructor | `0x4F9EB0` |
| Race update | `0x4F9E90` |
| Opponents | 0 |
| Laps | 100 |
| Traffic | Player selection |
| Police | 0 |
| Races | 1 |
| Ordinary race points | Disabled |

`FrontEnd\gui\lists.ini` contains `kTxtFreeRun` in the Single Challenge selection and race type mapping.

The Free Run class largely waits for a scheduled end.

### Free roam on other race types

The branch at `0x4C2CDB` can skip subsequent lap and finish processing inside `Racer::UpdateRaceProgress`.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can keep a race running on sprint tracks.

The AI still follows its original route. At the end of an open graph, an opponent can fall back to its current edge, hit a barrier and enter a repeated recovery cycle.

Some tracks contain further visible or driveable geometry beyond the normal finish. One observed route continued to a tunnel with another invisible barrier.

**Not confirmed.** A complete free-roam mode with suitable AI turning behaviour and independent police rules remains unfinished.

## Career events

The examined career files are:

- `FrontEnd\Championship.ini`
- `FrontEnd\Hot Pursuit.ini`
- `FrontEnd\Top Cop.ini`

Each contains 33 numbered event sections, giving 99 configured records. This does not establish that every record is accessible from the released interface.

An event describes its position in the tree, branches, race type, track, allowed cars, targets, rewards and traffic.

For example, the first examined Hot Pursuit event selects the Elise, track 2, one lap and no opponents. Its time targets are 330, 300 and 270 seconds. Its rewards are 150, 450 and 1,500 points.

### Temporary event layout

The loader at `0x49A330` builds records of `0x260` bytes.

| Offset | Meaning |
|---|---|
| `+0x000` | Bronze branch |
| `+0x004` | Police-dependent initial state |
| `+0x008` | Arrest criteria |
| `+0x014` | Lap time criteria |
| `+0x020` | Race time criteria |
| `+0x02C` | Position criteria |
| `+0x038` | Tournament positions |
| `+0x044` | Tournament points |
| `+0x050` | Rewards |
| `+0x05C` | Translated race type |
| `+0x060` | Opponent count |
| `+0x064` | Opponent class |
| `+0x068` | Opponent strength |
| `+0x06C` | Objective text ID |
| `+0x070` | Police intensity |
| `+0x074` | Number of races |
| `+0x078` | Event title |
| `+0x07C` | Time limit |
| `+0x080` | Roadblock allowance |
| `+0x084` | Helicopter allowance |
| `+0x088` | Backup allowance |
| `+0x08C` | Traffic |
| `+0x090` | Up to eight race configurations |
| `+0x170` | Number of allowed cars |
| `+0x174` | Allowed model IDs |
| `+0x1D4` | Number of specified opponent cars |
| `+0x1D8` | Opponent vehicle list |
| `+0x23C` | Parent node |
| `+0x240` | Branch nodes |
| `+0x248` | Navigation nodes |
| `+0x258` | Availability and progress |

The persistent event records in a profile have a different stride of `0x270` bytes.

### Race type translation

| `m_raceType` | Internal race type |
|---:|---|
| 0 | 0 |
| 1 | 0, fallback |
| 2 | 1 |
| 3 | 2 |
| 4 | 3 |
| 5 | 0, fallback |
| 6 | 7 |
| 7 | 0, fallback |
| 8 | 9 |
| 9 | 10 |
| 10 | 0, fallback |
| 11 | 12 |
| 12 | 5 |
| 13 | 8 |
| 14 | 0, fallback |
| 15 | 11 |
| 16–17 | 0, fallback |

The first Hot Pursuit example therefore uses internal race type 7.

### The `-opentree` switch

The flag `g_arg_opentree` is at `0x83A69C`.

`TreeEventDlg::vf31` at `0x498240` checks the selected event's availability at `+0x258`. The switch allows the normal lock check to be skipped.

**Derived from the code.** The corresponding [HP2Menu feature](https://github.com/lucylicious23/HP2Menu) remains untested. Starting an event does not establish how to edit its persistent career progress.

## Profiles and unlocks

The driver profiles are embedded in `GameRules`.

`Profile = GR+0x9B8+playerIndex×0xC3A8`

Each profile occupies `0xC3A8` bytes.

| Offset | Meaning |
|---|---|
| `+0x0000` | Driver name, 26 bytes |
| `+0x1C48` | NFS points |
| `+0x1C4C` | NFS points by race type |
| `+0x1C84` | NFS points by game mode |
| `+0x1CA0` | Vehicle unlocks |
| `+0x1D26` | Track unlocks |
| `+0x1D56` | End of the identified track unlock area |

### Vehicle unlocks

The identified vehicle unlock area contains `0x56` bytes.

| Group | Unlock index |
|---|---|
| Base model | `modelId` |
| NFS Edition | `0x26+modelId` |
| Police version | `0x3E+modelId` |

The vehicle catalogue identifies an NFS Edition through `VehicleInfo+0x400` and a police variant through `VehicleInfo+0x434`.

### Track unlocks

The track area contains 12 groups of four entries. `TrackInfo+0x20` supplies the associated prices.

### Event restrictions

`Event::Start` at `0x497FC0` processes the allowed vehicles for an event. This uses a separate field at `VehicleInfo+0x18`.

An unlocked car can therefore remain unavailable in a particular career event.

**Tested in the game.** The [profile editor](https://github.com/lucylicious23/HP2Menu) changes NFS points, base model unlocks, NFS Editions, police cars and tracks. Making police cars available in every event has also been tested.

## Savegames

The examined savegame format occupies `0xC460` bytes, or 50,272 bytes.

`Profile::ChdirToProfileDir` at `0x53A5F0` determines the profile directory. The normal save location is under the user's Documents folder in `EA Games\Need For Speed Hot Pursuit 2`.

| File offset | Size | Contents |
|---|---:|---|
| `0x0000` | `0xC3A8` | Driver profile |
| `0xC3A8` | `0xAC` | Options |
| `0xC454` | 4 bytes | Additional or reserved field |
| `0xC458` | 4 bytes | Checksum |
| `0xC45C` | 4 bytes | Final status area |

The writer sets a status byte at `+0xC45C` and calculates a checksum over the prepared data. It then writes the expected file size.

The loader validates the save and transfers the accepted profile state back into `GameRules`.

### Native save functions

| Address | Purpose |
|---|---|
| `0x536750` | Construct the save object |
| `0x536B40` | Copy a player's profile and options |
| `0x537180` | Copy the profile block |
| `0x536AD0` | Write the save |
| `0x536710` | Destroy the save object |
| `0x5368B0` | Load and validate a save |
| `0x536BA0` | Apply a loaded profile |
| `0x447E00` | Autosave |
| `0x53A5F0` | Find the profile directory |

The result interfaces contain autosave calls at `0x488B66` and `0x48B6B1`.

**Tested in the game.** Exiting the application alone does not reliably save changes to the current profile. Explicit saving and profile backups work through [HP2Menu](https://github.com/lucylicious23/HP2Menu).

**Not confirmed.** Restoring a backup through the main-menu implementation remains untested.

[Handbook](README.md) · [Previous: Time and simulation](02-time-and-simulation.md) · [Next: Vehicles](04-vehicles.md)
