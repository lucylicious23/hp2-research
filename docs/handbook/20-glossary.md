# 20. Glossary

## Contents

- [A to C](#a-to-c)
- [D to G](#d-to-g)
- [H to P](#h-to-p)
- [R to Z](#r-to-z)

## A to C

| Term | Meaning |
|---|---|
| ABI | Application binary interface. The rules for passing arguments, returning values and using registers. |
| Actor | A drawable or animated object managed by the engine. |
| AI | Artificial intelligence. |
| `AIPlayer` | Driver class used for a human racer. |
| `AICop` | AI-controlled police officer. |
| `AIRacer` | AI-controlled racing driver. |
| AoS | Array of structures. A sequence of complete records in memory. |
| ASI plugin | An extension library loaded into the game process. |
| Assembly | A human-readable representation of machine instructions. |
| Asset | A resource used by the game, such as a model, texture or sound. |
| `Body` | A physical rigid body with position, orientation and movement. |
| Bone | A named transformation or attachment point in a skeleton. |
| Bust | An arrest by the police. |
| Byte | Eight bits. |
| Cache | Stored data that avoids repeated calculations or loading. |
| Callback | A function another system calls when an event occurs. |
| Calling convention | The rules for passing arguments to a function and returning its result. |
| `CameraDirector` | The manager of camera controllers and their targets. |
| `Car` | The main vehicle object containing dynamics, control state and references to related objects. |
| `cdecl` | An x86 calling convention in which the caller normally removes the stack arguments. |
| Chase | A shared pursuit instance containing a target, officers and a timer. |
| Clip plane | A boundary of the camera's visible volume. |
| Compartment | A physical track section with its own resources. |
| CRC | Cyclic redundancy check. A checksum used to detect changes or corruption. |
| Cut content | Resources or features that survive development but receive little or no use in the released game. |

## D to G

| Term | Meaning |
|---|---|
| D3D8 | Direct3D 8, the graphics interface used by the PC executable. |
| Decompiler | A tool that reconstructs a higher-level representation of machine instructions. |
| Detour | A redirection of an existing execution path to additional code. |
| DirectInput | A DirectX interface for keyboards, controllers and other input devices. |
| DirectSound | A DirectX interface for audio output. |
| Dispatcher | A function that directs events or states to the appropriate handler. |
| Doppler effect | A change in perceived pitch caused by relative movement between a source and listener. |
| DWORD | A 32-bit value occupying four bytes. |
| EAGL | EA Graphics Library, used for graphics and resource management. |
| `ECX` | An x86 register that typically holds the object pointer for MSVC `thiscall` methods. |
| ELF | Executable and Linkable Format. The object format used by the game's `.o` resources. |
| Emitter | A definition or source that creates particle effects. |
| Entity | A logical game instance, such as a driver, helicopter or spike strip. |
| Escape | Successful completion of a pursuit without arrest. |
| Far plane | The distant boundary of the camera's visible volume. |
| `fastcall` | A calling convention that passes certain arguments in registers. |
| FFB | Force feedback, including physical responses through steering wheels and controllers. |
| `float` | Usually a 32-bit floating-point number. |
| FOV | Field of view. The camera's viewing angle. |
| FPS | Frames per second. |
| Frame | A rendered image or one pass through frame processing. |
| FSH | EA's texture resource container. |
| Ghidra | A tool for analysing and decompiling executable programs. |
| Glue | The game's term for adjusting AI speed according to race position. |
| Glow | A luminous graphical effect, often drawn facing the camera. |
| GOB | The name used by the game's world object management system. |
| Graph | A set of nodes connected by edges, used here to describe roads and routes. |
| `GroundCache` | Cached information about the most recently resolved ground surface. |
| `GroundFace` | An individual surface in the collision mesh. |
| GUI | Graphical user interface. |

## H to P

| Term | Meaning |
|---|---|
| Handle | An indirect identifier for a managed object. |
| Hook | An intervention at a particular point in an existing execution path. |
| Hot-plugging | Connecting a device while the application is running. |
| HUD | Head-up display. The on-screen information shown during a race. |
| Image base | The starting virtual address of a loaded executable image. |
| INI | A text configuration format organised into sections and key-value pairs. |
| Integration | Calculating new positions and movement from velocities and accelerations. |
| Kinematic movement | Movement controlled directly through a desired position or velocity without full force simulation. |
| LOD | Level of detail. The selection of graphical complexity and related quality settings. |
| Mesh | A collection of points and surfaces used for drawing or collision. |
| Mipmap | A prepared lower-resolution version of a texture. |
| MSVC | Microsoft Visual C++, the compiler family used for the game. |
| Near plane | The nearest boundary of the camera's visible volume. |
| Node | A logical point or record in a route or graph. |
| Offset | The distance of a field from a reference address. |
| Overlay | Additional information drawn over an image. |
| PE | Portable Executable, the Windows program and library format. |
| `Perp` | Short for perpetrator. A specialised AI fugitive. |
| Pitch | Rotation around a vehicle's lateral axis, or the frequency-related property of a sound. |
| Pointer | A value containing a memory address. |
| Pool | A reserved or managed memory area for a group of objects. |
| Prefetch | Loading a resource before it becomes immediately necessary. |
| Projection matrix | A matrix that projects three-dimensional camera coordinates towards the screen. |
| Prototype | A prepared object description used to initialise an instance. |

## R to Z

| Term | Meaning |
|---|---|
| Replay | Playback of a race, primarily by simulating the recorded driving commands again. |
| Reverb | Reverberation or an acoustic environment effect. |
| Rigid body | A physical object whose shape is treated as fixed during body simulation. |
| Roadblock | A police obstruction placed across the road. |
| Roll | Rotation around a vehicle's longitudinal axis or a camera's viewing direction. |
| RPM | Revolutions per minute. |
| RTTI | Run-time type information for C++ classes. |
| Rubber banding | Adjusting AI speed to influence the gaps between racers. |
| Sample | A point on a curve or path. In audio, it can also mean a recorded sound or one measured audio value. |
| Seed | An initial value for a pseudo-random number generator. |
| Shader | A graphics program or calculation stage that processes geometry or pixels. |
| Skin | A paint job or texture variation of a model. |
| Slot | A fixed position in a management table. |
| Spawn | The creation or activation of an object in the world. |
| Sphere map | A texture-based approximation of environment reflections. |
| Spike strip | A police device that punctures tyres. |
| Spline | A curve interpolated through or along a set of control points. |
| Stack | Memory used for function calls and local data, or a last-in-first-out collection. |
| State machine | A system that changes its behaviour according to its current state and incoming events. |
| Streaming | Loading and releasing resources while the game runs. |
| Stride | The distance in bytes between consecutive array records. |
| Stub | A placeholder function with little or no remaining behaviour. |
| `thiscall` | An MSVC x86 convention for object methods, usually with the object pointer in `ECX`. |
| Tick | One discrete simulation step. |
| `TraceSegment` | A collision query along a line between two points. |
| VA | Virtual address within a loaded program. |
| `VehicleModel` | The graphical representation of a vehicle. |
| View matrix | A matrix that transforms world coordinates into camera coordinates. |
| Viewport | An individual view with its own camera and rendering configuration. |
| VIV | EA's archive format based on the `BIGF` structure. |
| Vtable | A table of virtual methods used by a C++ object. |
| Widget | A GUI element such as a button, display or selection list. |
| XInput | A Microsoft input interface for Xbox-compatible controllers. |
| Yaw | Rotation around the vertical axis of a vehicle. |

[Handbook](README.md) · [Previous: Method](19-method.md)
