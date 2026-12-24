# 15. Cut content and developer switches

## Contents

- [Recognising unused content](#recognising-unused-content)
- [Unused vehicles](#unused-vehicles)
- [Other vehicle references](#other-vehicle-references)
- [Unused speech](#unused-speech)
- [Unused location names](#unused-location-names)
- [Unused weather settings](#unused-weather-settings)
- [Lobby options](#lobby-options)
- [Rain tyres and snow](#rain-tyres-and-snow)
- [Console-related data](#console-related-data)
- [Developer switches](#developer-switches)
- [Switches with readers](#switches-with-readers)
- [Switches without identified readers](#switches-without-identified-readers)
- [Obsolete police settings](#obsolete-police-settings)
- [Restoration status](#restoration-status)

## Recognising unused content

Unused content survives in several forms.

| Evidence | Example | What it establishes |
|---|---|---|
| Working system with a hidden entry point | Pause-menu button for the replay | The underlying feature works and has another entry, the end-of-race menu |
| Working system explicitly disabled | Headlights | The normal path switches off a working effect |
| Additional resources | Ambulance and fire truck | Usable data survives |
| Partial implementation | Replay theatre | Some supporting code and interface data survive |
| Name, index or configuration only | Missing speech and historical weather keys | A reference survives, with no guarantee of working content |

These distinctions matter when deciding whether a feature can be restored using the game's own resources.

## Unused vehicles

Three vehicle folders contain resources that the ordinary model catalogue does not select.

| Folder | Vehicle |
|---|---|
| `tamblnce` | Ambulance |
| `tfiretrk` | Fire truck |
| `tschlbus` | School bus |

### Available resources

| Resource | Ambulance | Fire truck | School bus |
|---|---|---|---|
| `car.viv` | Present | Present | Present |
| `skin.viv` | Present | Present | Present |
| `vehicle.ini` | Present | Present | Present |
| `bounds.ini` | Present | Present | Present |
| `car.ini` | Present | Present | Present |
| `car_hp.ini` | Missing | Missing | Missing |
| `car_cop.ini` | Missing | Missing | Missing |
| `carracer.ini` | Missing | Missing | Missing |
| `skin00.fsh` | Present | Present | Present |

The models have substantially different dimensions but share several generic settings.

| Setting | Value |
|---|---:|
| Mass | 3,000 |
| `BodyShape` | 0 |
| Wheelbase | 2.300 |
| `enginetype` | 4 |

| Vehicle | Approximate half-length along Z |
|---|---:|
| Ambulance | 3.08 |
| Fire truck | 3.58 |
| School bus | 4.45 |

The wheelbase and other common settings do not closely follow the visible dimensions.

### Bringing the vehicles into the game

The [HP2Menu implementation](https://github.com/lucylicious23/HP2Menu) uses existing traffic model slots.

| Additional vehicle | Replaced vehicle | ID |
|---|---|---:|
| Ambulance | Minivan | 32 |
| Fire truck | Delivery truck | 31 |
| School bus | Bus | 30 |

Both the static catalogue at `0x662338` and the runtime folder lookup at `0x42F320` participate.

**Tested in the game.** The three cars can take part in traffic and can be selected as player vehicles. The feature requires a game restart.

The individual ambulance test showed the model floating roughly three metres above the road, unsuitable camera presets and pronounced movement. Its generic vehicle setup does not match the visible model.

The public feature list confirms the combined feature. The individually documented observations about height and handling concern the ambulance.

## Other vehicle references

### Tow truck

The unused speech index contains names including:

- `19CrashTow`, `19SusCrashTow`
- `27CrashTow`, `27SusCrashTow`
- `31CrashTow`, `31SusCrashTow`
- `46CrashTow`, `46SusCrashTow`
- `DispTowCon`

These names support the existence of planned tow-truck announcements.

`tdevtrk` is a delivery truck.

**Not confirmed.** A separate complete tow-truck model has not been identified.

### Crown Victoria

`Cars\crnvic\skin.viv` contains `skin00.fsh` and `skincop.fsh`.

There are also different vehicle configurations for ordinary driving and police use.

**Tested in the game.** Selecting the apparently ordinary paint still produces a police-painted Crown Victoria. The observed differences concern the driver role, vehicle setup and light bar.

The examined resources do not provide a separate civilian paint job.

The Crown Victoria also has a problem in [opponent paint selection](04-vehicles.md#opponent-paint-selection).

### `falcon`

The sentinel at the end of the static car catalogue, `0x662500`, has ID `-1` and still points to the folder name `falcon`.

**Not confirmed.** The name alone cannot identify the intended model or establish that a finished vehicle existed for this PC build.

## Unused speech

The English speech index describes substantially more recordings than the available audio archives contain.

| Category | Banks | Recordings | Estimated duration |
|---|---:|---:|---:|
| Available audio | 378 | 3,929 | 159 min |
| Unused index entries with missing audio | 1,431 | 6,243 | 209 min |
| **Total** | **1,809** | **10,172** | **368 min** |

About 61.4% of the indexed recordings belong to the missing category.

The duration estimates use recorded sizes and a measured average data rate of approximately 5,171 bytes per second.

The remaining index contains names and metadata. It cannot recreate the missing sound.

The repository includes [`cut_speech.py`](../../tools/cut_speech.py) for examining the index.

### Examples of unused banks

| Bank | Recordings | Estimated duration |
|---|---:|---:|
| `19AddPrime` | 6 | 9 s |
| `19AnothRdBlock` | 4 | 7 s |
| `19BPErratic` | 12 | 34 s |
| `19BPHitRun` | 4 | 7 s |
| `19BPReckless` | 11 | 41 s |
| `19BreakPursuit` | 7 | 12 s |
| `19chat` | 22 | 38 s |
| `19CrashAmbulance` | 2 | 5 s |
| `19CrashTow` | 2 | 2 s |
| `19SusCrashAmbulance` | 3 | 6 s |
| `19SusCrashTow` | 6 | 10 s |
| `DispTowCon` | 3 | 8 s |
| `SupAdd` | 6 | 7 s |
| `SupBackOff` | 3 | 6 s |
| `SupEndPursuit` | 4 | 13 s |
| `SupRoadBlockOK` | 9 | 15 s |
| `SupRotorOK` | 4 | 11 s |
| `SupSpikeStripOK` | 5 | 11 s |
| `SupTermPursuit` | 4 | 11 s |
| `courseRecord` | 8 | 17 s |
| `easterEgg` | 17 | 41 s |
| `timeBack` | 102 | 260 s |
| `trackNames` | 30 | 41 s |
| `unlockCar` | 23 | 67 s |
| `unlockCopCar` | 5 | 17 s |
| `unlockHPCar` | 23 | 106 s |
| `unlockTrack` | 30 | 69 s |
| `zoneCam` | 16 | 41 s |

The names suggest additional reactions to dangerous driving, crash reports, supervisor decisions, authorisation of police resources, vehicle unlocks, course records and geographical announcements.

The bank `easterEgg` establishes a planned recording category. It cannot establish the existence of a particular hidden car or track.

## Unused location names

The examined unused location data contains 1,151 banks in six speaker directories, covering 215 distinct location names.

Examples include:

- `AbandonedGoldMine`
- `AbandonedMine`
- `AbandonedWarehouse`
- `AirplaneGraveyard`
- `Airport`
- `AlpinePark`
- `Casino`
- `Prison`

Other names include variations and abbreviations of locations.

The game still has a functioning [location lookup system](12-audio-and-music.md#location-names) in `level.dat`.

**Tested in the game.** The [speech jukebox](https://github.com/lucylicious23/HP2Menu) can investigate the available 3,929 recordings and count which lines the game selects.

**Not confirmed.** The separate menu browser for the missing banks and their estimated lengths remains untested.

## Unused weather settings

`Tr.ini` contains historical weather settings.

A few representative values are:

```ini
[weather]
type=0
denstiy=100
startSlice=120
endSlice=120
```

The spelling `denstiy` appears in the data.

Other timing values include `stayTimeOn`, `stayTimeOff`, `fadeTimeOn` and `fadeTimeOff`. The examined settings are 0, 99,999, 0 and 9 respectively.

Further surviving keys include:

| Group | Keys |
|---|---|
| Lightning | `lightningChance`, `lightningOffTicks`, `ScreenFlash` |
| Clouds | `cloudType`, `cloudBright`, `cloudFog` |
| Wind | `windSpeed`, `windDir` |
| Lighting | `lightTheta`, `lightRho`, `allowHeadLights` |
| Other effects | `meteor`, `fireworks`, `fireworksAngle` |

These settings describe a possible system with weather types, track regions, transitions, lightning, clouds, wind and special effects.

The active PC fog comes from `drvpath.ini`. The lighting comes from `lighting.ini` and `level.dat`. Environmental particles come from compartment resources.

**Not confirmed.** No active PC controller has been established for the old `Tr.ini` weather settings. Their original development context remains uncertain.

Changing `lightningChance` or `meteor` alone has no demonstrated effect in the normal PC race.

## Lobby options

The GUI archive contains a lobby layout named `pc\pc.scn.lobby`.

It includes `PC_PickList` controls for time of day and weather, associated with `kNight` and `kWeather`.

`FrontEnd\gui\lists.ini` contains the corresponding selection lists.

| Time of day | Value |
|---|---:|
| Day | 0 |
| Night | 1 |
| `kTxtRandom` | 2 |

| Weather | Value |
|---|---:|
| Sunny | 0 |
| Raining | 1 |
| Snowing | 2 |
| `kTxtRandom` | 3 |

The option tables include `0x697C68` and `0x698170`.

| ID | Name | `GameRules` offset |
|---:|---|---|
| 1 | `kGameMode` | `+0x94` |
| 2 | `kRaceType` | `+0x98` |
| 5 | `kTrack` | `+0xDC` |
| 6 | `kDirection` | `+0xE0` |
| 7 | `kNumLaps` | `+0xE4` |
| 8 | `kNumRaces` | `+0xE8` |
| 9 | `kNight` | `+0xEC` |
| 10 | `kWeather` | `+0xF0` |
| 11 | `kCops` | `+0xF4` |
| 12 | `kTraffic` | `+0xC8` |

**Tested in the game.** The original time-of-day and weather controls were absent from the examined LAN host menu.

**Derived from the code.** No code was found that reads `GameRules+0xEC` or `GameRules+0xF0`. The two options have a name, a list and a place in the rules, but no effect. A random time of day or weather for a race has to come from a mod.

## Rain tyres and snow

### Rain tyres

The four rain tyre templates have complete names, force curves, aligning moment curves and a working loading path.

**Tested in the game.** The [physics editor](https://github.com/lucylicious23/HP2Menu) can use them.

Their presence does not establish whether they were specifically prepared for a cancelled PC rain mode.

See [the complete tyre table](05-driving-physics.md#tyre-templates).

### Additional particle definitions

The examined `Particle\particle.mpb` contains the following names outside the 19 exact names in the ordinary vehicle emitter list.

| Group | Definitions |
|---|---|
| Sparks | `emitter_spark`, `emitter_spark3` |
| Ground material | `emitter_clod`, `emitter_dirt2`, `emitter_snow`, `emitter_mud2`, `emitter_gravelDust` |
| Crash | `emitter_crash2`, `emitter_crash3` |
| Engine smoke | `emitter_engine_smoke`, `emitter_engine_smoke2` |
| Front effects | `emitter_front_smoke`, `emitter_front_dirt`, `emitter_front_dirt2`, `emitter_front_grass`, `emitter_front_clod`, `emitter_front_gravel`, `emitter_front_gravelDust` |

The names suggest more specialised vehicle and surface effects.

`emitter_snow` has a complete MPB record, but its name is missing from the loader's list. The game therefore never loads it. It uses the texture `0007`, the clods of the mud effect, in grey. Each call makes two particles with a lifetime of 15 ticks that are thrown up and back from the wheel.

The surface table also includes ice and snow, both with a friction value of 0.10. No examined file contains a snow texture, so the snow never got as far as a track.

[HP2Menu](https://github.com/lucylicious23/HP2Menu) loads the emitter through an extended list. See [snow](11-rendering-and-effects.md#snow).

**Not confirmed.** An original snowfall controller has not been established.

**Tested in the game.** The restored snow spray works behind the wheels.

The active vehicle system uses a general smoke emitter with ID 5. Forcing existing smoke effects is possible. Selectively disabling every original engine smoke source on an individual car remains unresolved.

## Console-related data

### Police radar dial

`FrontEnd\gui\GUIart.viv` contains a round police dial that no interface file names.

| Resource | Content |
|---|---|
| `h_cuffo.tpg` | Dial with a car in the middle, direction arcs in front, at the sides and behind, five red lamps and a blue arc |
| `h_cuffo.8bp.tpg` | The same dial with 8 bits per pixel |
| `a_cuffbar.lyr` | The blue arc in 20 animation steps |

The race display uses `H_CUFFO_02` instead, the bar with five stars. `HudCopMeter::Update` at `0x453A40` updates it.

The program still contains the text name `kTxtPoliceRadar`. The PlayStation 2 version shows its [police radar](08-police-and-pursuits.md#comparison-with-the-playstation-2-version) as a bar with ten segments, so the dial may be an earlier form of that display. This origin has not been established.

### Points for driving

The PlayStation 2 version awards points during a race and shows them for a moment (`0x17E3B0`, table at `0x2FBBF0`). The PC version has no such system. Passing a roadblock there only leads to a radio message (`0x4AC9A0`).

| Event | Points |
|---|---:|
| Dodge or smash a roadblock | +500 |
| Lose the police | +2,000 |
| Hit a police car | −1,000 |
| Own tyres burst | −500 |
| Clean lap | +2,000 |
| Clean section | +500 |
| Lead the first lap, lead a lap | +1,500, +1,000 |
| Top speed | +1,000 |
| Drift | +250 |
| Jump | 250 per second |
| Good start | +2,000 |
| Reset the car | −1,000 |

**Derived from the code** of the PlayStation 2 version.

### Text names of missing features

Several text names in the program belong to features that the PlayStation 2 version has and the PC version lacks.

| Text name | Feature on the PlayStation 2 |
|---|---|
| `kTxtZonePreview` | The camera flies ahead along the track |
| `kTxtZoneFreeze` | The game pauses and the camera circles the car |
| `kTxtZoneSlomo`, `kTxtSloMo` | Slow motion |
| `kTxtNitrous` | Nitrous oxide |
| `kTxtCustomizeHUD` | Several display modes |

No code for driving through zones or for nitrous oxide has been identified in the PC version. The effect of the freeze zone does exist: the [crash camera](09-camera-system.md#the-crash-camera) stops the world and circles the car once.

The PlayStation 2 program runs all of these effects through one function, `0x177C88`.

| Effect | World | Duration |
|---|---|---|
| Freeze | Stands still, the camera circles the car | 3 s |
| Preview | Stands still, the camera flies along the track | Depends on the route (`0x1637C8`) |
| Slow motion | 0.333 times normal speed | 8 s |
| Spike strip | 0.333 times normal speed | 2 s |
| Warp | 2 times normal speed | 4 s |
| Large jump | 0.4 times normal speed | Until landing, 8 s at most |

The preview flight has a band of fire (`0x161820`, numbers set at `0x167208`). It is a strip of 32 pieces, 1.5 m wide and 1.5 m above the road, with one flame picture stretched over its whole length. The picture moves along the strip 15 times while the strip races ahead. The colour goes from yellow at the front to a transparent dark red. The camera flies about half a metre above it. The motion blur comes from the previous picture, which is blended in (`0x10F238`).

Slow motion and spike strips play the same sound, called `SlomoZone`. In play a heartbeat is heard at that moment.

**Derived from the code** of the PlayStation 2 version. The warp was found in the code only.

### Points for actions

The PlayStation 2 program contains a table of 30 messages with points at `0x2FBBF0`, 36 bytes each. `0x17E3B0` and `0x17E558` show them during a race.

| Message | Points | Message | Points |
|---|---:|---|---:|
| Beat the cops | +2000 | Dodge roadblock | +500 |
| Reset car | −1000 | Smash roadblock | +500 |
| Hit cop car | −1000 | Air, big air, huge air | +250 each |
| Clean lap | +2000 | Drift | +250 |
| Led first lap | +1500 | Start bonus | +2000 |
| Led a lap | +1000 | Took 1st to 7th place | +5000 to +100 |
| Top speed | +1000 | 1st to 3rd place bonus | +10000 to +2500 |
| Clean segment | +500 | Blew your tires | −500 |

As a police officer there are also speeder busted (+2000), quota filled (+5000) and blew their tires (+500). A last message, "Smack!", has no points.

Calls were found for beating the police (`0x229FE8`), a dodged roadblock (`0x229970`) and burst tyres (`0x227758`), and for laps, places, top speed and jumps. None was found for a rammed police car, a smashed roadblock or a drift. The PC version has points for events of the career, but no messages of this kind have been found in it.

**Derived from the code and data.**

### GameCube fog

Several `drvpath.ini` files contain settings beginning with `Ngc`.

Examples include `NgcFogFarClip=6000`, `NgcFogNearClip=0.0`, `NgcFogSkyFog=12.5` and `NgcFogType=2`.

The executable reads several of these values into track data.

The following offsets use the section reference `T+nodeIndex×0x150`. They use a different reference point from the individual viewport node layout in [chapter 10](10-tracks-and-streaming.md#the-track-object).

| Relative offset | Purpose |
|---|---|
| `+0xC4` | GameCube near clip |
| `+0xC8` | GameCube far clip |
| `+0xCC` | GameCube sky fog |
| `+0xD0` | GameCube fog type |
| `+0xD4` | Range adjustment |
| `+0xD8` | GameCube fog colour |
| `+0xDC` | Fog transition duration |

The normal PC renderer does not apply all these values directly. Some shared transition parameters may still be useful.

**Not confirmed.** Full reuse of the GameCube fog configuration remains open.

### MIPS resources

The [EAGL models and animations](01-engine-structure.md#eagl-object-files) use relocatable MIPS ELF files. Their symbols and data layouts show a shared resource infrastructure.

### Two-player support

Several systems retain two-player structures.

- `Cars\Cameras.ini` contains `high-2plr` and `low-2plr`.
- The camera system can construct two directors.
- `GameRules` has two local profile areas and two viewport vehicle assignments.
- Replay maintains two sets of streaming information.
- The GUI contains `<HUD2PH>` and `<HUD2PV>`.

`GameRules::IsSplitScreenStub` at `0x5361E0` always returns false in the examined build.

The `splitscreen` command-line flag has no identified active reader.

**Not confirmed.** These remaining structures do not establish a complete working PC split-screen mode.

## Developer switches

The command-line parser accepts 77 switch names.

| Address | Purpose |
|---|---|
| `0x6A5038` | Switch ID and name table |
| `0x83A5C0` | `g_Args`, switch flags |
| `0x83A6F4` | First switch value record |
| `0x5333F0` | `Args::ParseCommandLine` |
| `0x533760` | `Args::ParseArgsIni` |

IDs range from `0x00` to `0x4C`.

A flag is at `0x83A5C0+id×4`. Its corresponding value record is at `0x83A6F4+id×0x18`.

| Category | Count |
|---|---:|
| Switches with an identified reader | 36 |
| Switches without an identified reader | 41 |
| Total | 77 |

The separate `args.ini` parser has no identified regular caller in the examined retail startup path.

The ordinary command-line form is:

```text
NFSHP2.exe -switch [value]
```

An identified reader establishes that code checks a flag. It cannot guarantee that the entire intended feature survives.

**Derived from the code.** The [developer switch pages](https://github.com/lucylicious23/HP2Menu) group the options by their likely time of effect. The complete classification has not been tested switch by switch.

## Switches with readers

### During play or when the relevant interface opens

| ID | Switch | Effect |
|---|---|---|
| `0x0A` | `-ghost` | Suppress vehicle pair collisions |
| `0x37` | `-opentree` | Skip the normal career event lock check |
| `0x07` | `-nomovie` | Suppress movie playback |
| `0x06` | `-nomusic` | Disable the music path |
| `0x20` | `-nofrustration` | Suppress certain messages and front-end behaviour |
| `0x28` | `-noparticles` | Affect world particle processing |
| `0x47` | `-helicoptersOnly` | Select helicopter branches in certain police strategies |
| `0x39` | `-damage` | Enable an additional damage test path |
| `0x25` | `-screenshots` | Enable internal screenshot handling |

### During race or vehicle construction

| ID | Switch | Effect |
|---|---|---|
| `0x44` | `-maxdamage` | Start with maximum damage |
| `0x2F` | `-aicopswin` | Convert an escape result in favour of the police |
| `0x3A` | `-traffic` | Influence traffic setup |
| `0x0D` | `-hp` | Force the Hot Pursuit physics file |
| `0x0E` | `-cop` | Force the police physics file |
| `0x3F` | `-aidumppaths` | AI path diagnostics |
| `0x29` | `-aicops` | Influence the number of AI police |
| `0x30` | `-aicarsnochase` | Affect whether AI cars can be pursued |
| `0x0C` | `-car` | Specify a vehicle model |
| `0x33` | `-skin` | Specify a skin |

### Mainly at startup or initialisation

| ID | Switch | Effect |
|---|---|---|
| `0x02` | `-nosnd` | Affect audio initialisation |
| `0x08` | `-nofrontend` | Skip the normal front-end entry |
| `0x09` | `-minfront` | Use a reduced front-end path |
| `0x0F` | `-fullscreen` | Full-screen configuration |
| `0x11` | `-gedit` | GUI editor-related handling |
| `0x16` | `-server` | Server context |
| `0x17` | `-nographics` | Server paths without graphics |
| `0x18` | `-join` | Network join |
| `0x19` | `-clientname` | Client name |
| `0x1A` | `-dedicated` | Dedicated server |
| `0x1D` | `-password` | Network password parameter |
| `0x1F` | `-gameport` | Network game port |
| `0x21` | `-savedata` | Save directory |
| `0x22` | `-dedsvrinstance` | Dedicated server instance |
| `0x2D` | `-nomipmap` | Affect mipmap creation or selection |
| `0x3E` | `-money` | Set profile points during initialisation |
| `0x4C` | `-nowin2khook` | Disable historical Windows 2000 hook handling |

The `-money` value can become part of the saved profile. The profile and save paths are described in [chapter 3](03-race-flow-and-profiles.md#savegames).

## Switches without identified readers

These flags are parsed, but no active consumer was identified in the examined release.

Two entries are omitted from the public name list. Their IDs remain in the table to preserve the numbering and total.

| ID | Name |
|---|---|
| `0x00` | `aiprint` |
| `0x01` | `accrecord` |
| `0x03` | `aidebug` |
| `0x04` | `aidebugout` |
| `0x05` | `noreverb` |
| `0x0B` | `track` |
| `0x10` | `specsdump` |
| `0x12` | `reflectionoff` |
| `0x13` | `relectionsphere` |
| `0x14` | `relectioncube` |
| `0x15` | `IamDrew` |
| `0x1B` | Omitted |
| `0x1C` | Omitted |
| `0x1E` | `gsbasequeryport` |
| `0x23` | `damagefx` |
| `0x24` | `stats` |
| `0x26` | `aicars` |
| `0x27` | `enableStdOut` |
| `0x2A` | `aidraw` |
| `0x2B` | `aimap` |
| `0x2C` | `e3_demo` |
| `0x2E` | `splitscreen` |
| `0x31` | `playercop` |
| `0x32` | `editrender` |
| `0x34` | `graceperiod` |
| `0x35` | `aibest` |
| `0x36` | `texview` |
| `0x38` | `boxes` |
| `0x3B` | `caminfo` |
| `0x3C` | `testbed` |
| `0x3D` | `nolangkey` |
| `0x40` | `uimem` |
| `0x41` | `recordBench` |
| `0x42` | `doBench` |
| `0x43` | `aidebugcops` |
| `0x45` | `ignoreexitquads` |
| `0x46` | `helipaths` |
| `0x48` | `debugfog` |
| `0x49` | `IMEDebug` |
| `0x4A` | `DisableFileCache` |
| `0x4B` | `patchwork` |

The spellings `relectionsphere` and `relectioncube` appear in the executable.

The names suggest AI diagnostics, police debugging, vehicle specification dumps, camera information, a texture viewer, fog diagnostics, benchmark recording, an E3 demo and developer test environments.

The meaning of `IamDrew` remains unknown.

`damagefx` has no identified active reader. Ordinary vehicle damage rendering works through the vehicle and model systems independently of this switch.

The absence of a reader for `playercop` does not remove the working `PlayerCop` driver class used by the game.

## Obsolete police settings

`AIChaseDefs.ini` contains settings that appear to belong to an earlier pursuit system.

Examples include `easyCopMeterThreshold`, `easyRacerMeterThreshold`, `easyPlayerMeterThreshold`, `easyPerpMeterThreshold`, `copAtSideDecrement`, `copAtFrontDecrement`, `copAtRearDecrement`, `additionalCopDecrement`, `perpTooSlowPenalty` and `perpTooSlowPenaltyInc`.

| Key or group | Finding |
|---|---|
| `pursuitLevel_0_Duration` | Read, then rejected by the level setter |
| `startPursuitLevel` | Supplies the previous-pursuit count input |
| `startPursuitStrategy` | Can be overwritten by ordinary strategy selection |
| `fudgeSpace` | Different spelling from the requested `fudgeSpacing` |
| `secondsBetweenTryingForBackup` | No effective reader identified in the chase loader |
| `*CopMeterThreshold` | Some values loaded, active effect uncertain |
| `*RacerMeterThreshold` | No corresponding active loading path established |
| `*Decrement` | Several apparently obsolete meter parameters |
| `perpTooSlowPenalty` | No confirmed consumer in the examined path |

The current escape meter uses a timer, threat contacts and a hold threshold. See [the escape countdown](08-police-and-pursuits.md#the-escape-countdown).

An earlier meter design is a possible explanation for the remaining settings. Its development history has not been established.

## Restoration status

The following table summarises the available evidence for the original systems and their use in [HP2Menu](https://github.com/lucylicious23/HP2Menu).

| Finding | Surviving evidence | Status |
|---|---|---|
| Hidden replay button | Widget and callback | Tested in the game |
| Replay started during a race | Native recording and playback, normally offered after the race | Tested in the game |
| Automatic replay after results | Working playback transition | Tested in the game |
| Replay behind open results | Suitable supporting systems | Not confirmed |
| Replay theatre | GUI and test entries | Not confirmed |
| Headlights on ten models | Light groups and bones | Tested in the game |
| Lamps on all 41 models | Tail light bones and a working lamp function | Tested in the game |
| Headlight flash | Horn input and glows | Tested in the game |
| Ambulance | Model and vehicle files | Tested in the game |
| Fire truck and school bus | Model and vehicle files | Tested as part of the combined feature |
| Civilian Crown Victoria paint | Ordinary skin still has police paint | Absent from examined resources |
| Tow truck model | Speech references | Not confirmed |
| Rain tyres | Complete tyre templates | Tested in the game |
| Night lighting | Fog, light, baked track light and headlights | Tested in the game |
| Time of day | Combined lighting and fog changes | Tested in the game |
| Storms and lightning | Existing light parameters | Tested in the game |
| Rain and lens drops | Particle and splatter systems | Tested in the game |
| Wet road spray | `WetPaved` effects | Tested in the game |
| Sun glow | Drawing function, picture and settings | [Always transparent](11-rendering-and-effects.md#sun-glow) in the original code |
| Snow spray | Complete MPB definition, missing from the loader's list | Tested in the game |
| Time of day and weather options | Lists and fields in the race rules | No reader found |
| Victory fireworks | Existing particle effects | Partly tested |
| GameCube fog | Data and some readers | Not confirmed |
| Developer switch controls | 77 identified flags | Untested as a complete feature |
| Career event access through `-opentree` | Lock check | Untested |
| Missing speech | Index metadata | Audio unavailable from the index alone |

[Handbook](README.md) · [Previous: Network and multiplayer](14-network-and-multiplayer.md) · [Next: How the systems connect](16-system-connections.md)
