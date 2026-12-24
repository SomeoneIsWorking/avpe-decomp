# Tutorials

The five tutorials are missions whose steps are `G…Trigger` objects, each followed by the `GTutorialGoalAction` it sets off.
A trigger's `Process__8GTrigger` base keeps `+0x15C` (enabled), `+0x170` (its condition holds), `+0x1B0` (running: the triggers
before it hold) and `+0x1B1` (latched). Its own data starts at `+0x24C`, mostly a clock value that must be later than the
one at which it began to run.

Most triggers do not watch the units. They read what the menus and the camera write down when the player uses them, so an
order given by calling `GAvPPointer` directly is carried out but not counted.

| trigger | reads |
|---|---|
| `GCameraLookingAtLocationTrigger` | the camera's place; with its `+0x250` set, `GAvPCamera+0x22C..+0x234`, where the minimap last sent the camera |
| `GDoubleClickTrigger` | `GInGameMenu+0x2BC` |
| `GDeselectTrigger` (adding a unit) | `GInGameMenu+0x2A0` time, `+0x2A4` units added, `+0x2A8` units before |
| `GAttackingTrigger` | any unit inside radius `+0x250` of the trigger; it compares a state with itself, so the order does not matter |
| `GCommandMenuUpTrigger` | `GInGameMenu+0x293`, the order card is up |
| `GWaypointsSetTrigger` | `GInGameMenu+0x2C8` time, `+0x2CC` count |
| `GJumpedToBattleEventTrigger`, `GJumpedToBaseTrigger` | `GInGameMenu+0x2C0`, `+0x2C4` |
| `GGroupingTrigger`, `GGroupSelectedTrigger` | `GInGameMenu+0x2F0`, `+0x2F4` |
| `GOrderingScreenAccessedTrigger` | `GInGameMenu+0x2F8`, the ordering menu opened; `+0x2FC` closed |
| `GGatheringTrigger`, `GAlienGatherTrigger` | `GInGameMenu+0x2D0` time, `+0x2D4` from, `+0x2E0` to |

Also there: `+0x29C` an order on the minimap, `+0x2AC` an attack-move and its place `+0x2B0`, `+0x2EC` a hive node. The places
of a route are the `ZArray` at `+0x300`, of a gathering at `+0x318`, of a patrol at `+0x330`.

**Gathering.** The card sends `CGatherResourcesMessage`, 0x28 bytes, to `GAvPPointer::OnReceiveMessage`: `{0x7A, 0, 8, from x y z,
10.0, to x y z}`. Aliens carry bodies from the first place to the second. Predators take the skulls at one place, and the
second is `NowhereVector`.

**Buttons in texts.** `TheFont`'s bytes from `0xA9` to `0xB4` are pictures: Square, Circle, Triangle, Cross, R1, R2, L1, L2, then
the d-pad with up, down, left or right lit. The other fonts lack most of them; in `TitleFont` `0xAC` is the registered sign.

**The texts on the screen.** `GTutorialGoalAction::Process` gives the string at its `+0x274` to `GScrollingTextManager::Print`,
which makes a `CRender` with a copy of the text for each new one. The entry keeps the original's address at `+0x7C`, by which
`Print` knows one that is already shown. `Align` puts the entries under each other: the manager has their
pointers at `+0x34` and their count at `+0x38`, and entry `n` gets the height `+0x70 = [+0x48] + [+0x54] * (n + the line breaks in the
originals before it)`.
