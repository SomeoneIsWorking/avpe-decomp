# Pointer, selection and camera

`GfsPointer` is the engine's cursor; `GAvPPointer` (singleton `0x00367720`) is the one in missions,
with a class per species. The code was written with a mouse in mind: there are press and release
handlers for two buttons, an absolute mode and edge scrolling.

## Input types

`GAvPPointer::SetInputType` (`0x001B18E0`) stores the type at `+0x224`:

- 0 and 2: relative. `Input_UpdatePosition` (`0x001B51A0`, base `0x0012E9F0`) adds the input to the
  position, clips it to the screen, hit-tests menus (`MenuCheck`, twice: once in each class) and
  calls `CheckBorderPan` (`0x001B4740`), which moves the camera while the pointer is in the outer
  eighth of the screen.
- 1: absolute. `GfsPointer::Input_UpdatePositionAbsolute` (`0x0012EAB0`) takes pixels, ignores a
  point outside `CRenderer::GetResolution` (`0x00137B30`, a rectangle of floats). It never scrolls.

`SetSelectorMethod` (`0x0012DA50`) is the base class's own relative/absolute switch. The camera sets
the input type too, whenever it is moved with the pad.

`GAvPPointer::RegisterInput` (`0x001B4F90`) registers `PointerUpdatePosition`,
`PointerMouseButton1Activate`/`DeActivate` and the same for button 2 (names from `0x002E1810`,
descriptors at `0x002E17A8`). The four button handlers ignore their argument.

## Selection

- Press 1 (`Input_PressMouse1`, `0x001B52C0`) calls `SelectChanging(true)` (`0x001B26A0`).
  `ResetPointer` sets the grow flag `+0x1B8` and, in type 1, takes the camera's inputs away until
  the release.
- While the flag is set `UpdateGrowBox` (`0x001B44B0`), the last call of `GAvPPointer::Process`
  (`0x001B1AA0`), widens the box around the press point every frame: corners `+0x188` (min) and
  `+0x194` (max), drawn as a disk (`+0x10C`) once 25 pixels wide. In types 0 and 2 the pointer
  position is written into `+0x194`, so the box follows the cursor instead.
- Release 1 (`Input_ReleaseMouse1`, `0x001B52D0`) calls `SelectChanging(false)`: the box is clipped
  and virtual `+0x100` selects. `GfsPointer::Select` (`0x0012DC30`) takes everything whose screen
  bounds overlap the box; a box of 15 pixels or less takes the one nearest its centre. The second
  argument of `SelectChanging` keeps the old selection and toggles a clicked unit. Then
  `GInGameMenu::Refresh` (`0x00279670`) shows the menu that fits.
- A release within 0.5 s of the last one (`+0x1CC`, game time) calls `DoubleClickSelectChanging` (`0x001B2790`): every
  unit on screen of the first selected unit's UI class.
- The selection is the `ZArray<GMarkSelect*,32>` at `+0x1B0`; a mark holds its unit at `+0xA8`.
  `MakeSquad` (`0x001B1F50`) turns it into a squad object.

## Orders

- `Input_ReleaseMouse2` (`0x001B5310`) calls `CommandMove` (`0x001B3A50`): message `0x60039`, type 5,
  sent by `Move` (`0x001B3C50`) to the unit or the squad. `GUnit::SendCommand` keeps the accepted
  message at unit `+0x460`.
- The pad's context order is Circle. While units are selected the game registers one button for what
  is under the pointer: `GDwimMenuButton` (vtable `0x0035B9A0`: attack, pick up, enter; attack is
  message `0x60030`) or, over ground, `GMoveDwimMenuButton` (vtable `0x0035B8A0`). Press runs its focus
  key, release its hotkey: `GMenuItem` `0x00120F90` and `0x00120F40`, for the move button `0x0027C530`
  and `0x0027C3A0`, which turn the formation while held.
- `GSelectMenuButton::HotKeyActivate` (`0x0027CAA0`) is the pad's Cross: selection through
  `SelectChanging`.

- The order card's place orders, without the card: `CommandAttackMove(NowhereVector)` and `CommandMove(NowhereVector)`
  take the place under the pointer; for a patrol add places to `GInGameMenu+0x330`, then `AddPatrol` and
  `WaypointSetDone`; for a route add places to `GInGameMenu+0x300`, then `CommandMove(ZArray*)`. The pointer's place in
  the world is at `+0x1A0`.
- Any message reaches every selected unit through the pointer's `OnReceiveMessage`. `CCommandCancelMessage` (id `0x7D`,
  handle 0, type 5) stops them: it clears the unit's target, guard, waypoints and move. The original has no button for it.
- A squad answers an order after up to a second, one unit after another, and each unit aims at its own place around the goal.
- `CPathFinder::GetPath` (`0x00129E70`) looks at the clock for every node, so most of a frame's own time is spent in it.
  A `Command*` call made from outside must wait for the frame's end (`VSync`): one that cuts into a frame is lost about
  once in fifteen times, for the whole squad.
- The ground's height at a place: `GfsWorld::GetHeight(CVector&, viewport)`, the viewport being the halfword at
  `GAvPCamera+0x220`.
- Virtual `+0xB8` of the pointer selects nothing, `+0xFC` adds one unit by handle; `GInGameMenu::Refresh` then shows the
  menu that fits.
- The context (`+0x1BC`) follows the pointer one frame later.

## Camera and minimap

`GAvPCamera` (singleton `0x003676F0`, constructor `0x001ADED0`):

- `Input_GPMove` (`0x001AF140`) moves by `x, y`; the movement is kept at `+0x158`. It sets the
  pointer's input type to 1, or 2 when `bGamePadMouse` (`0x003676F4`) is set.
- `Input_GPRotate` (`0x001AF240`) and `Input_GPZoom` (`0x001AF480`) work on the minimap's camera
  pointer unless `+0x238` says otherwise (`MoveCamPointerPos`), or turn the camera (`Gyrate`).
  So the pad has no zoom of the view. `Gyrate(zoom, pitch, turn, at once)` is the developers' own: it keeps the pitch
  within 0.5 to 1.1 and the distance within 10 to 45 (only with bit `0x40` of the input mode).
- It looks at `+0x10C` ("LookAt") from there plus `+0x13C` ("Offset"); both are read each frame. A Marine mission has the
  offset (0, 21.4, 26.7), a distance of 34.
- `Move(CVector)` (`0x001AF660`) jumps to a place in the world.
- `bMoveRotationMode` (`0x00368850`) makes a move turn the formation instead.

`GMiniMap` (`0x00367F40`, its menu `0x00367F44`) keeps its cursor at `+0xBC0` and the camera pointer
at `+0x250`. `GMiniMap::GoToBattleEvent` jumps to the last fight.

`GMiniMap::SetUpCorners` (`0x00215420`) runs every frame. It reads the map's rectangle from its button (`0x00367F44`): two
pairs of corners as integers, small at `+0x248` and enlarged at `+0x258`, blended by the map's `+0x564`. The map keeps its
own shape in the middle of that rectangle, and the fog of war gets the same corners.
