# 17. Address reference

## Contents

- [Conventions](#conventions)
- [Startup, core systems and files](#startup-core-systems-and-files)
- [Simulation and time](#simulation-and-time)
- [Front end, races and profiles](#front-end-races-and-profiles)
- [Vehicles and models](#vehicles-and-models)
- [Physics and vehicle dynamics](#physics-and-vehicle-dynamics)
- [Input, AI and traffic](#input-ai-and-traffic)
- [Police and helicopters](#police-and-helicopters)
- [Camera, track and rendering](#camera-track-and-rendering)
- [Fog, lighting, particles and skid marks](#fog-lighting-particles-and-skid-marks)
- [Audio and speech](#audio-and-speech)
- [Replay and network sessions](#replay-and-network-sessions)

## Conventions

All addresses are virtual addresses in `NFSHP2.exe` version `1.32.20-R`, image base `0x400000`.

Published symbols follow [`names_merged.tsv`](../../symbols/names_merged.tsv). A descriptive entry without a published symbol identifies the observed role of an address.

Some published names predate a more precise understanding of the function. The description records the observed role.

| Notation | Meaning |
|---|---|
| `T(0)` | `__thiscall`, object in `ECX`, no explicit stack arguments |
| `T(4)` | `__thiscall`, four bytes of stack arguments |
| `T(8)` | `__thiscall`, eight bytes of stack arguments |
| `T(12)` | `__thiscall`, 12 bytes of stack arguments |
| `C(4)` | `__cdecl`, four bytes of stack arguments |
| `C(8)` | `__cdecl`, eight bytes of stack arguments |
| `S(12)` | Callee removes 12 bytes, complete object attribution unresolved |
| `ECX` | Object or only relevant parameter in `ECX` |
| `ST0` | Floating-point result in the x87 result register |
| `Call` | Call site within a function |
| `Branch` | Conditional branch |
| `VT` | Virtual function table |
| `Data` | Global variable or table |

Argument sizes in these abbreviations are decimal. The same notation applies to larger argument lists.

**Evidence.** Entries are derived from the code unless marked **Used**. Used means that the address belongs to a path employed or confirmed in a running-game feature, usually through [HP2Menu](https://github.com/lucylicious23/HP2Menu). It does not guarantee that the function can be called independently in every game state.

## Startup, core systems and files

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x5C76C1` | C runtime entry | Code | Program entry |
| `0x537DC0` | `App::WinMain` | Function | Windows entry |
| `0x537770` | `App::Startup` | Function | Application setup |
| `0x5333F0` | `Args::ParseCommandLine` | Function | Command-line parser |
| `0x533760` | `Args::ParseArgsIni` | Function | Unused INI argument parser |
| `0x5398F0` | `Game::Game` | Constructor | Create subsystems |
| `0x4CF7A0` | `Game::Run` | `C(0)` | Main game flow |
| `0x45ADE0` | `Game::RunFrontEnd` | Function | Enter front end |
| `0x45BC50` | `Game::RunRaceBlock` | Function | Prepare race block |
| `0x4CFF00` | Simulation initialisation | `C(0)` | Clear flags and events |
| `0x4D79D0` | `Movie::Play` | Function | Play movies |
| `0x53A300` | Catalogue initialisation | Function | Prepare global data |
| `0x53A350` | `Game::InitializeLevel` | `ECX` | Initialise level |
| `0x53A420` | `Game::ShutdownLevel` | `T(0)` | Release level |
| `0x53A470` | `Game::ResetLevel` | `ECX` | Reset level |
| `0x53B9E0` | `Memory::InitClasses` | `C(0)` | Create memory pools |
| `0x53BD70` | `Memory::Alloc` | Function | Allocate memory |
| `0x53BC90` | `Memory::FreeObject` | Function | Free pool memory |
| `0x526D90` | File loading | Function | Load a complete file |
| `0x527460` | `IniFile::GetString` | Method | Read string |
| `0x527560` | `IniFile::GetInt` | Method | Read integer |
| `0x527650` | `IniFile::GetFloat` | Method | Read float |
| `0x527960` | `IniFile::GetShort` | Method | Read short integer |
| `0x527DD0` | `IniFile::WriteString` | Method | Write string |
| `0x527F20` | `IniFile::WriteBool` | Method | Write Boolean |
| `0x528370` | `IniFile::WriteShort` | Method | Write short integer |
| `0x551E20` | `EAGL::RegisterSymbol` | Function | Register resource symbols |
| `0x65D5E8` | `GameSubsystem::vftable` | VT | Common manager base |
| `0x664DF4` | `Class_00664df4::vftable` | VT | INI reader |
| `0x6A5038` | Argument table | Data | Switch names and IDs |
| `0x83A5C0` | `g_Args` | `int[77]` | Switch flags |
| `0x83A6F4` | `g_argval_aiprint` | Table | First value record, stride `0x18` |
| `0x83C024` | `g_Game` | Pointer storage | Central game pointer. Used |

## Simulation and time

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x543930` | Simulation clock callback | `C(0)` | Advance target time |
| `0x5DBF90` | Timer registration | Function | Register callback |
| `0x5DBA10` | Multimedia timer callback | Function | Timer processing |
| `0x4CF650` | `Sim::ResetLevel` | `C(0)` | Reset level and clocks |
| `0x4CFF50` | `Sim::ResetClocks` | `C(0)` | Reset simulation clocks |
| `0x4D02F0` | `Sim::FrameUpdate` | `C(0)` | Catch-up loop |
| `0x4D0370` | Call to `Sim::Step` | Call | Per-tick integration point. Used |
| `0x4D037F` | Pause test after the step | Branch | Keeps the tick when a step paused the game |
| `0x4D00A0` | `Sim::Step` | `C(4)` | One simulation tick. Used |
| `0x4D0206` | Call to `Physics::StepBodies` | Call | Collision pass. Used |
| `0x4CF4B0` | Simulation events | Function | Process pending events |
| `0x4E5050` | `Session::UpdateVehicleState` | Function | Session vehicle state |
| `0x43DE90` | `CollisionWorld::PrepareStep` | Function | Prepare world contacts |
| `0x41C3C0` | `CarManager::PrepareActiveCars` | Method | Prepare cars |
| `0x41C430` | `CarManager::UpdateActiveCars` | Method | Vehicle follow-up |
| `0x4A4980` | `EffectSystem::Update` | Function | General effects |
| `0x4CA850` | `AISystem::UpdateHelicopters` | Method | Helicopter follow-up |
| `0x65D4E0` | `g_simTickDuration` | `float` | 1/60 second |
| `0x65D690` | Secondary time step | `float` | 1/30 second |
| `0x722038` | `g_countdownLength` | `int` | Normally 300. Used |
| `0x7221D0` | `g_simAbort` | State | Abort simulation |
| `0x7221DC` | `g_simTick` | `int` | Global tick. Used |
| `0x7221E0` | `g_raceClockTicks` | `int` | Race clock. Used |
| `0x7221E4` | `g_runningRaceStepCounter` | `int` | Running race steps |
| `0x7221E8` | `g_raceStartTick` | `int` | Scheduled start. Used |
| `0x7221EC` | `g_simPaused` | `byte` | Pause. Used |
| `0x7221ED` | `g_raceStarted` | `byte` | Race started. Used |
| `0x7221EE` | `g_raceClockRunning` | `byte` | Race clock running. Used |
| `0x7221F0` | `g_simClock` | `float` | Target time accumulator |
| `0x7221F4` | `g_timeScale` | `float` | Time scale. Used |
| `0x7221F8` | `g_simulationOrResetInProgress` | `byte` | Processing active |
| `0x722C30` | `eagl_gTimeFactor` | `float` | Simulation time in seconds |

## Front end, races and profiles

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x45ABC0` | `Game::RunRaceFlow` | `T(0)` | Result dispatcher with `FrontEnd` receiver |
| `0x45C4C0` | `FrontEnd::RunLiveRaceInterface` | `T(0)` | Driving interface |
| `0x45C7E0` | `GameFlow::EnterStartingGrid` | `T(0)` | Starting grid |
| `0x45CB00` | `FrontEnd::RunPauseDialog` | `T(4)` | Pause menu |
| `0x45CD10` | `RaceInterface::ShowLetterbox` | `T(0)` | Normal race results |
| `0x45D030` | `FrontEnd::RunCopVsPerpResults` | `T(0)` | Police results |
| `0x45D350` | `FrontEnd::RunEndGameMenu` | `T(0)` | End menu. Used |
| `0x45ACFB` | End-menu call | Call | Automatic replay entry. Used |
| `0x48ED10` | `SimGUIInterface::Update` | Virtual | Update race GUI |
| `0x4860F0` | Pause quit callback | `C(4)` | Leave race |
| `0x486240` | `PauseMenu::OnRestart` | `C(4)` | Restart race |
| `0x486390` | `Pause_QuitToReplay` | `C(4)` | Request replay. Used |
| `0x4864E0` | `Pause_Enable_QuitToReplay` | Callback | 30-second check. Used |
| `0x486D00` | `HP2Pause::Initialize` | Method | Build pause buttons |
| `0x5922E0` | `FrontEnd::RunModalLoop` | Method | Modal result and interface exit |
| `0x592300` | `GWidget::RunModalLoop` | `T(4)` | GUI modal loop |
| `0x592FE0` | `GWidget::SetVisible` | Method | Widget visibility. Used |
| `0x591350` | `GWidget::DrawTree` | Function | Respect hidden flag |
| `0x58F4E0` | `GWidget::FindChild` | `T(4)` | Find widget. Used |
| `0x5925F0` | `GWidget::SendEvent` | `T(12)` | Send GUI event. Used |
| `0x5BCAA0` | Handle resolution | `T(4)` | Obtain widget. Used |
| `0x46C150` | `FreeRunScreen::vf14` | Virtual | Configure Free Run |
| `0x495C60` | `TrackSelectScreen::vf31` | Method | Track selection and Free Run sprint |
| `0x502A90` | `RaceManager::InitializeRace` | `T(4)` | Create race class |
| `0x4FC3E0` | Opponent selection | Function | Draws opponents of the same class |
| `0x4FBD90` | `Race::CountParticipants` | `T(0)` | Calculate field size |
| `0x4FCE00` | `Race::BuildCopSlots` | `T(4)` | Build participant slots |
| `0x4FCD30` | Racer slot setup | `T(8)` | Prepare racer |
| `0x4FCD90` | Police slot setup | `T(12)` | Prepare officer |
| `0x4FE490` | Race update | `T(0)` | Update race rules |
| `0x4FD1E0` | `Race::ScheduleEnd` | `T(4)` | Schedule finish |
| `0x4FD440` | `Race::Finalize` | `T(0)` | Finalise results |
| `0x4FE270` | `Race::ComputeResults` | `T(0)` | Result ranking |
| `0x4FBCD0` | Ranking criteria | `T(0)` | Comparison rules |
| `0x4FBC40` | `Race::Reset` | `T(0)` | Clear lap fields |
| `0x4FE850` | `Race::RegisterParticipant` | `T(24)` | Participant record |
| `0x4FEBC0` | `Class_006648e8::vf30` | `T(12)` | Register lap. Used |
| `0x4FEE00` | `Race::RegisterArrest` | `T(12)` | Record an arrest and apply the limit |
| `0x4FEF20` | Escape registration | `T(12)` | Record an escape |
| `0x5006C0` | `Race::FinishParticipant` | `T(4)` | Finish participant |
| `0x5005B0` | `Race::GetRaceTime` | `T(0)` | Read race time |
| `0x5003E0` | `Race::GetDisplayPosition` | `T(4)` | Official position |
| `0x4FD560` | `Race::BuildResults` | `T(0)` | Ranks and points, on the copy of the race. Used |
| `0x4FE810` | Points check | `T(0)` | Does this race pay points. Used |
| `0x4FF5C0` | `Race::ApplyProfileRewards` | `T(0)` | Points to the profile. Used |
| `0x503270` | Read points | `T(4)` | One of the five sums of a participant |
| `0x503290` | Add points | `T(8)` | Sum and count of an award. Used |
| `0x5393E0` | Points for a place | `T(8)` | Place and difficulty |
| `0x539230` | Fill the point tables | `T(0)` | `R+0xA4` |
| `0x475970` | `HudText::UpdateRaceValue` | `T(0)` | Numbers in the HUD, the points as type 7. Used |
| `0x503720` | `RaceParticipant::RegisterLap` | `T(12)` | Store time and position |
| `0x503EE0` | `SingleRace::vf31` | `T(12)` | Single-race arrest and loss, without a look at the limit. Used |
| `0x4F9EB0` | `FreeRunRace::FreeRunRace` | Constructor | Disable points |
| `0x4F9E90` | `FreeRunRace::vf00` | Method | Check scheduled finish |
| `0x4C2C20` | `Racer::UpdateRaceProgress` | Method | Start and finish line |
| `0x4C2CDB` | Free-roam branch | Branch | Skip lap logic. Used |
| `0x49A330` | Event loader | Method | Read career INIs |
| `0x497FC0` | `Event::Start` | Method | Options and vehicle list |
| `0x498240` | `TreeEventDlg::vf31` | Method | Event lock and `-opentree` |
| `0x5350E0` | `GameRules::GameRules` | Constructor | Options and rules |
| `0x536270` | `GameRules::GetOption` | Method | Read option |
| `0x5361E0` | `GameRules::IsSplitScreenStub` | Stub | Always false |
| `0x5361F0` | Career check | `T(0)` | Modes 2–4 |
| `0x44C960` | `CarSelect::BuyCar` | Method | Purchase a car |
| `0x533F20` | `Profile::SetDefaults` | Function | Points and defaults |
| `0x536750` | `SaveGame::SaveGame` | `ECX` | Construct save object. Used |
| `0x536B40` | `SaveGame::CopyPlayer` | `T(4)` | Profile and options. Used |
| `0x536AD0` | `SaveGame::Write` | `T(4)` | Write save file. Used |
| `0x536710` | `SaveGame::~SaveGame` | `ECX` | Destroy save object. Used |
| `0x5368B0` | Save loading constructor | `T(4)` | Load and validate file |
| `0x536BA0` | Profile application | Method | Apply loaded state |
| `0x537180` | `SaveGame::CopyProfileBlock` | `T(4)` | Transfer profile block |
| `0x447E00` | `Profile::AutoSave` | Function | Save after race. Used |
| `0x473D20` | Map marker colour | `T(8)` | By car: pursuit, police, opponent |
| `0x473E30` | Map marker | `T(16)` | Draws one arrow |
| `0x4741E0` | Map filter for police | `T(4)` | Only cars after a player |
| `0x474250` | Map markers of one kind | `T(12)` | Kind 3 is police |
| `0x474370` | `HudMap::Render` | Virtual | Track line and all markers |
| `0x53A5F0` | `Profile::ChdirToProfileDir` | Function | Resolve save directory. Used |

## Vehicles and models

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x41AF80` | `CarManager::CarManager` | Constructor | Vehicle management |
| `0x41B110` | `CarManager::vf03` | Method | Prepare vehicles |
| `0x41B170` | `CarManager::vf04` | Method | Release vehicle slots |
| `0x41B290` | `CarManager::BuildStartGrid` | Method | Starting positions and rotations |
| `0x41C1D0` | `CarManager::LoadCar` | `T(24)` | Create vehicle |
| `0x41C510` | `CarManager::GetViewportCar` | Method | Viewport car. Used |
| `0x413B90` | `Car::Car` | Constructor | Vehicle object |
| `0x414550` | `Car::ResetToStartingGrid` | Function | Body and starting state |
| `0x415030` | `Car::LoadSpec` | `T(12)` | Load physics |
| `0x4154E0` | `Car::FinishInitialization` | `T(0)` | Complete setup |
| `0x415E10` | `Car::ReleasePhysicsBody` | `T(0)` | Prepare body release |
| `0x416030` | `Car::RecoverIfUnstable` | Method | Automatic recovery |
| `0x4160E0` | `Car::PlaceOnRoad` | Function | Find road pose |
| `0x4163A0` | `Car::Reset` | `T(4)` | Native reset. Used |
| `0x4164D0` | `Car::SetSpeed` | `T(4)` | Set speed. Used |
| `0x416900` | `Car::CheckStuck` | `ECX` | Stuck check |
| `0x41A9A0` | `Car::vf00` | Virtual | World position |
| `0x41A9D0` | `Car::RebuildDrivePathIndex` | `T(0)` | Find drive path again |
| `0x41AA20` | `Car::UpdateDrivePathIndex` | Method | Advance drive path index |
| `0x431150` | `VehicleManager::VehicleManager` | Constructor | Graphical vehicle management |
| `0x4313A0` | `VehicleManager::vf08` | Method | Initialise catalogue |
| `0x42F240` | `VehicleInfoManager::LoadCatalog` | Method | Read `cars.ini`. Used |
| `0x42F320` | Catalogue folder access | Code | Unused vehicle folders. Used |
| `0x42FFD0` | `VehicleList::IsAvailableForCop` | Method | Police vehicle availability |
| `0x430090` | `VehicleInfoManager::CountTrafficModels` | Method | Traffic catalogue size |
| `0x4300B0` | `VehicleInfoManager::GetTrafficModelId` | Method | Select traffic model |
| `0x430100` | `VehicleInfoManager::GetSkinCount` | Method | Available skins |
| `0x430340` | `VehicleInfoManager::FindIdByFolder` | `T(4)` | Folder to model ID |
| `0x430650` | `VehicleInfoManager::SelectRacerSkin` | Method | AI racer paint selection |
| `0x431530` | `VehicleManager::vf03` | `T(0)` | Create 16 models |
| `0x4317E0` | `VehicleManager::AcquireVehicleModel` | `T(8)` | Model and skin |
| `0x431880` | `VehicleManager::ReleaseVehicleModel` | Method | Release model reference |
| `0x4315F0` | `VehicleManager::vf04` | `T(0)` | Release model pool |
| `0x432B50` | `VehicleResource::LoadCarArchive` | `T(8)` | Open `car.viv` |
| `0x432D30` | `VehicleResource::AcquireGeometry` | `T(12)` | Geometry cache |
| `0x433010` | `VehicleResource::AcquireSkin` | `T(12)` | FSH cache |
| `0x433200` | `VehicleResource::ReleaseSkin` | `T(8)` | Release skin reference |
| `0x42B090` | `VehicleModel::VehicleModel` | Constructor | Model object |
| `0x42B210` | `VehicleModel::~VehicleModel` | Destructor | Destroy model |
| `0x42B690` | `VehicleModel::ReleaseResources` | Method | Release loaded resources |
| `0x42B710` | `VehicleModel::CreateDriver` | Method | Create driver figure |
| `0x42B7D2` | Driver type selection | Code | Ordinary or police driver. Used |
| `0x42B7F0` | `VehicleModel::ReleaseDriver` | Method | Remove driver |
| `0x42B940` | `VehicleModel::Render` | Method | Visibility and drawing |
| `0x42B988` | Visibility call | Call | Hide vehicle. Used |
| `0x42BA50` | `VehicleModel::IsVisible` | `T(4)` | Visibility. Used |
| `0x42BED1` | LOD call | Call | Change detail distance. Used |
| `0x42DA40` | `Car::RepairAllDamage` | `T(8)` | Set graphical damage by zone. Used |
| `0x42DAA0` | Damage test | Method | `-damage` |
| `0x42EFB0` | Skeleton bone lookup | `T(4)` | Resolve bone. Used |
| `0x432500` | `VehicleRenderer::UpdateLOD` | `T(8)` | Distance-dependent detail. Used |
| `0x65D844` | `g_vftable_Car` | VT | Car type |
| `0x662338` | `g_carIdFolderTable` | Table | 38 model IDs. Used |
| `0x692C20` | Bone ID table | Data | Lights and bones |

## Physics and vehicle dynamics

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x41FE80` | `CarSpec::CarSpec` | Constructor | Initialise specification |
| `0x420020` | `CarSpec::LoadBasic` | `T(12)` | Body and suspension |
| `0x421120` | `CarSpec::LoadTransmission` | `T(16)` | Transmission |
| `0x4218B0` | `CarSpec::LoadEngine` | `T(12)` | Engine and torque |
| `0x421CD0` | `CarSpec::LoadBrakesLegacy` | Function | Alternative brake loader |
| `0x422060` | `CarSpec::LoadBrakeRecord` | `S(12)` | Active brake records |
| `0x4222C0` | `CarSpec::LoadTyreAttachment` | Method | Tyre dimensions |
| `0x422550` | `CarSpec::LoadTyreRecord` | `T(16)` | Tyre templates |
| `0x422BD0` | `CarSpec::OpenPhysicsIni` | Function | Select physics file |
| `0x414A50` | `Car::InitializeWheelPhysics` | `T(0)` | Construct wheels |
| `0x415570` | `Car::CalculatePrincipalInertia` | Method | Calculate inertia |
| `0x415780` | `Car::CalculateShiftSpeed` | `T(4)`, `ST0` | Shift point. Used |
| `0x415A30` | `Car::InitializeDerivedState` | `T(0)` | Recalculate physics. Used |
| `0x415D30` | `Car::RefreshDrivetrainConstants` | `T(0)` | Drive constants. Used |
| `0x419550` | `Car::CalculateGearSpeedConversions` | Method | Gear speed conversion |
| `0x419830` | `Car::CalculateBrakeBalance` | Method | Front and rear balance |
| `0x419A40` | `Car::CalculateHandlingEstimate` | Method | Handling estimate |
| `0x419D70` | `Car::EstimateMaximumSpeed` | Method | Performance limit |
| `0x41FDE0` | `EngineSpec::LookupTorque` | `T(4)`, `ST0` | Torque interpolation |
| `0x423F30` | `TyreSpec::CalculateLateralForce` | `T(4)`, `ST0` | Lateral force |
| `0x424080` | `TyreSpec::CalculateAligningMoment` | `T(4)`, `ST0` | Aligning moment |
| `0x424530` | `Car::ApplyDownforce` | `C(4)` | Downforce |
| `0x424660` | `Car::ApplyAeroDragAndLift` | `C(4)` | Drag and lift |
| `0x424950` | `Wheel::ApplyBrakeTorque` | `T(8)` | Brake torque and ABS |
| `0x424DB0` | `Car::ApplyWheelBrakes` | Function | Brake distribution |
| `0x424EF0` | `BrakeSpec::CalculateTorque` | Function | Material and diameter |
| `0x424F70` | `Car::UpdateDynamics` | `T(0)` | Vehicle dynamics |
| `0x425750` | `Car::UpdateWheelGroundContacts` | `C(4)` | Ground contacts |
| `0x4258E0` | `Wheel::ResetGroundContact` | Function | Reset wheel support |
| `0x425A80` | `Car::ResetDynamics` | `C(4)` | Reset movement. Used |
| `0x425C30` | `Car::CalculateSupportedWheelLoads` | `C(4)` | Wheel loads |
| `0x426600` | `Car::UpdateGroundDynamics` | Function | Ground dynamics |
| `0x42665C` | Downforce call | Call | Last change of the wheel loads. Used |
| `0x42667A` | Wheel brake call | Call | Brakes after the side forces. Used |
| `0x426E60` | `Car::ApplyAccelerationLoadTransfer` | `C(4)` | Load transfer |
| `0x4271A0` | `Car::ApplySprungLoadTransfer` | `C(4)` | Sprung body |
| `0x427460` | `Car::Substep` | `T(4)` | Steering angle for one wheel |
| `0x427680` | `Wheel::CalculateSlipAngle` | Method | Wheel movement and slip |
| `0x4277D0` | `Car::TyreGripScale` | `T(0)` | Tyre forces and puncture effects |
| `0x4280D0` | `Car::CalculateAngularAcceleration` | `C(4)` | Pitch, yaw and roll |
| `0x428660` | `Car::CalculateBrakeInput` | Function | Brake input curve |
| `0x4286F0` | `Car::ProcessDrivingInputs` | `C(4)` | Input filters and shifting |
| `0x4289A0` | `Car::CalculateSpeedSensitiveSteering` | Function | Reduce steering at speed |
| `0x428BC0` | `CarDamage::ProcessCollision` | Function | Collision damage |
| `0x428E90` | `CarDamage::AccumulateDirectionalDamage` | Function | Directional damage |
| `0x429050` | `Car::IsTireDamaged` | Method | Check a tyre bit |
| `0x429070` | `Car::DamageTire` | `T(4)` | Puncture a tyre. Used |
| `0x4290A0` | `TyreMask::Clear` | `ECX` | Clear damage mask and time. Used |
| `0x4290C0` | `Car::UpdateDrivetrain` | `C(4)` | Engine and driveshaft |
| `0x429190` | Shift processing | Function | Delay and clutch |
| `0x4294A0` | `Car::CalculateTransmissionOutput` | Function | Shift counter and output |
| `0x4295E0` | `Car::ApplyDrivenWheelTorque` | `C(4)` | Drive and puncture penalty |
| `0x429DD0` | `Car::AutomaticReverse` | Function | Automatic reverse |
| `0x42A240` | `Car::ResetPowertrain` | Function | Idle, gear and clutch |
| `0x42A2E0` | `Car::InitializeRPMLimiter` | `C(4)` | Rev limit |
| `0x42A310` | `Car::UpdateSuspensionOrientation` | `C(4)` | Anti-dive and anti-squat |
| `0x42A6E0` | `Car::ResolveSupportPlane` | `C(4)` | Vehicle support plane |
| `0x42A850` | `Car::ResolveSuspensionContact` | `C(12)` | Springs and dampers |
| `0x442930` | `Physics::CacheInvGravity` | Function | Calculate reciprocal |
| `0x442950` | `PhysicsBodyPool::Initialize` | Function | Initialise body slots |
| `0x4429A0` | `PhysicsBodyPool::Allocate` | Function | Allocate body |
| `0x442A10` | `PhysicsBodyPool::Release` | Function | Release body |
| `0x442AE0` | `PhysicsWorld::InitializeLevel` | Function | Prepare physics world |
| `0x442B20` | `Body::UpdateGroundAndSafePosition` | Function | Ground and safe position |
| `0x442C20` | `Body::ResolveGroundFallback` | Function | Missing ground contact |
| `0x442DD0` | `Body::SyncAfterPlacement` | `C(8)` | Synchronise placement. Used |
| `0x444440` | `Body::IntegrateRotation` | Function | 30 Hz integration |
| `0x444680` | `Body::IntegrateRotationB` | `C(4)` | 60 Hz vehicle integration |
| `0x444930` | `Body::PreparePhysicsStep` | `T(0)` | Gravity and contact |
| `0x4D1290` | `Physics::ResolveBodyPairImpulse` | `C(16)` | Collision impulse |
| `0x4D3280`, `0x4D34C0` | Box overlap tests | `C` | Middle of a side of one box inside the other. Opposite sign to the test of the corners |
| `0x4D41C0` | `Physics::SeparateBodyPair` | `C(8)` | Separate bodies |
| `0x4D4E30` | `Physics::ResolveGroundSupport` | `C(12)` | Friction and support |
| `0x4D5340` | `Physics::StepBodies` | `C(4)` | Integration and collision. Used |
| `0x4D5700` | `Physics::UpdateActiveBodies` | `C(0)` | Prepare active bodies |
| `0x4D5728` | Body preparation call | Call | Gravity direction adjustment |
| `0x691890` | `g_tyreTemplates` | Table | 13 records of `0xE8`. Used |
| `0x6943A8` | `g_surfaceMaterials` | Table | 23 records of `0x30` |
| `0x694C1C` | `g_gravity` | `float` | Normally 9.81. Used |
| `0x6E9AA0` | `g_invGravity` | `float` | Cached reciprocal |
| `0x6E2778` | `g_physicsBodyFreeFlags` | Table | 40 slots |
| `0x6E27A0` | `g_physicsBodyPool` | Table | 40 records of `0x2E0` |

## Input, AI and traffic

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x52E150` | `InputManager::BuildCommand` | Method | Build device command |
| `0x52E800` | `InputManager::ReadDrivingInput` | `T(8)` | Read input. Used |
| `0x52EB20` | `InputManager::DecodeDrivingCommand` | `T(4)` | Convert bits to events |
| `0x52D160` | `VehicleInput::Dispatch` | `T(8)` | Dispatch command |
| `0x52D1B0` | `Class_00664ecc::vf01` | `T(4)` | Receive events |
| `0x52DC40` | `DriveCommand::Initialize` | `T(0)` | Initialise command |
| `0x530740` | Joystick processing | Method | DirectInput devices |
| `0x851CE0` | `g_joystickTable` | Data | Device records of `0x10C` |
| `0x853E60` | `g_joystickCount` | `int` | Registered devices |
| `0x8543E8` | `g_keyboardDevice` | Pointer | DirectInput keyboard |
| `0x4C8110` | `AISystem::AISystem` | Constructor | Create AI system |
| `0x4C8270` | `AISystem::Initialize` | Method | Entity list and options |
| `0x4C84F0` | Tuning loader | Method | `racetune.ini` |
| `0x4C8BD0` | `AISystem::InitializeRace` | `T(0)` | Create drivers. Used |
| `0x4C91A0` | `AISystem::ShutdownRace` | Method | Remove AI |
| `0x4C5B50` | `AI::RegisterProtos` | Method | Register prototypes |
| `0x4C6940` | `AIRacerProto::ReadAttributes` | Method | Skill, style and attitude |
| `0x4C67C0` | `RacerAttributes::Copy` | Method | Copy prototype attributes |
| `0x4C98F0` | `AISystem::CreateAIPlayer` | `T(16)` | Human racer |
| `0x4C9AE0` | `AISystem::CreateNetCar` | `T(12)` | Network driver |
| `0x4C9DB0` | `AISystem::CreateOfflineRacerOrPerp` | `T(20)` | Opponent or fugitive |
| `0x4CA0E0` | Police construction | `T(20)` | `AICop` or `PlayerCop` |
| `0x4CA810` | `AISystem::Update` | Method | Main AI pass |
| `0x4B05E0` | `AIEntityList::Update` | Method | Neighbours and entities |
| `0x4C6DA0` | `AIUpdateScheduler::UpdateControls` | `ECX` | Control scheduler |
| `0x4C7EF0` | `AISystem::UpdateRacerRanking` | Method | Live ranking. Used |
| `0x4C7FC0` | `AISystem::AssignPerpsToPlayers` | Method | Assign targets |
| `0x4A4F40` | `AIVehicleEntity::BindCarAndDeactivate` | `T(4)` | Bind entity and car |
| `0x4A4F60` | `Class_00661fc0::vf03` | Method | Entity path state |
| `0x4A5000` | `Class_00661fc0::vf04` | Method | Select driving command |
| `0x4A50E0` | `AICar::SetTargetSpeed` | Method | Throttle and brake |
| `0x4A54D0` | `AICar::SteerToTarget` | `T(8)` | Steering command. Used |
| `0x4A5790` | `AICar::RecoverOrientation` | `T(8)` | Restore orientation. Used |
| `0x4A5F60` | `AIEntity::UpdateVehicle` | `ECX` | Full or simplified movement |
| `0x4A6060` | `AICar::MoveKinematically` | Method | Move towards target |
| `0x4A6090` | `AIEntity::DisableVehiclePhysics` | `ECX` | Deactivate body. Used |
| `0x4A60D0` | `AIEntity::TryActivateVehicleOnRoad` | Method | Restore road physics |
| `0x4A6380` | `AIEntity::WarpVehicle` | `T(12)` | Move vehicle. Used |
| `0x4A67C0` | `AICar::AvoidObstacles` | `T(20)` | Adjust target and speed. Used |
| `0x4A6C70` | `AICar::GetSurfaceSpeedFactor` | Method | Surface speed adjustment |
| `0x4A7310` | `AICar::BuildAuxiliaryControls` | Method | Horn and other inputs |
| `0x4A76D0` | `AIPlayer::ReadOrReplayControls` | `T(4)` | Input or replay |
| `0x4A7731` | Input read call | Call | Autopilot and controller. Used |
| `0x4A7744` | Recording call | Call | Store command |
| `0x4C14C0` | `AIPlayer::vf40` | `T(4)` | Human driver control. Used |
| `0x4C14D2` | Spike strip test of the player | Call | Protect the tyres. Used |
| `0x4C2B10` | `Racer::GetRaceProgress` | Method | Route progress |
| `0x4C2B80` | `Racer::UpdateControls` | Method | Progress and controls |
| `0x4C3570` | `AIRacer::vf03` | Method | AI activation |
| `0x4C36B0` | `AIRacer::SelectDrivingState` | Method | State selection |
| `0x4C3890` | `AIRacer::NeedsOrientationRecovery` | Method | Detect wrong direction |
| `0x4C3990` | `AIRacer::vf40` | Method | Racing AI |
| `0x4C39B6` | Freeze branch | Branch | Separate racers from police freeze. Used |
| `0x4C3B80` | `AIRacer::RecoverStuck` | Method | Stuck recovery |
| `0x4C3CF0` | `AIRacer::RecoverOrientation` | Method | Orientation recovery |
| `0x4C4180` | `AIRacer::vf57` | Method | React to other vehicles |
| `0x4C4330` | `AIRacer::DriveRaceRoute` | Method | Normal racing |
| `0x4C4BB0` | `AIRacer::ComputeDesiredSpeed` | `T(4)`, `ST0` | Glue and skill, at most the advised speed |
| `0x4C5650` | `AIRacer::vf28` | Method | Forward driving |
| `0x4C51F0` | `AIRacer::vf55` | Method | React to obstacles, steer around spike strips |
| `0x4C5A40` | `AIRacer::vf36` | Method | Restore full physics |
| `0x4BBD50` | `PathGraph::ComputeRemainingDistance` | `T(16)` | Remaining route length |
| `0x4BA7B0` | `PathGraph` add edge | `T(4)` | Joins ends less than 1 m apart |
| `0x4BDD60` | `PathTracker::SelectNextEdge` | `T(4)` | Graph navigation. Can keep an edge that leads back |
| `0x4BE050` | `PathTracker::GetRelativeSample` | `T(12)` | Resolve sample index |
| `0x4BE320` | `PathCursor::CountSamplesAhead` | `T(4)` | Limit look-ahead |
| `0x4BE990` | `PathCursor::SampleAhead` | `T(28)` | Road frame ahead. Used |
| `0x4BF880` | `AIEdge::BuildRoadFrame` | `T(8)` | Expand road sample |
| `0x4BF9E0` | `PathEdge::GetWorldPose` | `T(16)` | Position and rotation |
| `0x4CCBC0` | `AIEntity::RefreshCurrentSample` | `ECX` | Update path position. Used |
| `0x4CCC90` | `AIEntity::RefreshPathTracker` | Method | Update edges |
| `0x4CCE60` | `AIEntity::GetLateralPosition` | `T(0)` | Road offset |
| `0x4CCF60` | `AIEntity::GetRoadAlignment` | `T(0)` | Road alignment |
| `0x4CD1B0` | Spawn point search | `T(20)` | Path-based placement |
| `0x4CB410` | `Class_00663870::Class_00663870` | `T(8)` | Construct traffic car |
| `0x4CB620` | `Class_00663870::vf03` | Method | Recycle traffic. Used |
| `0x4CB6B0` | Siren check | `T(12)` | Does this traffic car make way |
| `0x4CBA30` | `TrafficCar::vf40` | Method | Traffic driving. Used |
| `0x4CBED0` | `TrafficCar::TrySpawnNearPlayer` | Method | Place traffic. Used |
| `0x4CC11E` | Direction branch | Branch | Select opposing traffic. Used |
| `0x4CC3B0` | `TrafficManager::RegisterCar` | Method | Register traffic car |
| `0x4CC3D0` | `TrafficManager::Initialize` | Method | Interval and slots |
| `0x4CC480` | `TrafficManager::UpdateSpawning` | `T(0)` | Request next car |
| `0x4CC528` | Traffic spawn call | Call | Filter reuse. Used |
| `0x4CFE60` | `AIRandom::Seed` | `C(4)` | Initialise AI random state |
| `0x4CFDB0` | AI random selection | Function | Select random value |

## Police and helicopters

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x4A8580` | `AIChase::SetPursuitLevelDuration` | Function | Configure levels 1–5 |
| `0x4A8600` | Pursuit start phase | Method | Enter active phase |
| `0x4A8660` | Begin pursuit | Method | Initialise timer and state |
| `0x4A8780` | End pursuit | Method | Store target timestamp |
| `0x4A8900` | Officer assignment | Method | Up to three officers |
| `0x4A8A70` | `AIChase::UpdateEscapeTimer` | Method | Escape countdown |
| `0x4A8B80` | Support due check | Method | Time or 50% threshold |
| `0x4A8BB0` | Backup request | `T(0)` | Request assistance. Used |
| `0x4A8BF0` | Helicopter timing | Method | Schedule activation |
| `0x4A8D00` | `AIChase::ReleaseHelicopter` | Method | Send helicopter away. Used |
| `0x4A8C20` | Pursuit result | Method | Arrest or escape |
| `0x4A8E90` | Arrest timer update | Method | Track arrest conditions |
| `0x4A8F20` | Arrest speed check | `T(4)` | Compare speed |
| `0x4A8F50` | Arrest timer expiry | `ECX` | Time threshold |
| `0x4A9030` | `CopAI::GetStateName` | Function | Nine officer states |
| `0x4A90B0` | `CopAI::GetEventName` | Function | Event names |
| `0x4A9160` | `AICop::AICop` | Constructor | Police entity |
| `0x4A9490` | `AICop::UpdateControls` | Method | Police driving |
| `0x4A9680` | `AICop::UpdateWaitingControls` | Method | Return a waiting officer to duty |
| `0x4A98C0` | `AICop::UpdateSpeedTrap` | Method | Officer at a speed trap, takes him off again |
| `0x4A9B00` | `AICop::DetectSpeeder` | Method | Radar detection |
| `0x4A9CD0` | `AICop::TryStartPursuit` | `T(8)` | Request pursuit. Used |
| `0x4A9D80` | `AICop::OnChaseLeft` | Method | Release an officer from a pursuit |
| `0x4A9FB0` | `AICop::OnCollision` | Method | Pursuit entry and stun |
| `0x4AA4F0` | `Cop::DetachFromChase` | Method | Clears the siren byte |
| `0x4AA530` | `Cop::AttachToChase` | Method | Sets the siren byte |
| `0x4AA960` | `ChaseManager::Reset` | Method | Clears all pursuits and officers. Sets the number of speed traps |
| `0x4AAC10` | `ChaseManager::BeginPursuit` | Method | Level and strategy |
| `0x4AAD15` | Human target branch | Branch | Level 1 for AI racers |
| `0x4AB090` | Roadblock availability | `T(4)` | Deployment check. Used |
| `0x4AB230` | Level 3 strategy | Method | Select support |
| `0x4AB3B0` | Level 4 strategy | Method | Select support |
| `0x4AB520` | Level 5 strategy | Method | Select support |
| `0x4AB6C0` | Backup tactic | Method | Assign assistance |
| `0x4AB7F0` | `ChaseManager::ReassignCop` | Method | Return an officer to the pool |
| `0x4ABB20` | `ChaseManager::Update` | Method | Speed traps and pursuits |
| `0x4ABDA0` | Pursuit phase dispatcher | Method | Update pursuit objects |
| `0x4ABED0` | `ChaseManager::CreateRoadblock` | `T(4)` | Create roadblock. Used |
| `0x4AC0D0` | Active pursuit update | Method | Support, arrest and escape |
| `0x4AC2E4` | Arrest branch | Branch | Suppress arrest. Used |
| `0x4AC370` | `ChaseManager::ProcessBust` | Method | Arrest sequence |
| `0x4AC630` | Arrest completion | Method | Clear sequence state |
| `0x4AC6E0` | `ChaseManager::EndChase` | Method | End a pursuit |
| `0x4AC73A` | Human target branch | Branch | Report an arrest to the race |
| `0x4AC9A0` | `ChaseManager::CheckRoadblockResult` | Method | Radio and outcome |
| `0x4ACB10` | `ChaseManager::UpdateHelicopterRequest` | Method | Reserve and activate helicopter |
| `0x4ACBE0` | `AIChase::LoadChaseDefs` | Method | Police configuration |
| `0x4AD480` | `ChaseManager::PositionBackupCops` | Method | 200 m behind the pursued car, at 100 mph |
| `0x4AD8D0` | `AICop::ComputePursuitRoute` | Method | Way to the target. Searches through `0x4BB120` |
| `0x4ADF90` | Pursuit tactic | Method | Target lag |
| `0x4AE140` | Pursuit target calculation | Method | Target point and speed. Lower limit of 160 km/h at `0x4AE88B` |
| `0x4A9E00` | `AICop::vf55` | Method | Obstacle check that leaves out the target of the pursuit |
| `0x4AEC10` | Roadblock location clearing | `T(0)` | Remove roadblock. Used |
| `0x4AEC50` | Location geometry | Method | Road dimensions |
| `0x4AEDE0` | Roadblock car placement | Method | Formation |
| `0x4AF090` | Spike strip spacing | Method | Geometry |
| `0x4AF450` | `RoadblockManager::SelectLocation` | `T(4)` | Select roadblock location. Slot `0x662834` |
| `0x4AF620` | Roadblock locations | Method | Build list |
| `0x4AF800` | `SpeedTrapManager::SelectLocation` | Method | Select speed trap |
| `0x4AFB60` | Speed trap locations | Method | Build list |
| `0x4BA1F0` | `AIRacer::OnChaseLeft` | `T(4)` | Release a racer, fresh tyres after an arrest |
| `0x4BFF70` | `Perp::vf55` | Method | Avoid strips and roadblocks or not |
| `0x4C0076` | Spike strip test of a fugitive | Call | Only besides the player |
| `0x4C01E0` | Fugitive projectile damage | Method | Additional damage |
| `0x4C0270` | `Perp::OnCollision` | Method | Arrest damage |
| `0x4C1E00` | `PlayerCop::ProcessTacticInput` | Method | Police controls |
| `0x4C2090` | Player officer target selection | Method | Pursuit target |
| `0x4C22F0` | Player helicopter request | Method | Request helicopter |
| `0x4C2440` | Player roadblock request | Method | Request roadblock |
| `0x4C25F0` | `PlayerCop::RequestBackup` | Method | Request backup |
| `0x4C2EC0` | `AIRacer::OnChaseJoined` | `T(4)` | Store and count the pursuit |
| `0x4C2EF0` | `AIRacer::OnChaseResult` | Method | Pull over after an arrest |
| `0x4C2F10` | Immunity check | Method | Restrict repeated pursuits |
| `0x4C2FC0` | `Racer::CheckSpikestripContact` | `T(0)` | Test the wheels and burst tyres |
| `0x4C3160` | Police threat classification | Method | Threat radius. Used |
| `0x4C7050` | `Spikestrip::Spikestrip` | Constructor | Create strip |
| `0x4C7330` | `Spikestrip::Deactivate` | `T(0)` | Remove a strip. Used |
| `0x4C7390` | `Spikestrip::Place` | `T(8)` | Position and rotation. Used |
| `0x4C7430` | Wheel contact check | `T(4)` | Generate tyre mask. Used |
| `0x4C77C0` | Spike strip search | Method | Register loaded objects |
| `0x4C7A50` | Strip availability | Method | Check pool |
| `0x4C7A80` | Strip reservation | `T(0)` | Reserve free strip. Used |
| `0x4B12A0` | `AIHelicopter::AIHelicopter` | Constructor | Create helicopter |
| `0x4B1860` | `AIHelicopter::Activate` | Method | Activate helicopter. Used |
| `0x4B1A60` | `AIHelicopter::UpdateEntity` | Method | Check target proximity |
| `0x4B1AE2` | Barrel drop call | Call | Projectile attack. Used |
| `0x4B1CD0` | `AIHelicopter::EndPursuit` | Method | Withdraw helicopter |
| `0x4B2210` | `AIHelicopter::UpdateTransform` | Method | Rotor movement |
| `0x4B2550` | `AIHelicopter::UpdateFlight` | Method | Flight states |
| `0x4B3120` | `AIHelicopter::UpdateAttackFlight` | Method | Target movement and fall time |
| `0x4B39A0` | Drop pattern | Method | Projectile movement |
| `0x4B3AC0` | Drop check | Method | Timing and drop window |
| `0x4B3D50` | `HelicopterManager::Load` | Method | Models and projectiles |
| `0x4B40C0` | Helicopter manager access | Function | Global instance |
| `0x4B42B0` | Helicopter reservation | Method | Find free helicopter |
| `0x4B47E0` | `HelicopterProjectile::HelicopterProjectile` | Constructor | Barrel object |
| `0x4B4AC0` | Projectile activation | Method | Drop barrel |
| `0x4B4EE0` | Projectile hit | `T(4)` | Extra spin and lift for the car, end of the barrel |
| `0x434510` | `GameObject` draw | `T(8)` | Model with the matrix at `+0x28` and the place at `+0x1C`. Its table entry is at `0x65DD3C` |
| `0x4B5030` | `AI::Proto::vf30` | `T(4)` | Step of a projectile: flames, contact, lifetime and damage. Its table entry is at `0x662B68` |

### Global police data

| Address | Symbol | Type | Purpose |
|---|---|---|---|
| `0x6998EC` | `g_chase_countdownHoldFraction` | `float` | Hold threshold 0.2 |
| `0x6998F0` | `g_chase_levelDurationSeconds` | Table | Duration per level |
| `0x699904` | `g_chase_minRadarRadius` | `float` | Minimum radar radius 40 |
| `0x69990C` | `g_chase_forwardSpeedLimitMph` | `float` | Forward limit 60 mph |
| `0x699910` | `g_chase_reverseSpeedLimitMph` | `float` | Reverse limit −15 mph |
| `0x699930` | `g_chase_SecondsImmunityBeforeFinish` | Data | Finish approach immunity |
| `0x699934` | `g_chase_autoDetectionEnabled` | Flag | Automatic detection |
| `0x699AB8` | `g_chase_copMeterThreshold` | Data | Police meter threshold |
| `0x699AC0` | `g_chase_startPursuitLevel` | `int` | Level selection input |
| `0x699AC4` | `g_chase_startPursuitStrategy` | `int` | Initial strategy setting |
| `0x699FE0` | `g_chase_spikestripSize` | `float` | Strip size |
| `0x699FE4` | `g_chase_fudgeSpacing` | `float` | Additional spacing |
| `0x69A048` | `g_heli_attackEnableDistance` | `float` | Attack activation distance |
| `0x69A04C` | `g_heli_projectileDropHeight` | `float` | Drop height |
| `0x69A108` | `g_heli_projectileMass` | Data | Projectile mass |
| `0x69A10C` | `g_heli_projectileElasticity` | Data | Projectile elasticity. No effect found |
| `0x703050` | `g_chase_threatGraceTicks` | `int` | Threat grace period |
| `0x703054` | `g_heli_activationDelayTicks` | `int` | Activation delay |
| `0x703058` | `g_chase_startPhaseTicks` | `int` | Pursuit starting phase |
| `0x70305C` | `g_chase_forceCopsWin` | `byte` | Force police victory. Used |
| `0x703060` | `g_chase_bustContactGraceTicks` | `int` | Arrest contact tolerance |
| `0x703064` | `g_chase_copBoredomTicks` | `int` | How long an officer waits for a distant racer. Used |
| `0x703090` | `g_chase_initialSpawnDelayTicks` | `int` | Initial police spawn delay |
| `0x703094` | `g_chase_maxBackupWaitTicks` | `int` | Maximum backup wait |
| `0x703098` | `g_chase_minBackupWaitTicks` | `int` | Minimum backup wait |
| `0x7030B0` | `g_chases` | `AIChase[2]` | Shared pursuits. Used |
| `0x703199` | `g_chase_forceRoadblockStrategy` | `byte` | Force roadblock strategy. Used |
| `0x70319C` | `g_chase_freezeCops` | `int` | Freeze police. Used |
| `0x70319A` | `g_chase_aiRacerPursuitActive` | `byte` | One pursuit of an AI racer at a time |
| `0x7031AC` | `g_helicopterManager` | Manager | Helicopter pool. Used |
| `0x703204` | `g_heli_maxFlightTimeTicks` | `int` | Maximum flight time |
| `0x703220` | `g_heli_projectileLifetimeTicks` | `int` | Projectile lifetime |
| `0x703348` | `g_chaseManager` | Manager | Pursuit management. Used |
| `0x7033DC` | `g_roadblockOwnerChase` | Pointer | Roadblock reservation |
| `0x7033E4` | `g_bustSequenceActive` | Flag | Arrest sequence active |

## Camera, track and rendering

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x4119C0` | `CameraSystem::CreateDirectors` | Method | Up to two directors |
| `0x411A60` | `CameraSystem::ResetDirectors` | Method | Reset camera stack |
| `0x40C250` | `CameraDirector::FindControllerById` | `T(4)` | Resolve camera ID |
| `0x40C300` | `CameraDirector::ActivateController` | `T(4)` | Activate controller |
| `0x40C3D0` | `CameraDirector::DeactivateController` | `T(4)` | Deactivate controller |
| `0x40C750` | `Camera::BuildView` | `T(4)` | View matrix. Used |
| `0x40CD00` | `CameraDirector::RefreshTrackedPosition` | `T(0)` | Streaming position. Used |
| `0x40CD70` | `CameraDirector::Update` | `T(0)` | Update camera |
| `0x40CFD0` | `CameraDirector::GetActiveCamera` | `T(0)` | Current camera block |
| `0x40D000` | `Class_0065d7cc::vf03` | `T(0)` | Create controllers |
| `0x40D070` | `CameraDirector::RebindTarget` | `T(4)` | Reconnect target |
| `0x40D1B0` | `CameraDirector::SetTarget` | `T(4)` | Change tracked vehicle. Used |
| `0x40D4C0` | `CameraDirector::PushController` | `T(4)` | Temporary camera |
| `0x40D530` | `CameraDirector::PopController` | `T(0)` | Previous camera |
| `0x40D590` | `CameraDirector::GetActiveControllerId` | `T(0)` | Current camera ID |
| `0x40D5E0` | `CameraDirector::GetEyePosition` | `T(4)` | Position of the active camera |
| `0x40D620` | `CameraDirector::ApplyToViewport` | `T(12)` | Camera and projection. Used |
| `0x40D644` | View construction call | Call | Free camera. Used |
| `0x40D690` | `CameraDirector::CycleDrivingCamera` | `T(0)` | Change driving camera |
| `0x40DD30` | `CameraDirector::CanStartJumpCamera` | `T(0)` | Jump trigger |
| `0x40DEB0` | `CameraDirector::UpdateJumpCamera` | `T(0)` | Roadside shot. Used |
| `0x40E730` | `CameraDirector::LoadMasterCameraSettings` | `T(0)` | Camera configuration |
| `0x40B410` | Camera collision | Method | Check obstructions |
| `0x408C70` | `CameraLookAtPoint::Update` | `T(4)` | Copy look-at target |
| `0x6D1E2C` | `g_cameraDirectors` | Pointer table | Two views. Used |
| `0x6D1E3C` | `g_selectedDrivingCameraIds` | Table | Selected driving cameras |
| `0x4380D0` | `Track::Track` | Constructor | Track object |
| `0x4382A0` | `PersistentTrack::Load` | Method | Textures shared by all sections. Used |
| `0x4389B0` | `Track::ReadDrivePathConfig` | Method | Lighting and nodes |
| `0x4392C0` | `ConsoleObj_guess::vf03` | Method | Load track |
| `0x4395B0` | `ConsoleObj_guess::vf05` | Method | Initial streaming window |
| `0x4396A0` | `Track::SetViewportNode` | `T(8)` | Reload section. Used |
| `0x4397A0` | `Track::GetViewportMesh` | `T(8)` | Obtain active mesh. Used |
| `0x439810` | `Track::RenderCompartments` | `T(4)` | Draw sections |
| `0x4399A0` | `Track::DrawReflection` | `T(4)` | Current section for the reflections |
| `0x4399F0` | `Track::DrawGlows` | `T(4)` | Track lights |
| `0x439A60` | `Track::DrawSunPass` | `T(4)` | Original sun pass |
| `0x439AA0` | `Track::UpdateStreamingDirection` | Method | Streaming direction |
| `0x439B50` | `Track::GetNextNode` | Method | Next node |
| `0x439C00` | `Track::GetPreviousNode` | Method | Previous node |
| `0x439D80` | `Track::RequestPrefetch` | Method | Prefetch section |
| `0x439F40` | `Track::UpdateStreaming` | Method | Normal window |
| `0x43A150` | `Track::ApplyReplayStreamingState` | `T(4)` | Apply recorded nodes |
| `0x43A3F0` | `Track::UpdateReplayStreaming` | `T(4)` | Replay streaming |
| `0x43A620` | `TrackNode::BuildCompartmentPath` | Method | Build `compNN.viv` path |
| `0x43A720` | `Track::UpdateViewportFog` | `T(12)` | Section fog |
| `0x43A780` | `Track::InitializeFog` | `T(0)` | Initialise fog |
| `0x43A7F0` | `Track::AdvanceStreamingWindow` | Method | Move section buffers |
| `0x43A910` | `TrackNode::BeginAsyncLoad` | Method | Start load |
| `0x43A970` | `TrackNode::PollAsyncLoad` | Method | Check prefetch |
| `0x43ABD0` | `GroundCache::Clear` | `C(4)` | Clear cache. Used |
| `0x43AC70` | `GroundCache::ProjectToGround` | `C(8)` | Find road height. Used |
| `0x43ADC0` | `GroundCache::GetHeightAboveGround` | Function | Ground query |
| `0x43AE10` | `GroundMesh::FindGroundFaceInCell` | Function | Face and acoustic data |
| `0x43B140` | `GroundCache::ResolveGroundFace` | Function | Search loaded mesh |
| `0x43B4F0` | `GroundMesh::ContainsPositionXZ` | `C(8)` | Section coverage. Used |
| `0x43E400` | `Surface::LookupFriction` | Function | Surface friction |
| `0x43F000` | `CollisionWorld::TraceSegment` | `C(28)` | Visibility and collision. Used |
| `0x4D8080` | `LevelManager::ParseLevelTables` | Function | Parse `level.dat` |
| `0x4D8790` | `World::DrawSpatialObjects` | `T(8)` | Draw world objects |
| `0x4D88A0` | `GOBManager::UpdateActiveObjectCells` | Method | Activate cells |
| `0x4D8AA0` | `GOBManager::FindNearestDrivePathIndex` | `T(4)` | Full path search |
| `0x4D8B30` | `GOBManager::UpdateDrivePathIndex` | Method | Incremental path search |
| `0x4D8CB0` | `GOBManager::GetDrivePathPose` | Method | Road position and rotation |
| `0x4D90F0` | `LevelManager::vf03` | Method | Load level data |
| `0x4D9A20` | `LevelManager::GetRecord` | `T(8)` | Level records including sun |
| `0x4D9A50` | `LevelManager::GetSpeechLocation` | Method | Radio location areas |
| `0x722F88` | `g_GOBManager` | Pointer | Drive path and world objects |
| `0x4D7710` | `Race::RenderFrame` | `C(4)` | Draw one race viewport |
| `0x4D7ECE` | World rendering call | Call | Lighting changes. Used |
| `0x4D788D` | Track light call | Call | Lamps and glows |
| `0x4D78FE` | Sun call | Call | Experimental sun glow |
| `0x4D7922` | Main scene ending | Call | 3D overlay. Used |
| `0x4D7985` | Reflection update | Call | Rear-view mirror and reflections |
| `0x54FD80` | `EAGL::BuildProjection` | `T(16)` | Projection and viewing volume |
| `0x550060` | `ViewPort::BeginScene` | `T(0)` | Install matrices |
| `0x550260` | `ViewPort::EndScene` | `T(0)` | End scene |
| `0x550310` | `ViewPort::TestSphere` | `T(8)` | Visibility |
| `0x562030` | `ViewPort::RegisterSymbols` | `C(0)` | Matrix symbols |
| `0x53E7C0` | `EnviroReflection::GetFaceTexture` | `T(4)` | Texture of one face |
| `0x53E7E0` | `EnviroReflection::Update` | `T(8)` | Choose the faces of the frame |
| `0x53EBF0` | `EnviroReflection::DrawFace` | `T(8)` | Draw one face |
| `0x53EC85` | Reflection track call | Call | Current section |
| `0x53EC99` | Mirror track call | Call | Track sections in the mirror |
| `0x53ECDD` | Mirror vehicle call | Call | Second vehicle pass in the mirror |
| `0x54E390` | `EAGLObject::Draw` | Method | Draw a model |
| `0x55D070` | Find a drawing command | Function | Walks a command stream, no limit. Used |
| `0x55E550` | `EAGL::DrawPart` | `T(4)` | Draw one part of a model. Used |
| `0x8465B8` | Projection matrix | `float[16]` | Projection |
| `0x846638` | `eagl_EAGL__ViewPort__gpViewProjection` | `float[16]` | Combined matrix |
| `0x846678` | `eagl_EAGL__ViewPort__gpViewMatrix` | `float[16]` | Camera transformation |
| `0x847068` | Direct3D 8 device | Pointer | Graphics device. Used |

## Fog, lighting, particles and skid marks

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x4361C0` | `FogSystem::FogSystem` | Constructor | Fog manager |
| `0x436230` | `FogSystem::BeginPhase` | `T(0)` | Begin fog phase |
| `0x436240` | `FogSystem::EndPhase` | `T(0)` | End fog phase |
| `0x436270` | `FogSystem::vf01` | `T(0)` | Initialise render states |
| `0x436320` | `FogSystem::vf03` | `T(0)` | Quality enable state |
| `0x436340` | `FogSystem::SetImmediate` | `T(28)` | Set fog directly |
| `0x436390` | `FogSystem::SetAndRamp` | `T(28)` | Set transition targets |
| `0x436490` | `FogSystem::RampFloat` | `T(28)` | Interpolate values |
| `0x436640` | `FogSystem::Apply` | `T(8)` | Apply fog. Used |
| `0x436D30` | `SunGlow::Initialize` | `T(16)` | Sun resource |
| `0x437010` | `SunGlow::Draw` | `T(8)` | Unused drawing method |
| `0x437540` | `TrackNode::BindCompartment` | Method | Bind `lightglow.dat` |
| `0x437D10` | `TrackNode::DrawGlows` | `T(0)` | Section lights |
| `0x43E4C0` | `TrackGlowManager::Initialize` | `T(8)` | Prepare glows |
| `0x43E940` | `TrackGlowManager::Draw` | `T(4)` | Iterate instances |
| `0x540660` | `Glow::DrawWorld` | `T(16)` | World glow |
| `0x540919` | Sun opacity | Instruction | Makes the sun transparent |
| `0x540AC0` | `Glow::DrawVehicle` | `T(16)` | Vehicle glow |
| `0x542540` | `ShadowManager::DrawVehicleShadow` | Method | Select shadow path |
| `0x5427D0` | `ShadowManager::DrawProjected` | `T(20)` | Projected shadow |
| `0x5429A0` | Shadow projection | Function | Project onto ground |
| `0x542F60` | `WorldLightManager::vf03` | Method | Load lighting |
| `0x542F90` | `WorldLightManager::SetDefaults` | Method | Default lighting |
| `0x5430F0` | `WorldLightManager::ReadLighting` | `T(0)` | Read lighting |
| `0x543570` | `WorldLightManager::GetLight` | `T(4)` | Light record |
| `0x4D58B0` | `InitPositionalLightSources` | Function | Fills the unused array once |
| `0x722B80` | `eagl_gpPositionalLightSources` | Table | Positional lights without a user |
| `0x412F00` | `VehicleRenderer::UpdateConstants` | `T(0)` | Material, damage and light |
| `0x413890` | `VehicleRenderer::DrawBody` | `T(4)` | Model and shadow |
| `0x432080` | `VehicleRenderer::DrawShadow` | Method | Shadow quality and ground |
| `0x42C010` | `VehicleModel::DrawGlows` | `T(4)` | Vehicle glow pass |
| `0x42C040` | `VehicleModel::UpdateLightStates` | `T(0)` | Update light groups |
| `0x42C08A` | Headlight call | Call | Normally disabled. Used |
| `0x42C0D1` | Police light call | Call | Flashing lights. Used |
| `0x4307C0` | `VehicleGlow::Load` | `T(8)` | Vehicle glow data |
| `0x430900` | `VehicleGlow::LoadDefinitions` | `T(4)` | Size and colour. Used |
| `0x430CF0` | `VehicleGlow::AttachGroup` | `T(8)` | Attach bones |
| `0x430EB0` | `VehicleGlow::UpdateBones` | `T(4)` | Update positions |
| `0x430FA0` | `VehicleGlow::Draw` | `T(8)` | Draw active glows |
| `0x431090` | `VehicleLightController::SetState` | `T(8)` | Enable light group. Used |
| `0x431D30` | `VehicleRenderObject::ApplySkinMaterials` | `T(8)` | Paint properties |
| `0x4CA860` | `AISystem::RenderVehicles` | Method | Draw active vehicles |
| `0x4CA9A0` | `AISystem::RenderVehicleSecondaryPass` | `T(4)` | Vehicle light pass |
| `0x41C6A0` | `CarParticle::Spawn` | `C(32)` | Spawn vehicle particle. Used |
| `0x41D020` | `CarParticle::Update` | `C(0)` | Age and move particles |
| `0x41D390` | Screen effect ageing | Function | Splatter lifetime |
| `0x41D470` | `CarParticle::DrawScreenEffects` | `C(4)` | Draw splatters |
| `0x41D760` | `CarParticle::DrawViewport` | `C(4)` | Draw particles and create splatters |
| `0x41DD60` | `CarParticle::DrawBillboards` | Function | Camera-facing particles by texture |
| `0x41E3B0` | `CarParticle::DrawStreaks` | Function | Movement triangles |
| `0x41ED00` | `CarParticle::LoadDefinitions` | `C(0)` | Load MPB and INI definitions |
| `0x555410` | `FSH::GetTextureRecord` | Function | Texture record behind the `USED` marker |
| `0x5E6E30` | `FSH::FindInfoChunk` | Function | Chunk of type `0x69` |
| `0x41F500` | `Car::EmitContactParticles` | Method | Contact sparks |
| `0x41F830` | `Car::EmitExhaust` | Method | Emitter 13 |
| `0x41F9B0` | `Car::EmitSurfaceParticles` | Method | Surface effects |
| `0x4171A0` | `Car::UpdateWheelEffects` | Function | Select surface effects |
| `0x4A3920` | `WorldParticleLOD::Load` | Method | World particle quality |
| `0x4A3C00` | `ParticleManager::Update` | Function | World particles and `-noparticles` |
| `0x4183E0` | `Car::UpdateWheelSkid` | `T(4)` | Per-wheel skid marks |
| `0x4CE340` | `SkidNode::Finish` | `ECX` | Complete mark. Used |
| `0x4CE820` | `SkidSystem::Draw` | `T(4)` | Draw marks |
| `0x4CED50` | `SkidSystem::RemoveNode` | `T(4)` | Remove mark. Used |
| `0x65D978` | Emitter loading list | Table | 19 requested names |
| `0x6D20F8` | Particle definitions | Table | Records of `0x98` |
| `0x6D42B0` | Vehicle particle pool | Table | 450 original records |
| `0x6E1E08` | Particle art | Table | 32 texture records |
| `0x6E2010` | Definition count | `int` | Loaded emitters |
| `0x703040` | World particle LOD | Pointer | Quality settings |
| `0x83EF98` | `g_ini_GlowDistScale` | `float` | World glow size |
| `0x6A6648` | `g_ini_GlowScale` | `float` | Distance scaling |

## Audio and speech

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x446530` | `AudioScreen::vf21` | Method | Five volume options |
| `0x512FA0` | `Music::ChooseNextTrack` | `C(0)` | Track selection. Used |
| `0x513220` | `Audio::LoadPlaylist` | `T(4)` | Music configuration |
| `0x513545` | First track call | Call | Initial selection. Used |
| `0x514C84` | Next track call | Call | Automatic selection. Used |
| `0x513EE0` | `VehicleAudio::LoadConfiguration` | Function | `audio\sfx\car.ini` |
| `0x4355E0` | `EngineAudio::LoadPlayerEngine` | `C(8)` | Load player engine. Used |
| `0x435430` | `EngineAudio::NormalizeRPM` | Function | RPM table index |
| `0x4348F0` | `EngineAudio::UpdatePlayerParameters` | `C(36)` | Transfer engine state |
| `0x4349E0` | `EngineAudio::UpdateLayerVoices` | Function | Mix engine layers |
| `0x4350A0` | `EngineAudio::UpdateBothPlayers` | Callback | Engine sound update |
| `0x519020` | `Sound::Play3D` | `C(48)` | Play spatial effect. Used |
| `0x519F00` | `VehicleAudio::UpdateViewports` | Function | Vehicle audio update |
| `0x51A2F0` | `VehicleAudio::GetListenerVelocity` | Function | Replay velocity path |
| `0x51A670` | `VehicleAudio::UpdatePlayerSounds` | Function | Player sounds |
| `0x51AB08` | Siren state read | Code | Separate siren sound. Used |
| `0x51AF70` | `VehicleAudio::UpdateOpponentSound` | Function | Other vehicle sounds |
| `0x51B990` | `VehicleAudio::LoadRaceCarBanks` | Function | Vehicle banks |
| `0x51BFE7` | Engine loading call | Call | Select sound donor. Used |
| `0x51C120` | `VehicleAudio::InitializeRaceEnvironment` | Function | Reverb resources |
| `0x51CA10` | `Audio::CalculateChannelGain` | `C(12)` | Channel volume. Used |
| `0x51D060` | `VehicleAudio::UpdateLocalEngine` | Function | RPM, throttle and gain |
| `0x51D15C` | Acoustic code read | Code | `Body+0x248`. Used |
| `0x51D247` | Engine gain call | Call | Low-volume correction. Used |
| `0x51E1E0` | `Audio::UpdateEnvironment` | Function | Change acoustic zone |
| `0x5160E0` | `TrackAudio::InitializeEnvironmentPresets` | Function | Reverb presets |
| `0x523320` | `Speech::FindLocation` | Method | Radio location |
| `0x5239D0` | `Speech::PlayBankLine` | `T(12)` | Play recording. Used |
| `0x523A90` | `Speech::PlaybackCallback` | Callback | Select speech line |
| `0x523AA9` | Speech line call | Call | Police radio filter. Used |
| `0x5241D0` | `RadioAudio::StopCurrentHandle` | `T(0)` | Stop speech group. Used |
| `0x524380` | `Speech::LoadEventsAndBanks` | Method | Load banks and events |
| `0x524C40` | `PoliceRadio::QueueEvent` | `T(44)` | Queue radio event |
| `0x63B330` | `SpeechEvents::ResolveLine` | `C(12)` | Resolve bank offset. Used |
| `0x638710` | `SpeechEvents::Dispatch` | Function | Probability selection |
| `0x5ECE10` | `EAAudio::Lock` | Function | Audio synchronisation |
| `0x5ECE30` | `EAAudio::Unlock` | Function | Audio synchronisation |
| `0x5ECE50` | `EAAudio::StopVoice` | Function | Stop voice |
| `0x5ECEB0` | `EAAudio::SetVoicePitch` | Function | Pitch |
| `0x5ECF50` | `EAAudio::SetVoicePosition` | Function | Spatial position |
| `0x5ED000` | `EAAudio::SetVoiceGain` | Function | Voice gain |
| `0x5ED150` | `EAAudio::StartBankVoice` | Function | Start bank patch |
| `0x5ED270` | Remove a sound bank | `C(4)` | Stops its voices |
| `0x5ED460` | Register a sound bank | `C(8)` | Bank data in memory, 8 = success |
| `0x5ED620` | `EAStream::SetGroupGain` | `C(8)` | Stream volume. Used |
| `0x5EE210` | `EAStream::ClearGroup` | `C(4)` | Clear streams. Used |
| `0x5EE910` | `EAStream::GetEntryInfo` | `C(8)` | Stream information |
| `0x5EF050` | `EAAudio::ApplyVoiceVolume` | Function | DirectSound or software mixer |
| `0x5EF150` | `EAAudio::CalculateVoiceVolume` | Function | Final quantisation |
| `0x5EFE40` | `EAAudio::AllocateVoice` | Function | Priority and replacement |
| `0x5F2910` | `EAAudio::OpenDirectSound` | Function | Open audio device |
| `0x638440` | `DirectSoundCreate_Thunk` | Import | DirectSound |
| `0x6E26E8` | `g_playerEngineObjects` | Pointer table | Player engine state. Used |
| `0x7930E4` | `g_vehicleEngineConfigs` | Table | Records of `0x34` |
| `0x79377C` | `g_environmentHardwarePresets` | Table | Hardware reverb |
| `0x79379C` | `g_environmentSoftwarePresets` | Table | Software reverb |
| `0x79D6FC` | `g_currentMusicIndex` | `int` | Current track. Used |
| `0x79D704` | `g_musicStreamGroup` | Data | Music stream group. Used |
| `0x79D708` | `g_ini_numtunes` | `int` | Playlist size. Used |
| `0x79D8F8` | `g_musicPaths` | Table | Audio stream paths. Used |
| `0x82E838` | `g_speechBankRows` | Table | 450 records of `0x60`. Used |

## Replay and network sessions

| Address | Symbol or role | Type | Purpose |
|---|---|---|---|
| `0x532D00` | `Replay::Replay` | Constructor | Replay object |
| `0x532DD0` | `Replay::AllocateBuffer` | `T(0)` | Reserve 21,600 records |
| `0x532E70` | `Replay::FreeBuffer` | `T(0)` | Release recording |
| `0x532E90` | `Replay::ResetCursors` | `T(0)` | Reset cursor and count |
| `0x532EA0` | `Replay::LevelDeinit` | `T(0)` | Level shutdown diagnostics |
| `0x532EB0` | `Replay::vf05` | `T(0)` | Initialise replay state |
| `0x532F30` | `Replay::RecordDrivingCommand` | `T(8)` | Input and metadata |
| `0x533010` | `Replay::GetStreamingState` | `T(12)` | Read streaming information |
| `0x533040` | `Replay::GetStreamingFlag` | `T(8)` | Streaming flag |
| `0x533060` | `Replay::GetStreamingNode` | `T(8)` | Streaming node |
| `0x533080` | `Replay::GetPreviousCommand` | `T(8)` | Previous command |
| `0x5330C0` | `Replay::ReadDrivingCommand` | `T(8)` | Check X and read input. Used |
| `0x533123` | Reference X comparison | Code | Synchronisation check |
| `0x5331D0` | `Replay::SetFilename` | `T(4)` | Copy filename |
| `0x533210` | Named file stub | `T(8)` | Incomplete file opening |
| `0x533240` | `Replay::ResetDefaultFilename` | `T(0)` | Set `replay.hp2` |
| `0x533260` | `Replay::SealRecording` | `T(0)` | Set playback limit |
| `0x533270` | Default file stub | `T(0)` | Incomplete default file path |
| `0x5332A0` | Empty operation | `T(0)` | No processing |
| `0x5332D0` | File state check | `T(0)` | Special state |
| `0x5332E0` | File state check | `T(0)` | Additional special state |
| `0x4A7707` | Replay read call | Call | Input playback. Used |
| `0x45D670` | `FrontEnd::RunReplay` | `T(0)` | Start replay. Used |
| `0x45D85E` | Set replay flag | Code | Mark playback |
| `0x45D868` | Replay level reset | Call | Reinitialise world |
| `0x48A540` | `HP2ReplayControls::OnButtonEvent` | Method | Playback GUI events |
| `0x48A820` | `HP2ReplayControls::ChangeSpeed` | `T(4)` | Playback speed. Used |
| `0x48A950` | `HP2ReplayControls::OnKey` | `T(8)` | Playback keys. Used |
| `0x48AEE0` | `RaceGUI::RegisterInterfaceClasses` | Function | Register replay controls |
| `0x48C280` | `HP2ReplayControls::Factory` | Function | Create playback interface |
| `0x48DD10` | `ReplayScreen::Initialize` | Method | Theatre test entries |
| `0x48DF30` | `ReplayScreen::OnButtonEvent` | Method | View and Delete |
| `0x48E260` | `ReplayScreen::Factory` | Function | Create theatre |
| `0x6605C8` | `g_replaySpeedTable` | Table | Six playback speeds. Used |
| `0x6605F8` | `HP2Pause::vftable` | VT | Original pause interface. Used |
| `0x6609D8` | `HP2ReplayControls::vftable` | VT | Playback interface. Used |
| `0x660DD0` | `ReplayScreen::vftable` | VT | Replay theatre |
| `0x665208` | `Replay::vftable` | VT | Replay subsystem |
| `0x6A502C` | `s_defaultReplayFilename` | String | Default filename |
| `0x69AA7C` | `g_aiRandomState` | Table | Six AI random state words |
| `0x4E3FA0` | `NetworkGame::NetworkGame` | Constructor | Network session |
| `0x4F2740` | `Server::Server` | Constructor | Server management |
| `0x4DAD40` | `Client::Client` | Constructor | Client management |
| `0x4E49A0` | `Game::IsNetworkSession` | `C(0)` | Network status |
| `0x4B9940` | `AINetCar::vf40` | Virtual | Network driving control |

[Handbook](README.md) · [Previous: How the systems connect](16-system-connections.md) · [Next: Open questions](18-open-questions.md)
