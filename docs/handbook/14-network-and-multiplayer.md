# 14. Network and multiplayer

## Contents

- [Network architecture](#network-architecture)
- [Network vehicles](#network-vehicles)
- [Multiplayer race flow](#multiplayer-race-flow)

## Network architecture

The PC game contains LAN and Internet session management, lobby interfaces, separate client and server classes, dedicated server support, GameSpy components, network vehicles and prediction code.

| Subsystem or function | Address or offset |
|---|---|
| `NetCryptSystem` | `G+0x0C` |
| `NetworkGame` | `G+0x68` |
| `Server` | `G+0x6C` |
| `Client` | `G+0x70` |
| `NetworkGame::NetworkGame` | `0x4E3FA0` |
| `Server::Server` | `0x4F2740` |
| `Client::Client` | `0x4DAD40` |
| `Game::IsNetworkSession` | `0x4E49A0` |
| `AISystem::CreateNetCar` | `0x4C9AE0` |
| `AINetCar::vf40` | `0x4B9940` |

`Game::IsNetworkSession` examines the server state at `Server+0x2C` and the client state at `Client+0x44`.

A non-zero value in either field identifies a network session in this check.

The result affects race flow, simulation startup, camera behaviour and replay handling.

## Network vehicles

The AI system creates a separate `AINetCar` entity for a remote driver.

Its vtable is `g_vftable_AINetCar` at `0x662C90`. The object occupies `0x2D8` bytes.

It uses its own control and synchronisation paths.

`NetworkPhysics::PredictVehicle` at `0x4F1C40` is one example of a network prediction routine that reads global gravity.

This connects network prediction with the same physical parameters used during local driving.

**Not confirmed.** The complete packet layout and division of simulation responsibilities between the server and client remain unresolved.

## Multiplayer race flow

`Game::RunRaceFlow` at `0x45ABC0` has a separate network branch.

It clears the replay state at `GR+0x8C`. In the examined branch, result codes `0x12`, `0x15` and `0x16` can be translated to `0x13`.

The normal offline replay, results and end-menu sequence therefore does not apply unchanged to a network race.

The simulation also considers network session state before advancing vehicle physics. The dedicated server path can omit much of the ordinary local world update.

The normal replay buffer contains no established complete recording of remote player and server state.

Most practical tests described in this handbook concern local single-player races. Their behaviour in multiplayer remains unconfirmed.

See [the original lobby options](15-cut-content.md#lobby-options) and [developer switches](15-cut-content.md#developer-switches).

[Handbook](README.md) · [Previous: Replay system](13-replay-system.md) · [Next: Cut content](15-cut-content.md)
