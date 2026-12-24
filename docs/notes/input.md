# Input

`CPS2Input` polls the pad, `GPS2InputDevice` (a `GInputDevice`, singleton `0x00366E68`) turns it into
named inputs and calls whatever is registered for them. Menus, the pointer and the camera all work
through that registry.

## Pad

`CPS2Input` hangs off the device at `+0x34`. `CPS2Input::PollDevices` (`0x0017DDE0`) runs the libpad
state machine; `GetControlValue` (`0x0017E220`) and `GetDigitalInput` (`0x0017E5C0`) read the result.

| field | what |
|---|---|
| `+0x404`, `+0x408` | port, slot |
| `+0x40C` | flags: `0x01` active, `0x10` reading, `0x40` last read good; `0x02`, `0x04`, `0x08` state or mode negotiation under way |
| `+0x414` | libpad state; 2 and 6 are ready |
| `+0x41C` | previous report, 32 bytes |
| `+0x43C` | current report: status, mode/length, buttons at `+0x43E` (active low), sticks from `+0x440` (`rx ry lx ly`, centre `0x80`) |

Mode setup fills both reports with `0xFF`, so input is only real once neither negotiation bit is set
and both reports are valid. A menu can be on screen before that: a button held through the
negotiation is never seen by the game. Control index 9 is Cross, mask `0x0040`
(`GetDigitalInputBitMask`, `0x0017E460`).

`GInputDevice::LoadGamepadTbd` (`0x00114250`) picks the longest matching controller name and loads
`Gamepad<name>.tbd`, the map from physical controls to named inputs. The names it knows are
`DualShockPS2`, `ThrustMaster`, `HammerHead`, `HammerHeadUSB` and `DualShockPC`.

## Callback registry

`GInputDevice+0x48` is a `ZArray<CCallbackTrigger,32>`: data, count, capacity (it grows by 32).
An entry is `0x18` bytes: owner handle at `+0x08`, member function descriptor at `+0x0C` (three
words, the function at `+0x14`).

`GInputDevice::Process` (`0x00114490`) walks the registry and calls each entry whose input fired at
`0x001147CC`: `$a0` the owner, `$a1` the `CInputData` at device `+0xAC`, `$a2` the `CInputDef`, `$t9`
the descriptor. The delay slot stores the current value into the buffer and `__ptmf_scall` makes the
call. Nothing is dispatched on a frame in which no registered input fires, which in an idle mission
is most frames. `CInputData` begins with `float x, y`. `+0xA8` is the index of the entry being
walked (signed; a callback may walk the inputs itself, from its own index) and is only reset at the next `Process`; after the walk the inputs already used this frame
(`+0x6C`) are cleared by a call that returns to `0x00114804`.

The callbacks of a deleted owner stay registered until their input next fires; their handle no longer
resolves.

`Register` takes a handle, so an object without one (a `GScrollingTextDisplay` in a menu) cannot own
a callback. A callback may run for a while: menus load files and play sounds, which sleep the thread
(`SleepThread`, `0x002B3D40`) or spin in `sceSifCheckStatRpc` (`0x002B71A0`) until the IOP answers.

## The mission camera

`GAvPCamera` (singleton `pThe__10GAvPCamera`) looks at `LookAt` (`+0x10C`) from there plus `Offset` (`+0x13C`, z up), a vector
no mission changes: all of them start from the one record on the disc, (0, 21.395, 26.743), 34.2 away and 51 degrees above the
ground. The constructor copies it to `+0x14C`, which no function of the camera reads; after a load it holds the saved `Offset`.

`Gyrate` (`0x001AF780`) turns, tilts and zooms by changing `Offset`; with bit 6 of the input device's mode it holds the tilt
between 0.5 and 1.1 and the distance between 10 and 45. `Input_GPRotate` and `Input_GPPitch` reach it only while `+0x238` is
set, by `CycleMode`, which an entry of the cheats menu calls; else the right stick is the minimap's. A changed `Offset` is enough: `Move` turns the scroll direction by
the heading (`GetAngle`), and picking, orders and the view shown on the minimap follow. Seen live at any heading.
