# 12. Audio and music

## Contents

- [Audio architecture](#audio-architecture)
- [Volume controls](#volume-controls)
- [Engine configurations](#engine-configurations)
- [Player engine sounds](#player-engine-sounds)
- [Low-volume engine cut-outs](#low-volume-engine-cut-outs)
- [Music](#music)
- [Speech banks](#speech-banks)
- [Speech events](#speech-events)
- [MicroTalk recordings](#microtalk-recordings)
- [Police radio](#police-radio)
- [Sirens and horns](#sirens-and-horns)
- [Acoustic zones](#acoustic-zones)
- [Wind sounds](#wind-sounds)
- [Environmental sound points](#environmental-sound-points)
- [Location names](#location-names)

## Audio architecture

The game uses EA audio libraries and DirectSound.

| Subsystem | Position |
|---|---|
| `AudioLoader` | `G+0x1C` |
| `Audio` | `G+0x50` |
| `Speech` | `G+0x54` |
| `GameRules` | `G+0x48` |
| `LevelManager` | `G+0x18` |

| Address | Name | Purpose |
|---|---|---|
| `0x7930D4` | `g_audioEnabled` | Audio enabled |
| `0x7930DC` | `g_vehicleAudioSuppressed` | Vehicle sounds suppressed |
| `0x7930E0` | `g_audioPaused` | Audio paused |
| `0x84E460` | `g_eaAudioInitialized` | Audio library ready |
| `0x84E461` | `g_eaMasterGain` | Master volume |
| `0x84E468` | `g_eaVoiceCount` | Voice capacity |
| `0x84E4CC` | `g_eaVoices` | Active voices |
| `0x84E4D0` | `g_eaRegisteredBanks` | Registered banks |

`DirectSoundCreate_Thunk` is at `0x638440`. `EAAudio::OpenDirectSound` at `0x5F2910` and `EAAudio::ProbeDirectSound` at `0x5F2EA0` handle device setup.

The library also provides `EAAudio::Lock` at `0x5ECE10` and `EAAudio::Unlock` at `0x5ECE30`.

## Volume controls

`AudioScreen::vf21` at `0x446530` connects the five audio options to the interface.

| Channel | Option ID | `GameRules` offset | Mixer class |
|---|---|---|---|
| Menu music | `0x30` | `+0x918` | 4 |
| Race music | `0x31` | `+0x91C` | 5 |
| Engine | `0x32` | `+0x930` | 1 |
| Speech and radio | `0x33` | `+0x934` | 3 |
| Effects | `0x34` | `+0x920` | 2, 6, 7, 8 |

The values are 32-bit integers. The PC sliders run up to 127. Several initial profile defaults are 100.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can adjust all five channels while the game is running.

## Engine configurations

The main engine audio resources include:

- `audio\sfx\car.ini`
- `audio\sfx\careng.viv`
- `audio\sfx\cartable.viv`
- `audio\sfx\volumes.ini`
- `audio\sfx\oppbnk.viv`
- `audio\sfx\genopp.bnk`

The vehicle configuration selects an engine type.

`VehicleAudio::LoadConfiguration` at `0x513EE0` reads the central audio configuration.

Each engine record begins at `0x7930E4+engineType×0x34`.

| Offset | Meaning |
|---|---|
| `+0x00` | Base volume |
| `+0x04` | Pitch bend range |
| `+0x08` | Bass or base pitch parameter |
| `+0x0C` | Interior camera mix |
| `+0x10` | Exterior camera mix |
| `+0x14` | Archive name |
| `+0x24` | Engine code |
| `+0x2C` | Exhaust code |

### Shared engine sounds

| Vehicle folders | Type | Sound code | Base volume |
|---|---:|---|---:|
| `diablovt`, `murcie` | 0 | `pan` | 75 |
| `f50` | 1 | `tst` | 74 |
| `carrgt` | 2 | `993` | 73 |
| `f1`, `f1lm` | 3 | `348` | 78 |
| `xkr` | 4 | `ndf` | 66 |
| `911t` | 5 | `tpr` | 72 |
| `m5` | 6 | `bmw` | 71 |
| `speedstr`, `vx220` | 7 | `dmr` | 65, fallback |
| `hsvcgts` | 8 | `cvc` | 85 |
| `cobrar` | 9 | `css` | 88 |
| `vanq` | 10 | `snu` | 70 |
| `cl55amg` | 11 | `prw` | 61 |
| `modenas` | 12 | `bru` | 57 |
| `corvz06` | 13 | `cmr` | 55 |
| `elise` | 14 | `gti` | 56 |
| `z8`, `crnvic` | 15 | `ctr` | 50 |
| `barch` | 16 | `dnf` | 67 |
| `clkgtr` | 17 | `prw` | 61 |

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) can select another car's engine sound during loading while retaining the original driving physics. Pitch and RPM-dependent pitch changes also work.

## Player engine sounds

`EngineAudio::LoadPlayerEngine` at `0x4355E0` creates a player engine audio object of `0x1BC` bytes.

Its pointer is `[0x6E26E8+viewport×4]`.

| Offset | Meaning |
|---|---|
| `+0x04` | Input volume |
| `+0x08` | Processed throttle |
| `+0x0C` | Doppler factor |
| `+0x0E` | Direction angle |
| `+0x10` | Stereo position |
| `+0x12` | Engine and exhaust balance |
| `+0x13` | Layer slot count |
| `+0x14` | Current RPM table position |
| `+0x16` | Requested RPM table position |
| `+0x1C` | Pitch bend range |
| `+0x20` | Base pitch parameter |
| `+0x24` | Interior mix |
| `+0x28` | Exterior mix |
| `+0x2C` | First group of layer states |
| `+0x34` | First group of voice handles |
| `+0xEC` | Second group of layer states |
| `+0xF4` | Second group of voice handles |

### Audio tables

| Address | Data |
|---|---|
| `0x6E26C0` | `g_playerEngineRPMTables` |
| `0x6E26C8` | `g_playerEngineCoastTables` |
| `0x6E26D0` | `g_playerEngineLoadTables` |
| `0x6E26D8` | `g_playerEngineActiveTables` |

### From the accelerator to the mixer

| Address | Function |
|---|---|
| `0x519F00` | `VehicleAudio::UpdateViewports` |
| `0x51A670` | `VehicleAudio::UpdatePlayerSounds` |
| `0x51D060` | `VehicleAudio::UpdateLocalEngine` |
| `0x435430` | `EngineAudio::NormalizeRPM` |
| `0x51CA10` | `Audio::CalculateChannelGain` |
| `0x51E1E0` | `Audio::UpdateEnvironment` |
| `0x4348F0` | `EngineAudio::UpdatePlayerParameters` |
| `0x4350A0` | `EngineAudio::UpdateBothPlayers` |
| `0x4349E0` | `EngineAudio::UpdateLayerVoices` |

The first part of the calculation normalises RPM between `MinRPM` and `RedLine` into a range of 0–127.

For a normalised value `r`, the following table index is approximately `32+floor(r×408/128)`. The maximum used index is about 436.

The audio system keeps an additional throttle history at `0x7A0C5C`.

When throttle increases, the recorded state moves halfway towards the target. When it decreases, it moves one eighth of the way.

The resulting sound also depends on camera distance, Doppler effect, stereo direction, interior or exterior view, base pitch, volume and the RPM and load tables.

## Low-volume engine cut-outs

The PC game performs several volume calculations using integers. A quiet layer can round down to zero and lose its active voice.

At the engine gain call at `0x51D247`, `Audio::CalculateChannelGain` at `0x51CA10` produces a value approximately equal to:

`floor(baseVolume×engineSlider×127/16384)`

For an engine with a base volume of 56:

| Slider | Intermediate gain |
|---:|---:|
| 127 | 55 |
| 64 | 27 |
| 32 | 13 |
| 24 | 10 |
| 16 | 6 |
| 12 | 5 |
| 8 | 3 |
| 4 | 1 |
| 2 | 0 |

The remaining calculations apply RPM curves, load curves, engine and exhaust balance, bank volume and master volume. Further integer rounding occurs along this path.

### Lotus Elise example

The examined idle example uses a base volume of 56, engine slider 12, zero throttle and master volume 120.

The first gain calculation gives five.

Further scaling can leave zero on the engine side and one on the exhaust side. The final bank and master volume calculations can also reduce the remaining one to zero.

The checks at `0x434BC8` and `0x434ED5` stop zero-gain voices through `EAAudio::StopVoice` at `0x5ECE50` and clear their handles.

A fluctuating quiet layer can therefore alternate between an active and stopped voice.

There is no established universal cut-off at exactly 25%. The audible threshold depends on the vehicle, RPM, throttle, camera mix, sample and other gains.

**Tested in the game.** The [engine volume correction](https://github.com/lucylicious23/HP2Menu) keeps the requested engine input gain at a minimum of 11 when sound is intended. A slider setting of zero still mutes the engine. Replay distance fades receive separate handling.

This removed the observed low-volume cut-outs.

## Music

`audio\music\music.ini` describes the playlist. The music streams use names such as `track0.asf` and `track1.asf`.

| Setting | Examined value |
|---|---:|
| `numtunes` | 23 |
| `numinsttunes` | 15 |
| `numvocaltunes` | 15 |
| `firstinst` | 8 |
| `curtune` | -1 |

The instrumental and vocal counts describe selection groups and need not form disjoint sets.

### Music functions

| Address | Purpose |
|---|---|
| `0x513220` | `Audio::LoadPlaylist` |
| `0x512FA0` | `Music::ChooseNextTrack` |
| `0x513545` | Initial track choice |
| `0x514C84` | Automatic next track |
| `0x5EE210` | `EAStream::ClearGroup` |
| `0x5ED620` | `EAStream::SetGroupGain` |
| `0x5EE910` | `EAStream::GetEntryInfo` |

### Music data

| Address | Meaning |
|---|---|
| `0x79371C` | Music base gain |
| `0x79D6F8` | Music active |
| `0x79D6FC` | Current track index |
| `0x79D700` | Music mode |
| `0x79D704` | Stream group |
| `0x79D708` | Track count |
| `0x79D3E8` | Current title |
| `0x79D4EC` | Artist |
| `0x79D5F0` | Album |
| `0x79D8F8` | Music path table |
| `0x793B90` | Metadata table |
| `0x7A0C50` | Music ducking |

Path entries have a stride of `0x104` bytes. Metadata records occupy `0x30C` bytes.

The examined mod implementation handles up to 50 track slots.

### Track duration

The audio streams contain an `SCHl` identifier and a `PT` area containing tagged values.

| Tag | Meaning |
|---|---|
| `0x84` | Sample rate |
| `0x85` | Sample count |

Duration in milliseconds equals `sampleCount×1000/sampleRate`.

**Tested in the game.** [HP2Menu's music controls](https://github.com/lucylicious23/HP2Menu) display title, artist, album and time. Track duration, next, previous, restart, direct selection and repeat have been tested.

## Speech banks

The English speech index is `audio\speech\english\speechdr.viv`.

The examined available recordings are distributed as follows.

| Archive | Banks | Recordings |
|---|---:|---:|
| `radio.viv` | 187 | 2,984 |
| `frontend.viv` | 13 | 370 |
| `19loc.viv` | 31 | 124 |
| `27loc.viv` | 30 | 120 |
| `31loc.viv` | 31 | 124 |
| `46loc.viv` | 30 | 121 |
| `rtrloc.viv` | 26 | 26 |
| `disploc.viv` | 30 | 60 |
| **Total** | **378** | **3,929** |

The calculated offsets for available recordings were checked against actual `SCHl` streams.

Eight expected line numbers are missing from the examined English archive combination.

`261`, `323`, `337`, `351`, `352`, `353`, `354`, `385`

A speech browser should use the registered entries.

### Speech bank table

`g_speechBankRows` at `0x82E838` contains 450 rows of `0x60` bytes.

| Offset | Meaning |
|---|---|
| `+0x00` | Bank ID |
| `+0x04` | Archive path |
| `+0x54` | Header |
| `+0x5C` | Base audio offset |

| Address | Function |
|---|---|
| `0x524380` | `Speech::LoadEventsAndBanks` |
| `0x63B330` | `SpeechEvents::ResolveLine` |
| `0x5239D0` | `Speech::PlayBankLine` |
| `0x523A90` | `Speech::PlaybackCallback` |
| `0x5241D0` | `RadioAudio::StopCurrentHandle` |

**Tested in the game.** The [speech jukebox](https://github.com/lucylicious23/HP2Menu) uses the original playback system to select available recordings. It can also count which lines the game chooses and filter the list to those that have not been heard.

The index also describes [6,243 missing recordings](15-cut-content.md#unused-speech).

## Speech events

`audio\speech\english\Events.evt` connects speech events with banks.

| Offset | Meaning |
|---|---|
| `+0x10` | Number of events, 205 |
| `+0x18` | One 16-bit offset per event, in units of four bytes |

Each record begins with the event ID. Bank IDs follow as 16-bit values. They match the first 16-bit value of the bank headers in `speechdr.viv`.

| Event | Banks | Sent for |
|---|---|---|
| `0x32` | `19CopUpReck` and the other units | Radio event 10 |
| `0x3A` | `19SusCrash` and the other units | Radio event `0x0B`, when the car has tipped over |
| `0x3F` | `19SusLost` and the other units | Radio event 8 |
| `0xBB` | `19TermPursuit` and the other units | Radio event 9 |
| `0x2C`, `0x2D`, `0x3C` | `19Crash`, `19CrashTow`, `19SusCrashTow` | Audio missing on PC |

Bank names can mislead. The content below was checked with the decoded recordings.

| Bank | Content |
|---|---|
| `CopUpReck` | Remarks about reckless driving, not about a wrecked police car |
| `SusCrash` | A car has crashed or rolled over. Some lines name the suspect, others fit any car |
| `BPbCopHR` | An officer reports that another car has hit them |
| `DispCopHitRunB` | The dispatcher reports a pursuit after a hit-and-run on a patrol car |
| `BackupReq` | An officer asks for more units |

The available audio has no line for a police car that is out of action. The banks for tow trucks and ambulances exist only in the index.

`AIChase::OnSpeederEscaped` at `0x4A8970` chooses radio event 8 when the nearest officer is more than 200 metres away, otherwise 9.

## MicroTalk recordings

The recordings use EA MicroTalk at 24 kHz, mono. FFmpeg could not decode them. The description below was used for a separate decoder, which turned all 2,984 recordings of `radio.viv` into intelligible speech.

| Address | Purpose |
|---|---|
| `0x5F8BC0` | Read the stream header and reset the state |
| `0x5F8C80` | Decode one frame of 432 samples |
| `0x5F8A00` | Read the excitation |
| `0x5F8F60` | Synthesis filter with 12 coefficients |
| `0x6CC8A8` | 64 reflection coefficients |
| `0x6CC9A8` | Two code books of 256 bytes |
| `0x6CCBA8` | 29 commands of 12 bytes: next model, code length, pulse |

* Each `SCDl` block holds its sample count at `+8`. One flag byte at `+0x10` precedes the bit stream. A value other than zero means that a stream header follows.
* Bits are read from the lowest bit upwards. Frames continue across block boundaries, while the bit reader starts again with each block.
* The header holds one ignored bit, 4 bits for the multipulse threshold, 4 bits for the lowest gain and 6 bits for the gain step.
* Each frame holds 12 reflection coefficients and four subframes of 108 samples with lag, pitch gain, gain and excitation. The coefficients are interpolated in four steps.

## Police radio

`PoliceRadio::QueueEvent` at `0x524C40` takes 11 explicit arguments, occupying `0x2C` bytes on the stack.

Its decisions consider the event, police unit, speech state, queue, previous speaker, previous event time, context masks, location and random selection.

The examined event codes range from zero to `0x1C`.

| Caller | Event | Meaning |
|---|---|---|
| `0x4AAC10` | Variable | Pursuit begins |
| `0x4ABED0` | Variable | Roadblock |
| `0x4AC9A0` | 5 or 6 | Roadblock outcome |
| `0x4AC370` | 7 | Arrest |
| `0x4AC370` | `0x0C` and others | Pursuit result |
| `0x4ACB10` | `0x0D` | Helicopter requested |
| `0x4B1860` | `0x0F` | Helicopter activated |
| `0x4B1CD0` | `0x1A` | Helicopter deployment ends |
| `0x4C25F0` | 0 or `0x19` | Player officer support or position |
| `0x4C2440` | `0x15` | Player officer asks for a roadblock, bank `RoadblockReq` |
| `0x4C2440` | `0x1C` | Player officer asks for a spike strip, bank `SpikeStripReq` |
| `0x4C2440` | `0x16` | No roadblock available |

The requests for a roadblock or a strip are heard only when the player drives the police car. In an ordinary pursuit the radio reports a roadblock once it stands. In a replay the function returns at once.

### Sending a sentence

A sentence of `Events.evt` can be sent without `QueueEvent`. The function pointer at `0x85595C` takes the number of the sentence, the number of values and the values, cdecl. `SpeechEvents::Pump(0)` at `0x638B90` then resolves it.

| Address | Content |
|---|---|
| `0x6A3580` | How each unit is addressed, one value per unit, shuffled with every race |
| `0x6A3598` | How each unit calls itself |
| `0x6A35B0` | Voice of each unit |
| `0x523320` | `Speech::FindLocation`, stdcall, returns the named place at a position or −1 |
| `0x523890` | Turns a speed in miles per hour into the value the sentences expect, stdcall |

### The conversation on the PlayStation 2

Both versions use the same sentence numbers. The PlayStation 2 version sends them by a timetable for the pursuit of the player.

| When | What is said |
|---|---|
| Start | The offence: a rammed police car, the same driver again, a high speed, or simply a racer |
| 16 s before the second star | Make or colour of the car |
| 3 s before the second star | A call for more units, with the place if it has a name |
| Another car joins | It reports to the first one |
| Third and fourth star | With a chance of one half, a report on place or appearance 7 s later |
| Roadblock, strip, helicopter | The request, the answer, the report that it is ready, and the outcome |
| 9 to 12 s of silence, from the second star on | One remark that fits, chosen by weight, none twice before all have been used |

There are no remarks while the tyres are flat, within 150 m of a roadblock and in the last 13 seconds before the fourth star. Two police cars close behind the player also talk to each other: one proposes to bump the car, the other answers. For other racers there is one line at the start of a pursuit and one at the arrest.

The line about blown tyres (sentence `0x25`) belongs to "Be the Cop" there. The PC version also uses it in ordinary pursuits.

The PC version has no recordings for about 30 of these sentences, most of them answers of the dispatcher. Sent anyway, some of them play only the call sign.

### Pursuits of other racers

The player also hears the radio about other racers. This is intended. The speech object holds two speakers.

| Offset | Meaning |
|---|---|
| `+0x40` | Unit that speaks about the player's pursuit |
| `+0x44` | Unit that speaks about the pursuit of another racer |
| `+0x59` | Set while the player is being pursued |

`ChaseManager::BeginPursuit` at `0x4AAC10` announces the pursuit of another racer only while `+0x59` is zero. The branch is at `0x4AAF9C`. The PlayStation 2 version has no such condition (`0x22AFB8`) and announces every pursuit.

The arrest of another racer has the same condition. `ChaseManager::ProcessBust` at `0x4AC370` reads `+0x59` at `0x4AC57A`, and the branch at `0x4AC57F` skips the message while the player is pursued.

### Late lines

The queue holds up to 22 lines, with the current number at `+0x18` and the limit at `+0x1C`. Lines are played one after another and never expire. When a lot happens at once, a line can be heard long after its event.

**Derived from the code.**

### Speaker identifiers

| Prefix | Speaker |
|---|---|
| `19` | Police unit 19 |
| `27` | Police unit 27 |
| `31` | Police unit 31 |
| `46` | Police unit 46 |
| `Disp` | Dispatcher |
| `Rtr`, `Rotor` | Helicopter |
| `Sup` | Supervisor |

### Selective muting

Speech and front-end voice recordings share parts of the playback system.

The call at `0x523AA9` provides a point where individual bank requests can be filtered. The front-end bank can remain available while radio and police location announcements are suppressed.

**Tested in the game.** The [police radio filter](https://github.com/lucylicious23/HP2Menu) mutes radio separately from front-end speech.

## Sirens and horns

`VehicleAudio::UpdatePlayerSounds` at `0x51A670` reads the vehicle's siren state at `0x51AB08`.

The same vehicle byte, `C+0x62B`, also controls the graphical police lights.

The siren bank is `SIREN.BNK`.

**Tested in the game.** [HP2Menu](https://github.com/lucylicious23/HP2Menu) supports siren suppression and a forced siren. A silent police car can retain its flashing lights.

The original individual test of a forced siren on an ordinary non-police car was not separately documented.

A permanently forced siren can suppress the ordinary horn.

A police car gets the byte when it joins a pursuit (`0x4AA530`) and loses it when it leaves (`0x4AA4F0`).

`VehicleAudio::SelectNearestCars` at `0x51ACF0` picks the four cars nearest to the camera, and only those have engine and siren sounds. Volume falls with the square of the distance and reaches zero at 75 m, in a replay at 100 m. With a camera at the roadside, a siren in a replay therefore goes silent and comes back although the pursuit never stops.

`SirenAudio::Reset` at `0x51E520` silences all sirens. It runs in every picture while the jump, crash or arrest camera is on.

**Derived from the code.**

### Playing a sound bank from a file

`0x5ED460` registers a sound bank that lies in memory and returns `8` on success; the bank number is written through its first argument. `EAAudio::StartBankVoice` at `0x5ED150` then plays any of its sounds, and `0x5ED270` removes the bank and stops its voices. The table of banks is at `[0x84E4D0]`, with 8 bytes per row, and the number of rows at `0x84E320`. The function does not check whether a row is free and writes in front of the table when there is none.

This makes the sounds of any track available on every other track.

**Derived from the code.**

### Sound places for cars

The game has engine and horn sounds for only 16 cars. The sound table begins at `0x6A2068`, with `0x14` bytes per entry. The sound bank is the byte at `+0x08`.

| Entries | Use | Banks |
|---|---|---|
| `0x16`–`0x25` | Engine, car 0 to 15 | `0x20`–`0x2F` |
| `0x26`–`0x35` | Engine, car 0 to 15 | `0x20`–`0x2F` |
| `0x3E`–`0x4D` | Horn, car 0 to 15 | `0x0D`–`0x1C` |
| `0x4E`–`0x51` | Four sirens | `0x05` |

The place of a car is its slot at `C+0x6EC`. Nothing checks the limit, because the original never has more than 12 cars. `VehicleAudio::LoadRaceCarBanks` at `0x51B990` loads the banks and accepts all 24 slots.

A mod with more cars meets two faults. The horn of the car in slot 16 is entry `0x4E`, a siren. The loader also puts the horn of that car into bank `0x1D`, which belongs to the player's own horn. From slot 17 on, the engine banks overwrite other audio data.

**Derived from the code.** **Tested in the game.** With 18 cars, an ordinary opponent honked with a siren. Traffic cars use the same places and are affected in the same way.

The countdown shows a third fault. Before the start, `VehicleAudio::UpdateOpponentSound` at `0x51AF70` plays sound 3 of a car's engine bank at entry `0x26` plus the slot, and starts it again whenever it has ended. For slot 16 that is entry `0x36`, which belongs to `gen.bnk`. Sound 3 of that bank is the "Go" tone of the countdown, so it repeats quietly until the race starts.

**Derived from the code.** **Heard in the game** with 18 cars.

## Acoustic zones

The current acoustic code comes from `B+0x248`. The local engine sound path reads it at `0x51D15C`.

`TrackAudio::InitializeEnvironmentPresets` at `0x5160E0` prepares the acoustic mapping. `Audio::UpdateEnvironment` at `0x51E1E0` applies changes.

The hardware preset table is at `0x79377C`. The software table is at `0x79379C`.

| Zone | Hardware preset | Software preset | Interpretation |
|---:|---:|---:|---|
| 0 | 0 | 0 | Open |
| 1 | 13 | 1 | Reflective area, absent from the examined meshes |
| 2 | 15 | 1 | Reflective area |
| 3 | 17 | 1 | Rock or some tunnel approaches |
| 4 | 40 | 2 | Covered area or tunnel |
| 5 | 0 | 0 | Rare special classification |
| 6 | 0 | 0 | Often a bridge |
| 7 | 0 | 0 | No established practical assignment |

### Ground face measurements

The following counts come from the examined `mesh.sim` files.

| Environment | Zone 0 | Zone 2 | Zone 3 | Zone 4 | Zone 5 | Zone 6 |
|---|---:|---:|---:|---:|---:|---:|
| Alpine | 11,884 | 0 | 1,130 | 1,447 | 0 | 0 |
| Mediterranean | 19,658 | 0 | 1,929 | 532 | 0 | 0 |
| Parkland | 20,750 | 557 | 699 | 1,217 | 0 | 487 |
| Tropics | 21,062 | 272 | 3,773 | 790 | 4 | 554 |

**Tested in the game.** Entering a tunnel produced a change from acoustic zone 0 to zone 4.

The same information is useful for [camera placement](09-camera-system.md#cinema-camera) and [rain suppression](11-rendering-and-effects.md#weather).

## Wind sounds

The examined `gen.bnk`, `genopp.bnk`, `FESFX.bnk`, `SIREN.BNK` and `boomobj.ini` contain vehicle, collision, siren, horn and object sounds. No dedicated rain or thunder sound was identified in these resources.

Sound slot zero supplies a wind loop.

`VehicleAudio::UpdatePlayerSounds` at `0x51A670`, called from the viewport update at `0x51A057`, handles two relevant cases.

| Environment | Behaviour |
|---|---|
| Tunnel, zone 4 | Pitch `0x40`, gain rises in steps of four to 127 |
| Bridge, zone 6 | Gusts above 45 mph, gain `0x23`–`0x7F`, pitch `0x2C`–`0x54` |

`VehicleAudio::UpdateSoundSlot` at `0x51CAB0` takes a combined slot and viewport value, voice, pitch, gain, stereo position and a further full-state argument.

The combined value places the viewport in the next byte above the slot.

The activity flags begin at:

`0x7EED10+viewport×0x7C+slot`

At the start of an audio frame, an active value of one becomes two. Updating a slot sets it back to one. Any remaining value of two at the end of the frame causes the sound to stop.

Slots from `0x70` upwards are different. A call starts a new voice and returns before it touches the activity flag, so the sound plays to its end. Slot `0x72` is used for the race display and plays from `gen.bnk`:

| Sound | Use | Tone |
|---:|---|---|
| 2 | Countdown, 3-2-1 | 0.20 s at about 500 Hz |
| 3 | Countdown, start | 0.79 s at about 1,000 Hz |
| 9 | Pursuit timer set back (`0x5197E0`) | Not measured |

### Sounds of the special cameras

`VehicleAudio::UpdateViewports` at `0x519F00` reads the number of the active camera controller (`+0x48`) at `0x519FB4`. For three of them it leaves out the sounds of the cars and the surroundings. The engines go to zero and the sirens are reset. For the jump camera the music fades out within 500 ms, for the crash camera it stops at once. It returns when the camera ends.

| Controller | Camera | Sound in slot `0x0C` |
|---:|---|---|
| 4 | [Jump camera](09-camera-system.md#the-jump-camera) | 0, a loop of 0.77 s |
| 9 | [Crash camera](09-camera-system.md#the-crash-camera) | 7, a stereo loop of 3.95 s, noise that swells and fades |
| 6 | Arrest | None |

Slot `0x0C` plays from bank 2, which is `gen.bnk`. Sound 0 is also the wind loop of slot `0x00` in tunnels and on bridges. The number of the crash camera's sound is the operand of the instruction at `0x51A18D`.

The simulation is paused during the crash camera, so `Sim::Step` does not reach the audio update. Controller 9 therefore calls `UpdateViewports` from its own update function (`0x4123E0`).

The sound of the crash camera is still never heard. Its start at `0x4123C0` pauses the audio as well, and `Audio::Pause` at `0x51DE10` sets the master volume (`0x5EE370`) to 0 for as long as the camera turns.

`Audio::UpdateWindowMasterGain` at `0x5143E0` repeats this again and again. The main loop calls it at `0x4D5E9D` and `0x4D5F02`, and `0x51450C` also registers it as a background task through `0x5D8900`. A mod that wants to be heard during the pause has to change the function itself. The instruction at `0x5143FD` reads `g_audioPaused` (`0x7930E0`). Changing only the two calls leaves the sound silent. Setting the volume from outside only chops the sound to pieces.

**Tested in the game.** The master volume read 0 during the turn, and 120 in normal play.

`0x5ED460` registers a bank that is already in memory and returns its number. `0x514E70` loads a bank from a file into one of the game's bank entries: 2 is `gen.bnk`, 3 the bank of the track and 5 the sirens.

**Derived from the code. The two loops were decoded from `gen.bnk`.**

## Environmental sound points

`TrackAudio::LoadSoundPoints` at `0x516B70` reads `audiopts.ini`.

The table begins at `0x7EC2F8`. Its count is at `0x7EBD40`. It holds at most 120 records of `0x40` bytes.

| Offset | Meaning |
|---|---|
| `+0x00` | `SFXnum` |
| `+0x04` | `SFXrand` |
| `+0x08` | `oneshot` |
| `+0x0C` | `density` |
| `+0x10` | `dist` |
| `+0x14` | `maxvol` |
| `+0x18` | `minvol` |
| `+0x1C` | Handle |
| `+0x20` | Position |
| `+0x2C` | `playcode` |
| `+0x30` | `lapnum` |

The sound point path runs through the local engine update, `0x516490` and `0x5173D0`.

Continuous sounds reach `0x518AC0` through a 12-word description containing position, movement, handle, flags, sound number, range and volume limits. The identified flags include `0x1101`.

The game collects up to 32 candidates per viewport at `0x7EF050`. A repeated handle updates an existing candidate.

`0x518EB0` selects the 12 nearest entries at `0x7EF650`. `0x51A440` plays them and `0x518A80` clears the temporary lists.

Sound numbers belong to the track's own bank. The `dbgcomments` settings contain descriptive development notes.

### Water sounds

| Environment | Sound points | Identified water loops |
|---|---:|---|
| Alpine | 63 | Dam 4/5, river 2/3 |
| Tropics | 104 | Waterfall 1/2 |
| Parkland | 72 | River 20/21, stream 18/19 |
| Mediterranean | 89 | Waves 64–66 |

The Alpine dam sounds have ranges of up to 198 metres.

The point counts distinguish the four examined environments.

**Not confirmed.** The [rain audio implementation](https://github.com/lucylicious23/HP2Menu) adds a sound point 2.5 metres above the listener, using the viewport context at `0x7EEE08` and an existing water loop. Its effectiveness as rain noise has not yet been tested in the game.

## Location names

`Speech::FindLocation` at `0x523320` uses a table of named geographical areas.

| Field | Meaning |
|---|---|
| `LevelManager+0x6C` | Number of location records |
| `LevelManager+0x70` | Location record table |
| Record size | `0x14` bytes |

The records come from `level.dat`, processed through `0x4D8080` and `0x4D90F0`. `LevelManager::GetSpeechLocation` is at `0x4D9A50`.

Two separate systems therefore describe the surroundings.

| System | Question |
|---|---|
| Ground polygon acoustic zone | How should the environment sound? |
| Named geographical area | Which location should the radio announce? |

The location system remains functional even though many corresponding recordings are missing from the PC release.

[Handbook](README.md) · [Previous: Rendering and effects](11-rendering-and-effects.md) · [Next: Replay system](13-replay-system.md)
