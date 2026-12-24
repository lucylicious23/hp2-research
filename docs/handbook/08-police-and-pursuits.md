# 8. Police and pursuits

## Contents

- [Police management](#police-management)
- [Configuration](#configuration)
- [Officer states](#officer-states)
- [Radar and detection](#radar-and-detection)
- [Immunity](#immunity)
- [The pursuit object](#the-pursuit-object)
- [Pursuit levels](#pursuit-levels)
- [The escape countdown](#the-escape-countdown)
- [Threat radius](#threat-radius)
- [Arrests](#arrests)
- [Damage to AI fugitives](#damage-to-ai-fugitives)
- [Pursuit tactics](#pursuit-tactics)
- [Backup](#backup)
- [Roadblocks](#roadblocks)
- [Spike strips](#spike-strips)
- [Helicopters](#helicopters)
- [Police stun](#police-stun)
- [Taking one officer out of a pursuit](#taking-one-officer-out-of-a-pursuit)
- [Playing as a police officer](#playing-as-a-police-officer)

## Police management

The police system combines individual officers, shared pursuits, global management and specialised roadblock, spike strip and helicopter systems.

The active race class evaluates the result.

| Resource | Identified capacity |
|---|---:|
| Shared pursuits | 2 |
| Officers per pursuit | 3 |
| Regular police references | 8 |
| Roadblock police references | 4 |
| Helicopter references | 2 |
| Helicopter projectile references | 5 |
| Spike strips | 2 |
| Shared roadblock reservation | 1 |

### `ChaseManager`

The global manager, `g_chaseManager`, is at `0x703348`.

| Offset | Meaning |
|---|---|
| `+0x00` | Regular police pointers |
| `+0x20` | Roadblock police pointers |
| `+0x50` | Regular police count |
| `+0x52` | Roadblock police count |
| `+0x58` | Active pursuit count |
| `+0x80` | Available roadblock location count |
| `+0x84` | Roadblock location list |
| `+0x94` | Owner of the roadblock reservation |

`ChaseManager::Update` at `0x4ABB20` manages speed traps, available officers and current pursuits.

The examined configuration uses `initialSpawnDelay=30`, equivalent to 1,800 simulation ticks.

The normal initial target is one active speed trap. A human `PlayerCop` can reduce it to zero.

A police force of several cars therefore need not have several officers waiting visibly on the road at the same time.

**Derived from the code.** `SpeedTrapManager::SelectLocation` at `0x4AF800` looks for a place ahead of a racer who is not being pursued. While every racer nearby is in a pursuit, no officer is posted. A player who is already pursued therefore does not meet parked officers who join in. Reinforcements come through [another path](#backup), from behind.

### Which races get police

`Race::CountParticipants` at `0x4FBD90` is slot 7 of the race class tables. It reads the police option at `GameRules+0xF4`. If the option is set, the number of officers is `min(8, 12 − humans − opponents)`. `Race::BuildCopSlots` at `0x4FCE00` makes the last two of them roadblock officers. A field of seven opponents is reduced to five.

| Mode | Officers | On patrol | For roadblocks |
|---|---:|---:|---:|
| Free Run, no opponents | 8 | 6 | 2 |
| Race with five opponents | 6 | 4 | 2 |

Free Run never has police because its screen, `FreeRunScreen::vf14` at `0x46C150`, always writes zero to that option.

| Race class | Table entry of slot 7 |
|---|---|
| Free Run | `0x66447C` |
| Single race | `0x664AB4` |

The upper limit of 12 comes from the [model pool](04-vehicles.md#the-model-pool-is-the-first-limit). `ChaseManager` itself has more room: `0x4ABAA0` registers up to eight patrol officers and `0x4ABAE0` up to four roadblock officers. The developer switch `-aicops` sets the number directly.

The share of two roadblock officers appears in two places. The model selection at `0x4FC3E0` has it at `0x4FC44A` and `0x4FC44D`, `Race::BuildCopSlots` at `0x4FD062`.

A pursuit accepts at most three officers. The list is `AIChase+0x1C`, its count is at `+0x28`, and about a dozen functions use it.

Setting the option only while this function runs is enough to give these modes the normal police force, without changing the player's own selection.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) uses this path. Free Run and single races get their police, and an arrest in Free Run works. With the enlarged model pool, a force of twelve officers also works, eight on patrol and four for roadblocks.

## Configuration

Two main files control police behaviour.

| File | Main responsibilities |
|---|---|
| `AI\racetune.ini` | Radar, arrests, threat radius, driver tuning, immunity and fugitive damage |
| `AI\AIChaseDefs.ini` | Pursuit duration, spawning, backup, roadblocks, helicopters, projectiles and stun |

The difficulty-dependent loader is at `0x4C84F0`. The cop and fugitive settings come from the relevant `*_CopMode` sections.

`AIChase::LoadChaseDefs` at `0x4ACBE0` reads the second file.

### Hidden roadblock settings

| Key in `[roadblock]` | Default | Meaning |
|---|---:|---|
| `freezeCops` | 0 | Affects police activity and distance decisions |
| `startPursuitLevel` | -1 | Overrides the input to the pursuit level selection |
| `startPursuitStrategy` | -1 | Supplies a strategy value that later selection can overwrite |
| `spikestripSize` | 1.0 | Spike strip size |
| `fudgeSpacing` | 0.2 | Additional spacing |
| `secondsMinBackupWait` | 10 | Minimum backup wait |
| `secondsMaxBackupWait` | 15 | Maximum backup wait |

**Derived from the code.** These INI keys have identified readers. Their effects have not all been tested through edited configuration files.

### Freezing the police

`g_chase_freezeCops` at `0x70319C` influences several police distance and idle decisions.

Relevant paths include `0x4A9890`, `0x4A98C0`, `0x4ADF90` and `0x4AF450`. The radar routine itself has no direct read of this flag.

The same flag can also affect ordinary AI racers through the branch at `0x4C39B6`.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can freeze police separately from other racers, change live police tuning and hold a pursuit at a selected level.

The separate implementation intended to keep a larger set of police values fixed across resets remains untested.

## Officer states

`AICop` occupies `0x784` bytes and has vtable `0x6625B0`.

`CopAI::GetStateName` at `0x4A9030` supplies the original state names. `CopAI::GetEventName` at `0x4A90B0` supplies event names.

The current state is stored at `AICop+0x23C`.

| ID | Original name | Meaning |
|---:|---|---|
| 0 | `Inactivated` | Inactive |
| 1 | `EnterSpeedTrap` | Move into a speed trap |
| 2 | `SpeedTrap` | Wait for a speeding racer |
| 3 | `Roadblock` | Form a roadblock |
| 4 | `pursuitAcceleration` | Accelerate into pursuit |
| 5 | `pursuit` | Active pursuit |
| 6 | `ticket` | Arrest or ticket |
| 7 | `PulloverAndWait` | Pull over and wait |
| 8 | `AwaitingReassignment` | Wait for another assignment |

The event system contains 13 identified events numbered 0–12.

Detection of a racer creates an event. A successful assignment to a pursuit causes the corresponding state change. An officer cannot normally begin pursuing a target without a valid pursuit object.

**Not confirmed.** Complete normal entry paths for states 4 and 8 have not been established.

## Radar and detection

### Speed trap locations

The surviving class names include `copSpawnLocationManager` and `copRoadblockLocationManager`.

| Address | Purpose |
|---|---|
| `0x4AFB60` | Build the speed trap location list |
| `0x4AF800` | Select a location for an officer |
| `0x4ABB20` | Update deployment |

A speed trap location record occupies `0x28` bytes.

The game selects an inactive regular officer and assigns an appropriate location. It can later reuse the same car elsewhere on the route.

`copSpawnDistanceThreshold=300.0` relates primarily to placement and deployment. Radar detection uses a separate range calculation.

### How long an officer waits

**Derived from the code and compared with recorded races.** A waiting officer does not stay for long. `AICop::UpdateSpeedTrap` at `0x4A98C0` takes him off the road again in two cases.

- The racer he waits for is still more than 300 m away (`copSpawnDistanceThreshold`), and 5 seconds have passed (`copBoredomThreshold`). Both values come from `AI\AIChaseDefs.ini`. The time is stored in ticks at `0x703064`.
- The racer he waits for has just passed him. The time does not matter then.

Before that the game looks for any player within 300 m. If there is one, the officer stays and the clock starts again. An officer who has just been passed by a computer opponent is therefore removed at once when no player is near.

A speed trap can lie 600 m ahead of the racer. To come within 300 m in 5 seconds he would have to average 216 km/h, so officers at distant traps are often gone before the racer arrives.

The PlayStation 2 version gives the officer 15 seconds (`0x22E798`), and after that he stays as long as a player is within 250 m (`0x22E838`). In one recorded race on that version, 2 of 26 waiting officers were removed.

### Detecting a speeding racer

`AICop::DetectSpeeder` at `0x4A9B00` requires a suitable officer state, automatic detection, no existing pursuit assignment and an eligible neighbouring racer.

The racer must be available for pursuit and outside the applicable immunity conditions.

| Address | Value | Meaning |
|---|---:|---|
| `0x699904` | 40 | Minimum radar radius |
| `0x69990C` | 60 | Forward limit in mph |
| `0x699910` | −15 | Reverse limit in mph |

The game multiplies the signed speed in m/s by 2.23699.

Radar range is the greater of 40 and `speedMph×Cop.Radar.time`.

A racer within range can trigger a pursuit when travelling above 60 mph, reversing below −15 mph or driving with a punctured tyre.

| Speed | Equivalent |
|---|---:|
| 60 mph | 96.56 km/h |
| −15 mph | −24.14 km/h |
| 10 mph | 16.09 km/h |

No line of sight is tested. An officer notices a racer behind a hill or a building as well. The range grows with speed: at 200 mph and a radar time of 2 seconds it is 400 metres.

### Radar time

| Difficulty | `Cop.Radar.time` |
|---|---:|
| Beginner | 1.0 |
| Intermediate | 1.5 |
| Advanced | 2.0 |

The game uses the numerical speed in mph directly in the distance calculation.

| Speed | Beginner | Intermediate | Advanced |
|---:|---:|---:|---:|
| 61 mph | 61 | 91.5 | 122 |
| 80 mph | 80 | 120 | 160 |
| 100 mph | 100 | 150 | 200 |
| 150 mph | 150 | 225 | 300 |
| 200 mph | 200 | 300 | 400 |

The signed speed means that reversing uses the minimum radius even when the reverse-speed condition is met.

### Collision detection

`AICop::OnCollision` at `0x4A9FB0` provides another way to start a pursuit.

A collision with a police car can initiate a chase independently of normal radar detection. This path also processes collision consequences during a pursuit and police stun.

`CarManager::UpdateActiveCars` at `0x41C430` calls virtual slot `+0x94` of the driver for every physically active car that has registered an impact. The argument describes the impact.

The record is part of the physics body, at `+0x25C`. `Physics::ResolveBodyPairImpulse` at `0x4D1290` and `Physics::ResolveWorldImpulse` at `0x4D08A0` fill it.

| Element | Body offset | Meaning |
|---:|---|---|
| 0 | `+0x25C` | Other body, 0 for the track |
| 1 | `+0x260` | Impulse |
| 12 | `+0x28C` | 1 track, 2 another body |
| 14 | `+0x294` | Mass of the pair, m1 × m2 / (m1 + m2). Against the track it is the mass of the car. |
| 15 to 17 | `+0x298` | Direction of the contact |

Element 1 divided by element 14 is therefore the speed at which the two bodies meet, not the speed the car loses. For a road sign that is the full speed of the car, although the car hardly slows down. The change of speed of the car itself is element 1 divided by its own mass at body `+0x20`.

`AICop::OnCollision` ignores walls and every vehicle other than its own target. The measurement itself is still available for them.

**Derived from the code.**

**Tested in the game.** As a measure of damage, the square of the speed that a police car itself loses works well. Nudges hardly count, and a crash at full speed decides. The speed at which the bodies meet does not work, because every road sign then counts like a wall. HP2Menu uses the square for police cars that can be wrecked.

## Immunity

### After a pursuit

| Difficulty | `Perp.gracePeriod` |
|---|---:|
| Beginner | 20 s |
| Intermediate | 15 s |
| Advanced | 15 s |

The pursuit end path at `0x4A8780` stores a timestamp in the target. The check at `0x4C2F10` uses that time to restrict a new pursuit.

A collision-related entry against a human racer has a separate shorter period of five seconds.

### Near the finish

The examined configuration sets `SecondsImmunityBeforeFinish=20`.

For a suitable near-finish candidate, detection compares remaining distance with the value at `C+0x740` multiplied by this setting.

If the product exceeds the remaining distance, the officer can skip detection.

**Not confirmed.** The exact meaning of `C+0x740` remains unresolved. The setting cannot yet be described as a guaranteed 20 seconds of immunity.

## The pursuit object

`g_chases` at `0x7030B0` contains two `AIChase` objects of `0x74` bytes each.

| Offset | Meaning |
|---|---|
| `+0x0C` | Planned additional officers |
| `+0x10` | Roadblock formation |
| `+0x14` | Helicopter requested |
| `+0x1C` | Up to three officer pointers |
| `+0x28` | Participating officer count |
| `+0x2C` | Target |
| `+0x30` | Assigned helicopter |
| `+0x34` | Current pursuit level |
| `+0x38` | Maximum level |
| `+0x3C` | Requested result |
| `+0x44` | Total duration |
| `+0x48` | Remaining duration |
| `+0x4C` | Last timer update |
| `+0x50` | Last threat contact |
| `+0x54` | Countdown hold threshold |
| `+0x58` | Pursuit phase |
| `+0x5C` | Result |
| `+0x60` | Roadblock location |
| `+0x6C` | Support already processed |
| `+0x70` | Helicopter activation tick |

### Pursuit phases

The dispatcher at `0x4ABDA0` processes five phases.

| Phase | Reconstructed name | Purpose |
|---:|---|---|
| 0 | `Inactive` | No pursuit |
| 1 | `Starting` | Initial pursuit setup |
| 2 | `Active` | Timer, threat, support and arrest |
| 3 | `Busted` | Process the arrest |
| 4 | `BustSequence` | Wait for the arrest sequence to finish |

The start function at `0x4A8660` initialises the pursuit. The transition at `0x4A8600` uses an initial threshold of 180 ticks, or three seconds.

An officer can already follow the player with flashing lights while the shared pursuit remains in phase 1.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can initiate a pursuit and call all available forms of support. The combined maximum deployment waits for an active pursuit before requesting resources that require phase 2.

### Leaving a pursuit

`AIChase` keeps up to three officers at `+0x1C` and their number at `+0x28`. No function removes a single officer. `AIChase::Finish` at `0x4A8780` releases all of them together.

Without any officers the countdown simply keeps running. An empty pursuit does not end by itself.

**Derived from the code.**

## Pursuit levels

`ChaseManager::BeginPursuit` at `0x4AAC10` selects the level in the normal pursuit path.

The selection at `0x4AAD35`–`0x4AAD8E` uses difficulty and the number of previous pursuits.

| Previous pursuits | Beginner | Intermediate | Advanced |
|---:|---:|---:|---:|
| 0 | 1 | 2 | 3 |
| 1 | 1 | 2 | 4 |
| 2 | 2 | 3 | 4 |
| 3 | 2 | 3 | 5 |
| 4 | 3 | 4 | 5 |
| 5 or more | 3 | 4 | 5 |

A non-human target always receives level 1. The branch at `0x4AAD15` skips the table for it. The game still counts the pursuits of AI racers, in `AIRacer::OnChaseJoined` at `0x4C2EC0`.

### `startPursuitLevel`

The hidden setting supplies a replacement input to this table. The game subtracts one from the supplied value.

For example, `startPursuitLevel=3` gives an input of two previous pursuits.

| Difficulty | Resulting level |
|---|---:|
| Beginner | 2 |
| Intermediate | 3 |
| Advanced | 4 |

### Pursuit duration

`AIChase::SetPursuitLevelDuration` at `0x4A8580` accepts levels 1–5.

| Level | Setting | Seconds | Ticks |
|---:|---|---:|---:|
| 1 | `pursuitLevel_1_Duration` | 30 | 1,800 |
| 2 | `pursuitLevel_2_Duration` | 30 | 1,800 |
| 3 | `pursuitLevel_3_Duration` | 45 | 2,700 |
| 4 | `pursuitLevel_4_Duration` | 45 | 2,700 |
| 5 | `pursuitLevel_5_Duration` | 45 | 2,700 |

The loader can read `pursuitLevel_0_Duration`, but the level setter rejects level zero.

## The escape countdown

`AIChase::UpdateEscapeTimer` at `0x4A8A70` maintains the remaining pursuit duration.

The displayed fraction corresponds to remaining ticks divided by total ticks.

The constant `g_chase_countdownHoldFraction` at `0x6998EC` is 0.2.

| Pursuit duration | Final 20% |
|---:|---:|
| 30 s | 6 s |
| 45 s | 9 s |

The global threat grace period at `0x703050` is normally 120 ticks, or two seconds.

When an officer threatens the target, the game updates the last threat timestamp. Below the hold threshold, recent threat contact can stop the countdown from decreasing.

The final part of the bar therefore behaves differently from the beginning. The player must leave the effective threat area and remain clear long enough for the grace period to expire.

The game can then reduce the remaining time to zero and award an escape.

### Special cases

The timer has additional handling for:

- A human officer pursuing an AI fugitive.
- An AI officer pursuing a car with a damaged tyre.

These cases can count as a continuing threat independently of the ordinary officer count.

A racer who has finished can receive a forced escape. The `-aicopswin` behaviour can convert an escape into an arrest.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can keep a pursuit running, force the police to win or cause an immediate escape or arrest.

## Threat radius

The threat classification routine is at `0x4C3160`.

| Difficulty | `Cop.Threat.radius` |
|---|---:|
| Beginner | 30 |
| Intermediate | 45 |
| Advanced | 60 |

The examined settings use `Cop.Threat.racePositionFactor=0.5` at all three difficulties.

The recovered calculation starts with the base radius. Where its denominator is non-zero, it multiplies the radius by approximately:

`1−(racePosition/denominator)×racePositionFactor`

The leader has position zero and receives the full radius. Drivers further back can have a smaller radius.

**Not confirmed.** The exact meaning of the denominator in every race context remains unresolved.

Three police ranges serve separate purposes.

| Radius | Purpose |
|---|---|
| Radar | Start a pursuit |
| Threat | Control escape countdown progress |
| Arrest | Determine whether a slow target can be arrested |

**Tested in the game.** The [3D police radius display](https://github.com/lucylicious23/HP2Menu) follows the observed police behaviour.

## Arrests

The active pursuit update at `0x4AC0D0` checks whether the target is slow enough and whether an officer is near enough.

| Condition | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| Arrest radius | 15 | 15 | 15 |
| Arrest speed | 10 mph | 10 mph | 10 mph |
| Arrest time | 3 s | 3 s | 3 s |

The speed setting is `Cop.Bust.speed`. The active caller converts the target's speed to mph before comparing it with the threshold, despite the unit suggested by the configuration comment.

### Number of arrests

`GameRules+0x8D8` holds the permitted number of arrests. `0x5035E0` counts them for each participant. `0x4FEE00` then compares the count with the limit. A human player above the limit is finished through `Race::FinishParticipant`, which ends the race for them. The arrest of an AI racer is never reported to the race (`0x4AC73A`), so AI racers drive on. In a lap knockout the game calls `Race::FinishParticipant` for AI racers as well. They then pull over and stay there.

The limit is 0 in the normal modes, so the first arrest ends the race.

A single race never looks at the limit. Each race type has a function table, and the entry at `+0x7C` handles an arrest. For the single race, at `0x664B14`, it points to `0x503EE0`. That function counts the arrest too, but finishes the player in any case. The generic race, the knockout and Free Run use `0x4FEE00` and its comparison. A higher limit therefore has no effect in a single race unless that entry is changed as well.

### Comparison with the PlayStation 2 version

EA Black Box made the PlayStation 2 version with its own engine. No code or data can be shared between the two, but the rules can be compared. The addresses refer to the European program `SLES_507.31`.

| Rule | PC | PlayStation 2 |
|---|---|---|
| Arrests until the race is over | 1 | Counted against a limit, three in play |
| Time below 10 mph beside a police car until the arrest | 3 s | 2 s (`0x22BEA0`) |
| Ten seconds after a puncture | The handbrake stays on | The player is arrested (`0x22BEA0`) |
| Flat tyres are repaired | After the arrest of an AI racer and when a race is set up | At the end of the arrest sequence (`0x225878`) |
| Distance of the officer for an arrest | 15 m | 10 m |
| Pursuit levels | 5 | 4 stars |
| Way out of a pursuit | A countdown of 30 to 45 s | None by time or distance, see below |
| Speed that starts a pursuit | 60 mph | 80 mph, within 45 m |
| Helicopter weapons | Barrels | Barrels, spike strips and rockets (`0x229678`, `0x1EAB70`) |

The ten seconds are therefore the same rule in both versions. In the PC version the car is stopped and the arrest is left to the police. In the PlayStation 2 version the arrest follows at once, the tyres are whole again afterwards, and the race goes on.

**End of a pursuit (`0x22C2D0`).** In the PlayStation 2 version neither time nor distance ends a pursuit, and wrecked police cars do not either. The police give up in one case only: the race has at least four laps, no more than 2,000 m are left, and the tyres are whole. They then leave the player alone until the finish. In every other race a pursuit lasts until an arrest or the finish.

**Stars.** The next star comes after 30, 20 and 40 seconds (`0x31C570`), multiplied by 0.5 to 1.0 depending on the length of the race (`0x229F70`). A collision can skip stars once per pursuit, as long as fewer than three are lit (`0x22ABA0`): hitting a police car makes it three, hitting any other car two. The other car must stand still or drive more slowly ahead of the player (`0x231118`). After an earlier arrest a pursuit begins with two stars (`0x22AFB8`).

A new star flies into its place (`0x17D130`, `0x23B5E0`). It starts 300 pixels to the left on a screen 640 pixels wide, four times as large and transparent, and arrives after 1.5 seconds. A lost star fades within one second and drifts 50 pixels up or down, in turn.

**Police cars (`0x225078`, `0x224A20`).** One car follows the player. From the second star on it can be two, but only with two racers or fewer in the race. When one is gone, the next is parked beside the road 10 seconds later, at least 250 m ahead. It joins when the player passes within 45 m.

**Damage to police cars (`0x228310`).** A single hit of 40, 60 or 75 tonne metres per second, depending on the difficulty, puts a police car out of action. Every police car weighs 1.5, 1.75 or 2 tonnes there, whatever the model (`0x31C5B8`), so the limits are a loss of 27, 34 or 38 m/s. A hit against another car counts one and a half times. Hits do not add up. A helicopter barrel reaches 37.5 at most, just below the lowest limit, and the barrels of a roadblock are only pushed aside, so barrels never wreck a police car.

**Manoeuvres of a police car (`0x22FF58`).** Within 40 m of its target a police car runs through a fixed set of states. The distances are measured from middle to middle along the road.

| State | What it does | Goes on when |
|---|---|---|
| Behind (`0x22F8D8`) | 6.5 m behind the target | After 3 s without contact, with a chance of 1/3, 1/2 or 1 by difficulty, if one side of the target has 3 m of road (`0x230248`) |
| Pull out (`0x22F1D8`) | 3 m to the free side, still behind | After 2 s |
| Beside (`0x22F398`) | Level with the target, 3 m to the side | As soon as it is ahead of the target's middle |
| Ram (`0x22F598`) | Swings over into the target and back within 1.75 s | After the push, back to beside |
| Overtake (`0x22FEE0`) | 1.1 times the target's speed | 6 m ahead |
| Block (`0x22FC20`) | Moves into the target's lane at 1.1 times its speed, then drives half its speed, and wants to stand still if the target is slower than 60 mph | The target has passed |

Without permission to ram the police car always overtakes. From the third star on it rams in 13 of 15 cases, and the second police car of a pursuit always does.

A push in the last quarter of the swing gives the target 7, 10 or 15 tonne metres per second by difficulty, and always 15 to other racers. Cars lighter than 1.3 tonnes get less of it, in proportion to their weight (`0x1D8318`).

`0x1A2110` turns these places into motion. Within 40 m the police car is given a wanted velocity: the target's speed plus one metre per second for each metre that is missing along the road, and 1.5 across it, or 10 while it rams. The PC version has the places, but neither the braking nor this kind of motion, see [places around the target](#places-around-the-target).

**How a police car moves (`0x1A1030`).** This is the greatest difference between the two versions. A police car there is not a car with tyres. It has a kind of movement of its own, called `CopMover`, one of seven that `0x131618` can choose from.

| Property | Value |
|---|---|
| Acceleration | 11.25 to 15 m/s² by model, times what is left to its top speed (`0x1A0EA0`) |
| Top speed | That of the target, less 4.5, 2.2 or 0 m/s by difficulty (`0x2B5808`) |
| Braking | Up to 40 m/s², reached after half a second |
| Across, within 40 m of the target | Up to 35 m/s², growing by 150 m/s³ |
| Across, on the road | No limit. The nose turns by up to 120 degrees per second (`0x1A1BD0`) and the car goes where it points |
| Aim | The point 20 m ahead on its route |
| Speed of the road | 1.15, 1.2 or 1.25 times the value stored with the road, by difficulty |

It sees the speed of the player 0.65 s late and the direction 0.25 s late (`0x1A2110`).

A police car therefore cannot skid. It becomes an ordinary car with physics as soon as something touches it or the ground drops away. It goes back after a tenth of a second in which all wheels are down, it turns by no more than one radian per second, and the nose is within 10 degrees of its course or it is slower than 40 mph (`0x22E578`). In the PC version a police car has the same tyres as any other car, which is why it so often loses control when it tries to stay close.

**Weight of police cars (`0x22DB20`, `0x31C5B8`).** When a police car is built, its mass and inertia are set to 1.5, 1.75 or 2 tonnes by difficulty, whatever the model.

**Pursuits of other racers.** At most two run at the same time, with one police car each, and they never end by themselves. A racer who crashes and is put back on the road, lies on the roof, gets stuck or drives on flat tyres for 10 seconds counts as arrested. After an arrest the dispatcher waits 11 to 67 seconds, depending on the length of the race, before it sends another car. One or two arrests in a race are common. In the PC version the escape countdown nearly always ends such a pursuit first.

**Map (`0x1BADE8`).** It shows every police car in a pursuit, whoever it is after, and also roadblocks and the start line, each as a bar across the road. Police cars that are parked or on patrol are not on it, and neither is the helicopter. The PC version filters them, see [the small map](11-rendering-and-effects.md#the-small-map).

**Roadblocks (`0x226478`, `0x24FB78`).** A roadblock is put together from a list of parts. The lists are at `0x31E938` to `0x31EA2C`.

| Order across the road | Used |
|---|---|
| gap, car, posts, car, gap | Always, without a strip |
| gap, strip, car, posts, car, or mirrored | Three of eight with a strip |
| gap, strip, car, car, or mirrored | Three of eight with a strip |
| car, strip, car, gap, or mirrored | One of four with a strip |

The posts fill the space between the two cars, one every three metres and ten at most. They never stand in front of the cars. Both cars stand at 45 degrees with their noses inwards (`0x24FB50`). A gap is 3.75 m wide at the first roadblock, then 3.5, 3.0 and 2.75 m, plus 0.5, 0 or −0.25 m by difficulty (`0x22CA78`).

The posts are called `CS_RoadBlock_Barrel` but weigh 10 tonnes each (`0x24F0A8`). They are anchored until a push reaches 0.75 tonne metres per second, which any car does. Such a push reaches the car only up to that limit (`0x221340`), and from then on the post is a loose body of ten tonnes with a friction of 0.25. The PC version has no model for them; its only loose road objects on every track are the helicopter's barrels (`Tbarrel1` to `Tbarrel5`, model `smokebar`) and the spike strips.

**Radio (`0x209FF8`, `0x20A2E8`, `0x20C770`).** The PlayStation 2 version does not queue lines, it holds a conversation. A state machine with 25 states knows which answer belongs to which line, and an answer always comes directly after its line. New messages wait in a ring of two; when it is full, they are dropped at once. The PC version sends a whole exchange (crackle, line, answer, crackle) into a stream queue, and only the free places in that queue limit it, so lines can come long after the event. `Speech+0x18` counts the pieces, not the messages. The [timetable of the conversation](12-audio-and-music.md#the-conversation-on-the-playstation-2) is in the audio chapter.

**Arrows for cars behind (`0x17C278`).** Triangles at the lower edge of the screen show every car less than 50 m away from the player that is behind the camera (`0x135280`), parked police cars included. Their place gives the side, their size the distance.

**Helicopter strips and roadblocks (`0x1E8040`).** The two are not coordinated. A strip can fall right in front of a roadblock.

**Radar (`0x2274A8`, `0x17BE70`).** The display shows the nearest police car ahead that is not in a pursuit, up to 250 m away. Neither the speed of the player nor a line of sight matters. Each of the ten segments stands for about 23 m. The first five are green, or yellow if the car belongs to a roadblock. The pause between two beeps falls from 0.46 s at one segment to 0.12 s at ten.

**Roadblocks.** They need the fourth star. A roadblock stands at least 600 m ahead, 8 seconds after the call (`0x22CC38`). After the player has passed it, the next call follows in 20, 15 or 10 seconds depending on the difficulty (`0x2BD320`). None is called while the player's tyres are flat.

**Helicopter (`0x229970`, `0x229678`).** A passed roadblock brings it with a chance of two in three, in a race of two laps always. It arrives about 15 seconds later and attacks for the first time after another 15 seconds. The pauses are then 12, 10, 8 and 6 seconds. It comes down from 150 m above the player (`0x1E8590`) and stays until the pursuit is over; no timer sends it home, unlike the 45 seconds of the PC version. The first attacks use barrels, singly or in pairs (`0x31A7C8`). Strips and rockets follow with the number of roadblocks, and only while the player's tyres are whole.

**Barrels that go off (`0x1BE778`).** An explosion pushes every car within 6 m, whoever has set it off. The push is 25 tonne metres per second within 3 m and falls to 10 at the edge (`0x3143D8`). The PC version only acts on the car that touched the barrel.

**Following the player (`0x22F8D8`, `0x1A2110`).** The first police car aims for a place 6.5 m behind the player, measured from middle to middle, the second for 13 m. It drives as many metres per second faster than the player as it is metres behind. `Cop.contentLagDistMax` allows 10 m in the PC version.

**A police car that falls behind (`0x22FF58`).** At 450 m of track distance it leaves the pursuit and returns to patrol. The pursuit itself goes on and another car can join.

**An overturned car (`0x22BEA0`).** Lying on its side or roof below 10 mph, the player is arrested at once. A police car in that position, or with a burst tyre, is out of action (`0x22DF88`).

**Loss of control (`0x13BB40`).** A barrel, a rocket or a car of a roadblock takes the throttle away and pulls the handbrake until the car is down to 20 mph. The limit is 3.5 seconds after a barrel or rocket and 5 seconds after a roadblock.

**Derived from the code** of the PlayStation 2 version. The four stars, the three arrests, the radar bar, the loss of control and the police cars that overtake, block and ram were also seen in play.

### Arrest sequence

| Address | Purpose |
|---|---|
| `0x4AC0D0` | Process the active pursuit |
| `0x4A8F20` | Compare speed with the arrest threshold |
| `0x4A8E90` | Update the arrest timer |
| `0x4A8F50` | Check timer expiry |
| `0x4A8C20` | Set the pursuit result |
| `0x4AC370` | Process the arrest |
| `0x4AC630` | Complete the arrest sequence |

The normal calculation first checks whether the absolute speed is below 10 mph. A nearby officer within the arrest radius can then contribute to the arrest timer.

The timer expiry check requires strictly more than 180 global simulation ticks.

The contact grace period at `0x703060` is normally 15 ticks, or 0.25 seconds.

**What the sequence leaves behind.** In the original the race of the player is over after an arrest, so nothing is put back. A mod that lets the race go on has to do it:

| Change | Place | Undo |
|---|---|---|
| All vehicles except the player are switched off | Entity `+0xD4` and rigid body `+0x2D8`, for all entries of the list at `0x7033E0` | Restore the values from before the arrest. Regular officers of the pursuit are released and stay off |
| The radio accepts no more messages | Queue limit at `Speech+0x1C` is 0 after radio event 7 | `Speech::vf05` at `0x523280`, which a restart of the race uses |
| Sirens are locked, engines are silent | Lock at `0x7F0D5C` | The same function |

Without this the player drives on alone: the opponents stand still, new police cars have no siren and the radio is silent.

**Derived from the code.** The missing opponents, sirens and radio were seen in the game.

The timer separately tracks the start of low speed, the last close officer contact, the current contact state and the speed condition. Brief contact loss and sustained separation can therefore have different effects.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supports normal arrests, a filling arrest bar without an arrest, and complete arrest prevention.

### Arresting an AI racer

The complete arrest path also exists for AI racers.

| Step | Address |
|---|---|
| The result is set to 1 | `0x4A8C20` |
| The racer receives it and selects driving mode 5 | `0x4C2EF0`, `0x4A7C60` |
| The car pulls over | `0x4A5A20` |
| Below about 0.22 m/s it changes to mode 4, stopped | `0x4A7C50` |
| The arrest is accepted | `0x4A85C0` |
| The arrest is processed. `Car::Reset` puts the car back on the road at 15.65 m/s, or 56 km/h | `0x4AC370` |
| The pursuit ends | `0x4AC6E0` |
| The racer is released: driving mode 0 and fresh tyres | `0x4BA1F0` |

The racer then simply drives on. The race does not hear of the arrest, because the branch at `0x4AC73A` reports it for human racers only. The rule functions behind that report, such as `0x5035E0`, work with any participant slot.

An arrest is rarely seen because AI racers do not slow down enough. `ChaseManager::BeginPursuit` at `0x4AAC10` also always gives them level 1, without backup, roadblocks or a helicopter. The byte `g_chase_aiRacerPursuitActive` at `0x70319A` allows only one pursuit of an AI racer at a time.

**Derived from the code.**

**Tested in the game.** Changing the branch at `0x4AAD15` from `75` to `EB` gives opponents the level of the normal table. They then reach higher levels, with roadblocks.

### Arrest of the player when the race goes on

For the player an arrest normally ends the race: when the number of arrests reaches the limit, the race is over. If a mod raises that limit, or uses a mode without one, the arrest scene leaves three things behind that nothing takes back.

| What stays | Where |
|---|---|
| Driving mode 4, stopped. Steering still works, throttle does not. | driver `+0x194` |
| The camera of the arrest scene | camera controller 6 |
| The cinema bars | shown and hidden by `0x45D9B0` |

The scene is running while the byte at `0x7033E4` is set. A mod can clean up when it goes from 1 to 0.

**Tested in the game.** The leftovers were seen in a free run with police. HP2Menu cleans them up this way.

## Damage to AI fugitives

`Perp` has an additional damage meter at `Perp+0x294`.

`Perp::OnCollision` at `0x4C0270` evaluates an impact against the relevant police vehicle. The recovered impact calculation uses the ratio of collision data elements 1 and 14.

Damage begins above a minimum impact. An impact reaching the maximum fills the meter. Intermediate impacts add a fraction proportional to their position between the two thresholds.

| Difficulty | Minimum impact | Maximum impact |
|---|---:|---:|
| Beginner | 2 | 30 |
| Intermediate | 5 | 30 |
| Advanced | 10 | 40 |

Reaching a damage value of one can produce an arrest.

Helicopter projectiles add damage through `0x4C01E0`. The examined `Perp.projectileDamage` value is 0.5.

**Not confirmed.** An equivalent damage meter for the normal human `AIPlayer` has not been established.

## Pursuit tactics

The individual officer's tactic is at `AICop+0x244`.

Values 1 and 7 occur in ordinary pursuits.

### Tactic 7

The calculation at `0x4ADF90` allows an officer to follow at a controlled distance.

The desired gap is the target's absolute speed multiplied by `Cop.contentLagTime`, plus `Cop.contentLagDist`, limited by `Cop.contentLagDistMax`.

| Setting | Examined value |
|---|---:|
| `Cop.contentLagDist` | 0.0 |
| `Cop.contentLagTime` | 1.0 |
| `Cop.contentLagDistMax` | 10.0 |

Other tactics can initially calculate a target point with no lag. The steering path also considers road direction, nearby cars and target movement.

### Speed of a pursuing officer

`AICop::ComputePursuitControls` at `0x4AE140` limits the speed an officer aims for.

| Situation | Limit |
|---|---|
| On the way to the target | The greater of the road speed of the driving path and 44.7 m/s (160 km/h) |
| Next to the target | The greater of the road speed and 1.1 times the target's speed |

An officer only has the engine of his own car. The game moves him closer without driving only when he is more than 250 metres away.

This explains why officers drop back behind a fast player. In a fast bend they keep to the road speed, in a tight one they arrive too fast, and on a straight their car has to be fast enough.

**Derived from the code.**

The lower limit is the comparison at `0x4AE88B` with the constant at `0x65DB6C`. It matters in tight bends. The road data does contain low speeds, down to 78 km/h in Alpine and 80 km/h in Tropics. Opponents keep to them, because `0x4C4330` has no such limit, and they also stop accelerating while they steer hard. Officers do neither.

**Measured in a recorded race.** In bends with a radius of 20 to 35 metres the player and the opponents drove about 75 km/h, police cars 107 km/h and at times more than 150 km/h. A police car left the road in the same hairpin in three laps.

### The way to the target

**Derived from the code.** `AICop::ComputePursuitRoute` at `0x4AD8D0` has `0x4BB120` search the shortest route over the road graph. The search joins either end of the officer's road with either end of the target's road and does not ask which way the two cars are driving. Near a fork the shortest route can lead back over the junction behind the officer, although the target is ahead. The officer then brakes and turns round.

In five recorded lap races on Parkland and Alpine this happened in 46 to 244 decisions per race.

### Places around the target

Within 10 metres (`AI+0x14A38`) and at nearly the same speed, a difference of less than 20 per cent, `0x4AE140` no longer aims at a point on the road. It picks one of several places around the target's car. The number of the place is at `Cop+0x244`.

| Number | Place | Chance |
|---:|---|---:|
| 2 | Beside the target, half a metre ahead | 1/3 |
| 3 | Straight in front of it, one metre between the bumpers | 1/4 |
| 4 | Level beside it | 1/6 |
| 5 | Beside it, one metre back | 1/4 |
| 6 | Straight behind it | Not drawn here |

Beside means half a metre between the two cars. If the target drives more slowly than 80 mph, place 5 becomes 2 and place 6 becomes 3, so the officer moves ahead.

A place is kept for 15 seconds (`Cop+0x250`). After the first 5 seconds the officer aims at the target's car itself instead, for 4 seconds at a time with half a second between (`Cop+0x248`, `Cop+0x254`). This is how officers ram in the PC version. There is no braking in front of the target; the wanted speed stays 1.1 times that of the target.

`AICop::vf55` at `0x4A9E00` leaves the target of the pursuit out of the obstacles an officer steers around. All other cars stay in.

**Derived from the code.**

### Strategy selection

The following table describes the ordinary strategy choices before resource checks and special overrides.

| Level | Strategy | Probability | Additional action |
|---:|---:|---:|---|
| 1 | 0 | 1/3 | None, tactic 7 |
| 1 | 1 | 1/3 | None, tactic 7 |
| 1 | 2 | 1/3 | None, tactic 1 |
| 2 | 0 | 1/3 | None |
| 2 | 1 | 1/3 | Delayed backup |
| 2 | 2 | 1/3 | None |
| 3 | 0 | 1/4 | Delayed backup |
| 3 | 1 | 1/4 | Roadblock |
| 3 | 2 | 1/4 | Helicopter |
| 3 | 3 | 1/4 | One immediate additional officer |
| 4 | 0 | 1/4 | One immediate additional officer |
| 4 | 1 | 1/4 | One immediate additional officer |
| 4 | 2 | 1/4 | Additional officer and roadblock |
| 4 | 3 | 1/4 | Additional officer and helicopter |
| 5 | 0 | 1/2 | Additional officer and helicopter |
| 5 | 1 | 1/2 | Additional officer and roadblock |

| Address | Selection |
|---|---|
| `0x4AAC10` | Start and lower levels |
| `0x4AB230` | Level 3 |
| `0x4AB3B0` | Level 4 |
| `0x4AB520` | Level 5 |
| `0x4CFDB0` | AI random selection |

`-helicoptersOnly` selects the helicopter branch in the level 3–5 strategy routines. Existing police involvement and other deployment conditions still apply.

The `startPursuitStrategy` setting can be copied into a strategy field before the subsequent random selection at `0x4AADC0` overwrites it.

**Not confirmed.** It is unreliable as a general strategy override and has not been established as a direct roadblock formation selector.

## Backup

The request method is at `0x4A8BB0`.

Backup uses police cars already prepared for the race. The construction path at `0x4CA0E0` creates a complete police entity and vehicle. Its `-1` argument can refer to role or viewport assignment.

Calling the constructor with `-1` does not provide a general live-spawn facility.

`ChaseManager::PositionBackupCops` at `0x4AD480` puts the new car onto the road 200 m behind the pursued car and gives it 44.7 m/s, or 100 mph, at once. A second car of the same call follows another 5 to 100 m away. The PlayStation 2 version does the opposite: there the next car stands parked ahead, see [the comparison](#comparison-with-the-playstation-2-version).

**Derived from the code.** **Seen in the game** as a police car that appears behind the player as soon as another one is gone.

### A pursuit without a police car

`ChaseManager::UpdateActiveChase`, `ProcessBust` and `EndChase` all work with a pursuit whose car count is zero. Only the radio does not: the call at `0x4AC110` leads to `0x526240`, which asks the first car of the pursuit for its position without a check. A mod that keeps a pursuit alive after the last car is gone has to skip that call.

**Derived from the code.**

### Waiting time

| Address | Default |
|---|---:|
| `0x703098` | 600 ticks, 10 seconds |
| `0x703094` | 900 ticks, 15 seconds |

The game chooses a random delay within the inclusive range.

The support check at `0x4A8B80` allows deployment when the scheduled time arrives or the remaining pursuit fraction falls below one half.

It also checks whether support has already been processed. The completed state is stored at `AIChase+0x6C`.

The loader reads `secondsMinBackupWait` and `secondsMaxBackupWait` in `[roadblock]`. The examined `secondsBetweenTryingForBackup` entry has no identified effective reader in this path.

**Tested in the game.** Direct requests for backup work through [HP2Menu](https://github.com/lucylicious23/HP2Menu).

## Roadblocks

| Address | Purpose |
|---|---|
| `0x4AF620` | Build the location list |
| `0x4AEC50` | Calculate location geometry |
| `0x4AF450` | Select a location |
| `0x4AB090` | Check deployment availability |
| `0x4ABED0` | Create the roadblock |
| `0x4AEDE0` | Position police cars |
| `0x4AEC10` | Clear a location |
| `0x4AC9A0` | Process the outcome |

Roadblock location records occupy `0x40` bytes. The location vtable is `0x66282C`.

### Location selection

The game prefers an available location at a suitable distance. On an open track, it tries to avoid locations behind the target.

The examined `Roadblock.playerDistance` value is 300. This is a preferred distance. The game can choose a nearer location if no better alternative exists.

**Seen in the game.** Shortly before the finish of a sprint race no distant location was left. The roadblock appeared 38 metres in front of a car at 167 km/h.

`ChaseManager::CreateRoadblock` at `0x4ABED0` and its callers handle a missing location cleanly. The selection can therefore return 0 instead of a location that is too close.

### Formations

| Formation | Police cars | Spike strip |
|---:|---:|---|
| 0 | 1 | Yes |
| 1 | 2 | No |
| 2 | 2 | Yes |

The formation is stored at `AIChase+0x10`.

The ordinary strategy availability check considers the existing reservation, available roadblock officers and a free spike strip.

This can make a formation without a strip depend on the general strip availability check. If resources are missing, the strategy can fall back to a helicopter.

The shared reservation owner is at `ChaseManager+0x94`, also available as `g_roadblockOwnerChase` at `0x7033DC`.

**Tested in the game.** Creating and clearing roadblocks and selecting formations work through [HP2Menu](https://github.com/lucylicious23/HP2Menu).

## Spike strips

`Spikestrip::Spikestrip` at `0x4C7050` creates an object of `0x140` bytes.

The manager searches loaded track objects for the prefix `spikestrip` at `0x4C77C0`. It manages two strips.

| Offset | Meaning |
|---|---|
| `+0xE8` | Availability |
| `+0x11C` | Associated roadblock location |

| Address | Purpose |
|---|---|
| `0x4C7A50` | Check availability |
| `0x4C7A80` | Reserve a strip |
| `0x4C7390` | Place the strip |
| `0x4AF090` | Calculate geometry and spacing |
| `0x4C7430` | Check wheel contacts |
| `0x4C2FC0` | Process the hit |

The contact calculation transforms the wheel positions and returns a bitmask of the wheels that crossed the strip.

The driver logic processes newly affected wheels, records the time, plays the puncture sound and applies tyre damage.

This allows a vehicle to cross a strip with only some of its wheels.

The strip is tested as a box, not as a line. The box is 0.25 metres longer at each end and 0.5 metres deeper on each side than the visible strip, plus the way of the wheel in the next 0.05 seconds. A wheel that passes next to the strip can therefore be punctured. In a run of the original function outside the game, a wheel 0.24 metres beside the end was still counted.

The driver logic asks for the contact 30 times a second, not 60. A mod that replaces the test with a line has to look 1/30 second ahead, or about half of the axles slip through at speed.

On the PlayStation 2 a wheel bursts when it crosses the middle line of the strip. A single burst tyre is enough to start the ten seconds until the arrest (`0x229288`, `0x22BEA0`). Neither the speed nor a police car nearby matters.

The contact test at `0x4C7430` requires the active flags at `+0xD4` and `+0xE8` and a value other than zero at `+0x11C`. It never reads the roadblock location itself. The accessors at `0x4C71F0` and `0x4C7210` return the fields `+0x34` and `+0x38` of that object, the edge of the driving path and the sample on it. The AI uses them to look for obstacles. A strip placed without the reference is visible but has no effect.

### Which cars are tested

`Racer::CheckSpikestripContact` at `0x4C2FC0` has only two callers.

| Car | Test |
|---|---|
| Player | `AIPlayer::vf40`, call at `0x4C14D2`, only during a pursuit |
| AI fugitive in police events | `Perp::vf40`, call at `0x4C0076` |
| AI opponent | None. `AIRacer::vf40` at `0x4C3990` contains no call. |
| Police car | None |

Opponents therefore drive over strips without damage. The reaction to a hit is present in their code, for 60 ticks after the time at `+0x250`, but nothing triggers it. They do see strips: `AIRacer::vf55` at `0x4C51F0` gives a strip a weight of −45 in the choice of the path. They often still [stay in the middle of it](07-ai-and-traffic.md#steering-around-obstacles).

A fugitive decides once per pursuit whether it avoids strips and roadblocks. The chance comes from `g_chase_perpEvadeRoadblock`: 25% for Beginner, 50% for Intermediate and 75% for Advanced. The result is at `Perp+0x290`. `Perp::vf55` at `0x4BFF70` ignores the obstacles when it is zero.

**Derived from the code.**

**Tested in the game.** When a mod calls the contact test for opponents too, strips burst their tyres. The tyres then stay flat, see [punctures](05-driving-physics.md#punctures).

### Placing strips freely

The examined configuration contains `fudgeSpace`, while the loader requests `fudgeSpacing`. The latter string is at `0x699DE4`.

**Tested in the game.** Individual punctures through the native damage path work. Suppression of existing strip effects has been observed, although the combined strip and helicopter attack suppression feature remains partly tested.

The long side of a strip is its local x axis. `0x4AF090` lines it up nose to tail with police cars that stand across the road. The pose of a car that drives down the road therefore puts the strip across it.

The contact function at `0x4C7430` works for every car if a mod calls it.

`TyreMask::Clear` at `0x4290A0` has two callers. One prepares a racer, at `0x4C2B04`. The other releases an AI racer after an arrest, at `0x4BA22C`. A police car therefore keeps a flat tyre for the rest of the race. The original does not need more, because strips never damage police cars. A mod that lets them do so has to repair the tyres when the game uses the car again.

While `+0x11C` is zero, the strip is visible but harmless. This allows a strip to fall from the air and to become active on the ground. The object at `+0xE4` is what is drawn. `0x433870` gives it the place of the body, and `0x444F20` a new place in the scene.

**Tested in the game.** A small substitute object at `+0x11C` makes a freely placed strip work. HP2Menu lays strips this way and lets the helicopter drop them. Police cars get flat tyres from them too.

## Helicopters

The helicopter manager is `g_helicopterManager` at `0x7031AC`.

### Functions

| Address | Purpose |
|---|---|
| `0x4B40C0` | Obtain the manager |
| `0x4B3D50` | Find helicopter and projectile resources |
| `0x4B12A0` | Construct a helicopter |
| `0x4B47E0` | Construct a projectile |
| `0x4B42B0` | Reserve a helicopter |
| `0x4ACB10` | Process a request |
| `0x4B1860` | Activate a helicopter |
| `0x4B2550` | Update flight |
| `0x4B3120` | Calculate the attack flight |
| `0x4B3AC0` | Check the drop conditions |
| `0x4B4AC0` | Activate a projectile |
| `0x4B4EE0` | Hit: spin and lift the car that was struck, start the explosion |
| `0x4B5030` | Update projectile lifetime and damage |
| `0x4B1CD0` | End the pursuit |

Relevant resource names include `helicopter`, `blades_main`, `blades_tail` and `Tbarrel`.

The `AIHelicopter` object occupies `0x6B4` bytes. The projectile object occupies `0x128` bytes.

### Flight height

The helicopter steers towards a point 3 metres below the road ahead (`+0x134`). Only one rule in `0x4B2040` keeps it in the air: at least 5.5 metres above the ground. It applies only while the height above ground at `+0x1E4` of the rigid body is greater than zero.

The rule is therefore skipped in two cases. Over places without a ground surface, such as closed shortcuts, the height is 0. Once the helicopter is below the ground, on a steep slope for example, the height is negative. In both cases it sinks into the ground.

**Derived from the code.** The helicopter diving into the ground was seen in the game.

### Helicopter layout

| Offset | Meaning |
|---|---|
| `+0x140` | Vehicle interface. Its second virtual function returns the rigid body |
| `+0x150` | Drop pattern |
| `+0x158` | Projectile index within a series |
| `+0x15C` | Reserved |
| `+0x15D` | Active deployment |
| `+0x160` | Completed drop series |
| `+0x17C` | Flight state |
| `+0x198` | Associated pursuit |
| `+0x674` | Scheduled end of deployment |
| `+0x67C` | Target reached sufficiently closely |
| `+0x680` | Earliest next drop |
| `+0x684` | Drop window open |
| `+0x688` | Calculated fall time |
| `+0x68C` | Additional vertical drop velocity |

The rigid body has the same layout as that of a car, with the position at `B+0x2A8`.

**Tested in the game.** HP2Menu places a camera under the helicopter this way.

### Activation

`AIChase+0x14` records the request.

| Setting | Seconds | Ticks |
|---|---:|---:|
| `helicopterActivationDelay` | 8.5 | 510 |
| `helicopterMaxFlightTime` | 45 | 2,700 |

The activation path uses the road-based spawn search at `0x4CD1B0`. The recovered placement includes an additional height of 5.5 units and an initial speed of about 44.703 m/s.

### Its own road network

The helicopter does not follow the roads of the race. It uses the second graph in `aipaths.dat`. The number of the graph is a global at `0x69A054` with the value 1, and only `AIHelicopter::vf15` at `0x4B4720` reads it.

This network has gaps. In Tropics it lies more than 100 metres beside some roads, and some of its paths do not join because their ends differ in height. The helicopter also always takes the nearest path (`0x4BB570` without the local search). Where it finds no way to its target, it keeps turning round.

**Seen in the game.** In a recorded race it lost the player 48 seconds after its arrival and then circled up to 1.2 kilometres away. No barrel fell after that.

**Reproduced offline.** Flown along the same recorded drive with the game's own code, it was more than 280 metres away for 15 to 88 percent of the time, depending on where it started.

With the value 0 it follows the road graph. The PlayStation 2 helicopter also follows the roads (`0x1E9150`) and drops its load from a height of 10 metres at most (`0x1E9398`).

### Approach

The helicopter must approach the target before attacking. The identified activation distance is 100.

### Independence from the police force

`HelicopterManager::Load` at `0x4B3D50` creates helicopters from objects of the track, in every game mode. The number of police cars plays no part.

`AIHelicopter::Activate` at `0x4B1860` takes a pursuit object but only reads its target racer at `+0x2C`. The later flight and attack code reads the same field. `AIChase::ReleaseHelicopter` at `0x4A8D00` uses the helicopter pointer at `+0x30`.

A small stand-in object with these two fields is therefore enough to fly a helicopter in a race without police. An end tick of zero at `Helicopter+0x674` removes the flight time limit. A race restart resets the helicopter, including its pursuit pointer.

**Tested in the game.** HP2Menu uses this path, also in Free Run. The helicopter follows in reverse too. While the car stands still, it can keep dropping barrels on the same spot. The helicopter uses the AI random number generator, so calling it during a recorded race can make the replay diverge.

### Projectile prediction

The attack logic predicts where the target will be when a projectile reaches the road.

The basic fall-time relationship is approximately the square root of `2×height/gravity`. Further calculations account for the target's movement and projectile velocity.

`0x4B3AC0` checks the earliest drop time, flight state, relative height, target position in the drop window and projectile availability.

`0x4B39A0` supplies the spatial drop pattern.

`0x4B3120` flies the helicopter ahead of the target. The lead is the fall time plus one second, multiplied by the speed of the target, plus 5 metres. It opens the drop window at `+0x684` only when the helicopter is there.

| Parameter | Examined value |
|---|---:|
| Maximum relative drop height | 25 |
| Drop lead parameter | 0.5 |
| Minimum drop interval | 1.0 s |
| Maximum drop interval | 1.5 s |
| Pause between series | 5.0 s |
| Projectile mass | 1,000 |
| Elasticity | 0.5, the default in the program is 1.5 |
| Projectile lifetime | 6.0 s |

Changing global gravity also changes the assumptions used for projectile prediction.

**Derived from the code.** The elasticity has no effect. `HelicopterProjectile::Launch` at `0x4B4AC0` copies it to `+0x38` of the physics body, and no code that reads it there was found. How far a barrel bounces is decided by the ground: `Physics::ResolveGroundPenetration` at `0x4D2540` takes the first value of the surface from `Surface::LookupFriction` at `0x43E400` and hands it to `Physics::ResolveWorldImpulse` at `0x4D08A0`. In a recorded race with 23 barrels the highest jump was 1.2 m, half of them stayed below 0.7 m. The mass does have an effect.

The mass is a global at `0x69A108`, the elasticity at `0x69A10C`. The default mass in the program is 250. The `helicopterProjectileMass` of 1,000 in `AIChaseDefs.ini` replaces it, so a barrel weighs almost as much as a car.

When a barrel hits a car, `0x4B4EE0` adds more on top of the collision itself.

| Field of the car's body | Change |
|---|---|
| Spin, `+0x14` and `+0x1C` | +1 or −1 each, chosen at random |
| Upward speed, `+0x0C` | +2 m/s |

Together with the heavy barrel this throws cars a long way. The same function runs at the end of a barrel's life, called at `0x4B50F3` instead of `0x4B5114`.

**Derived from the code.**

**Tested in the game.** A helicopter requested through [HP2Menu](https://github.com/lucylicious23/HP2Menu) entered pursuit and dropped barrels.

**Tested in the game.** Replacing the call at `0x4B1AE2` changes what the helicopter does at that moment. HP2Menu drops spike strips there, with the barrels or instead of them.

**Partly tested.** Suppressing the attack path at `0x4B1AE2` still needs a reproducible test covering the different attack conditions.

## Police stun

A suitable impact can temporarily impair an officer.

Relevant functions include `0x4A9FB0`, `AICar::ApplyStun` at `0x4A6D30` and `AICar::GetRemainingStun` at `0x4A6DA0`.

The recovered strength calculation is approximately `(impact−3)×0.05`.

A positive, limited strength produces a duration between the configured minimum and maximum. A longer existing stun can remain in effect.

The examined `AIChaseDefs.ini` contains similarly named values in `[chase]` and `[cop stun]`.

| Key in `[cop stun]` | Examined value |
|---|---:|
| `minAICopStunPeriod` | 10 |
| `maxAICopStunPeriod` | 20 |
| `copStunThreshold` | 0.4 |
| `copCanBeStunned` | 1 |
| `copCanBeStunnedByBoomObject` | 0 |
| `copCanBeStunnedByAITraffic` | 1 |
| `copCanBeStunnedByAIRacers` | 1 |
| `copStunRadius` | 50.0 |

Only `copCanBeStunned` and the two durations have readers. The following values are loaded but never read.

| Key | Address |
|---|---|
| `copStunThreshold` | `0x703078` |
| `copCanBeStunnedByBoomObject` | `0x703074` |
| `copCanBeStunnedByAITraffic` | `0x69992D` |
| `copCanBeStunnedByAIRacers` | `0x69992E` |
| `copStunRadius` | `0x699918` |

The names suggest that traffic, AI racers and exploding objects were meant to put officers out of action. In the finished PC version only the pursued car can do it.

While stunned, an officer steers blindly for part of the time in `AICop::UpdatePursuit` at `0x4ADF90`.

State 8, `AwaitingReassignment`, is never entered and does nothing in `UpdateState` at `0x4A95E0`.

**Derived from the code.**

## Taking one officer out of a pursuit

The game has no function for this. It only releases all officers together, in `AIChase::Finish` at `0x4A8780`. The parts can be used one by one.

| Step | How |
|---|---|
| Find the pursuit of an officer | participant part of the object: `cop + 4 + *(int*)(*(int*)(cop+4) + 0x10)`, pursuit at `+8` of it |
| Release the officer | virtual function `+0x0C` of that part, with the pursuit as argument. For police cars this is `AICop::OnChaseLeft` at `0x4A9D80`. |
| Close the gap | officers at `AIChase+0x1C`, count at `+0x28` |
| Last officer | set the requested result at `AIChase+0x3C` to 2 and call `ChaseManager::UpdateActiveChase` at `0x4AC0D0`. The pursuit ends like an escape. |

The list must not become empty while the pursuit is active. The radio logic at `0x526240` reads the first officer without a check.

A stopped officer, driving mode 4, runs `AICop::UpdateWaitingControls` at `0x4A9680`. When the waiting time at `+0x174` and `+0x178` is over and no player is within the spawn distance, it puts the car back to work through `ChaseManager::ReassignCop` at `0x4AB7F0`. State 8 combined with this mode gives a wreck that the game clears away by itself.

`ChaseManager::AssignBackupCop` at `0x4AB6C0` only takes officers in state 0, so such a wreck is not called as backup.

**Tested in the game.** HP2Menu uses this for police cars that can be wrecked.

## Playing as a police officer

`PlayerCop::ProcessTacticInput` at `0x4C1E00` handles the additional police controls.

| Bit | Action | Function |
|---:|---|---|
| 9 | Select a target or begin pursuit | `0x4C2090` |
| 10 | Request backup | `0x4C25F0` |
| 11 | Request a roadblock | `0x4C2440` |
| 12 | Request a helicopter | `0x4C22F0` |

The target selection searches for an eligible racer with a physical distance and route distance of at most 500.

It also checks direction and existing pursuit assignments.

The direction comparison uses approximately 0.707. With normalised direction vectors, that corresponds to a half-angle of about 45°.

These actions belong to `PlayerCop`. An `AIPlayer` driving a police-painted car retains the ordinary player controls unless the game constructs the correct police role.

[Handbook](README.md) · [Previous: AI and traffic](07-ai-and-traffic.md) · [Next: Camera system](09-camera-system.md)
