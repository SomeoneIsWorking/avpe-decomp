# Menus and HUD

## GMenu

- There is no pointer to "the open menu": it is the owner of the registered
  `GMenu::InputUp/Down/Left/Right/InputAnalog/InputActivate` callbacks (`0x00124C10`, `0x00124C00`,
  `0x00124BF0`, `0x00124BE0`, `0x00125230`, `0x00124BD0`). `GMenu::Input` (`0x00125330`) takes Up 0,
  Down 1, Left 2, Right 3, Activate 4. The focused item's handle is at `+0x26C`.
- `GMenu::Cancel(menu, item)` (`0x00124C20`, virtual `+0xFC`) hides the menu and, only when given an
  item, tells the parent (`+0xD8`) to show itself. Called without one, the parent stays blank.
- `GMenu::ItemActivated` (`0x00124EF0`) reads the item's action; `LoadMenu` loads another menu
  through `GMenu::Load`, `QuitGame` is the only call of `CShell::Quit` (`0x0016F8D0`).
- An idle front-end menu returns to the title after its `AttractDelay` (about 30 s), restarted by
  every change of focus.

## GMenuItem

| field | what |
|---|---|
| `+0x0C` | parent, which `Activate` reports to |
| `+0x1C` | name, CRC |
| `+0x70` | its `CRender` node |
| `+0xF0` | resource drawn for it |
| `+0x10C` | flags; hotkeys are attached only while `flags & 0x2010 == 0x10`, so a greyed item has none; `0x04` shown, `0x10` selectable (decoration can be too), `0x20` focused, `0x40` the choice in force, `0x100` its focus is not reported to the parent, `0x200` pressed, `0x2000` and `0x4000` greyed |
| `+0x08`, `+0x10` | first child, next sibling |
| `+0x110` | action, CRC; `+0x114` its target |
| `+0x118` | hotkey, the CRC of an input name |
| `+0x148` | label, C string (`GetText`, `0x00122410`) |
| `+0x1B4`, `+0x1C0` | place of the label and of the picture |
| `+0x1D0` | the label's `CRender` node; `+0x23C` a pointer to that of the focus frame, made when first focused |

`AttachHotkeys` (`0x00120E60`) registers `FocusKeyActivate` (`0x00120F90`, press: focuses only) and
`HotKeyActivate` (`0x00120F40`, virtual `+0xCC`, release: focuses, then activates through `+0xC8`).
`Focus` is `0x00120B70`. These ignore their `CInputData`.

`GMenuListBox::Add` (`0x00122060`, `0x00122160`) makes all its items from one template and copies the
action, so items of a list share `+0x110`; tell them apart by name or label. The pause menu is
`Pause_Resume`, `Pause_Save`, `Pause_Load`, `Pause_Bestiary`, `Pause_Option`, `Pause_Restart` and one
more; all but the first have the action `LoadMenu`, and Quit is inside one of them.

Back is an item too: the one whose hotkey is `FrontEndBack` (`0xC5AA0E7F`) or `MenuTriangle_Release`
(`0x2E16A928`). Its `ItemActivated` closes the menu, undoes what must be undone and shows the parent.
Confirm is `FrontEndSelect` (`0x39504A77`).

## Pointer in menus

`GfsPointer::MenuCheck` (`0x0012E490`) focuses what `GetMenuItem` (`0x0012E8C0`) finds in
`CRender::SelectedList` (`0x003B40B0`, end `0x0036706C`), the screen rectangles drawn this frame that
belong to a `GMenuItem`. `Input_Action` (`0x0012EBB0`) activates the item at pointer `+0x1AC`.
In the pause menu the pointer is the mission's `GAvPPointer`; the front end has a `GMenuPointer`
(constructor `0x00206540`). Rows of the save list are not `GMenuItem` rectangles and take no focus.

## Particular menus

- **Title.** `GPressStartMenu` (vtable `0x00342A50`), `ItemActivated` (`0x00209F30`) loads the profile
  menu, `GProfileMenu` (vtable `0x00343750`, `Create` `0x002075F0`). During the attract demo a
  `GAttractExit` (vtable `0x00343AF0`) owns the input: `Input` (`0x00206A60`) and `InputAnalog`
  (`0x002069E0`) ask the shell for the next level, the title. So Cross in the demo leads to the title
  and a second Cross to the profiles.
- **Audio.** `GAudioOptionsMenu` (vtable `0x00341D20`, constructor `0x001FD560`) plays the slider values
  as they change (`Process`, `0x00203C50`). Only `AudioBackButton` in `ItemActivated` (`0x001FD640`)
  puts the old volumes back; closing the menu any other way leaves them, and the next visit copies them
  into the profile.
- **Sliders.** `GSliderControl` (vtable `0x00341E20`) registers `InputDown` (`0x001FD400`) and `InputUp`
  (`0x001FD420`) for itself while focused (`Focus`, `0x001FD2C0`). The step is scaled by the pause
  frame time.
- **Mission goals.** `GMissionGoalsMenu` (singleton `0x00367C04`, vtable `0x00342570`) is modal inside the
  level load: `LoadHackCallback` polls the input device itself and the constructor of
  `GExitMissionGoalsButton` (vtable `0x00342370`, name `0xCBC4D4CF`) spins at `0x002052C8` until the
  item is activated.
- **Load error.** `GLevelLoadErrorMenu` (vtable `0x00342B50`) unregisters every callback, registers
  `FrontEndSelect` to `Input_Exit` (`0x00209E50`) and spins in its constructor until that clears
  `+0x27C`; the shell then returns to the title.
- **Intro.** `GSkipLevelIntro` (vtable `0x00349B80`) is a button whose hotkey ends the intro; its
  `Process` then removes it.
- **New profile.** `GNewProfileMenu::Display` counts up "Extinction %d" in the global `ProfileName__15GNewProfileMenu`
  (`0x80` bytes) until no profile has the name, and sets it as the menu's own text; `ItemActivated` creates whatever is there,
  or shows "Profile already exists!". `SetText` needs `Redraw` to be seen. `GLoadProfileMenu` and the save menus have code for
  a Delete button, and the front end's data its menus, but no menu on the disc has the button.
- **Save lists.** `Display__13GLoadGameMenuFb` (`0x001FE710`) serves `GLoadGameMenu` and `GSaveGameMenu`. It asks
  `GameName` for the save numbered `$s0`, from 0, until there is none, and adds a row for each with the number at
  `+0x110`; one without a title reads "Empty". `ItemActivated` forgets the list, builds it again, compares the names and
  loads the row's number. The frame has room for four rows, and `GMenuListBox` (`Scroll`, first row at `+0x25C`)
  scrolls only when the focus moves past them, so a pointer alone never reaches a fifth.
- **Options.** Two `GBaseMenu`s: the main menu's (name `0x486B8D63`; Audio `0x54481038`, Controls `0x4161DC55`, a
  `GDifficultyControl`) and the pause's (name `0xFEF3D2A9`; Pause Time `0x4AF4225D`, Audio `0x9E89D501`, and Cheats
  `0x74B496BA`, not shown until the cheat pattern). Items stand 40 apart.
- **Controls** (`GControlOptionsMenu`). Its own label holds what every button does in the layout with the focus: before each text
  `\a` and three digits, the place across, then `\v` and three, the place down. The pad with its lines is a plain
  `GMenuItem`; the three layouts are `GControllerControl`, and focusing one changes the label.
- **States.** A `GMenuMultiStateButton` (`GDifficultyControl`) has its states as children and the one shown at `+0x248`. A state with
  flag `0x100` does not report its focus, so `GMenu+0x26C` stays with the row before.
- **Making an item.** A menu's data is the `CEmbeddedFillData` at `+0x114` of the item that opens it, and its items are the
  fields named `0xFFFFFFFF`. `GObject::Create(parent, class, fields)` (`0x00127E20`) makes one more from the data of
  another; the caller then sets its name (`+0x1C`). The class CRC must be sign extended, as `lw` leaves it. The place in the
  data is at `+0x40`; `SetPos` (virtual `+0x60`) takes the parent's place and adds it. It shows after `Display` (`+0xB4`).
- **Pause.** `GPauseHandler` (singleton `0x00367AD4`, vtable `0x00342220`) opens the pause menu: `Input_Pause` (`0x001FC5C0`)
  reads nothing from its input, and does nothing while L1 or L2 is held, the order card is up or the mission is over.

## Mission HUD

`GInGameMenu` (`0x003687FC`) shows one menu at a time (`+0x27C`), chosen for the selection.

- **Unit menu** (`GMarineUI` and its Alien and Predator peers, over `GAvPMenu`): d-pad up, right, down,
  left are groups 1 to 4 (`Left_{Top,Right,Bottom,Left}ClusterButton_Release`), Triangle the last event,
  Square the base (`JumpToBase`), Cross select, R1 the unit's special. A group recalled twice quickly
  centres the camera. For Marines the special opens the Dropship Uplink (one Comm Tech selected), drops
  the Synthetic's item, sets up the Atmospheric Processor, fires a Demo Kit, or leaves the Loader.
- **L2** is `GGroupingButton` (vtable `0x0035B6A0`): `FocusKeyActivate` (`0x00284840`) and
  `HotKeyActivate` (`0x00284820`) set and clear `GInGameMenu+0x291`; while set a group key stores the
  selection with `GPlayerManager::CreateGroup(group)` (`0x001F6D00`): it replaces the group by the units of
  the pointer's selection, notes the formation of a squad made of them and plays the sound.
  `MaintainGroups` (`0x001F6EA0`) takes the dead out of all four.
- **R2** is `GToggleMenuButton` (vtable `0x0035B3A0`): press (`0x0027D1F0`) sets `GInGameMenu+0x293` and
  switches to the order menu at item `+0x114`, unless the pointer is selecting or L1 is held; release
  (`0x0027D1B0`) goes back. The order menu replaces the unit menu, whose items lose their hotkeys.
- **Orders.** `GCommandListMenu` holds `GCommandListButton`, `GGuardButton` (Follow) and
  `GWaypointMoveButton` (Waypoint). A button greys itself while its order does not apply.
  `ItemActivated` (`0x0027B3B0`) only collects: it adds a point under the pointer to a list in `GInGameMenu`
  (`+0x300` waypoints, `+0x318` gather, `+0x330` patrol) and sets the card's `+0x298` to `0x4`, `0x2` or
  `0x8`. The card's destructor (`0x0027B000`) sends the order, so nothing moves until R2 is released.
- **What a unit can do.** `GUnit+0x3C` is its mover (`GUnitMover`: walking speed `+0x9C`, running `+0xA4`); it is 0 for
  `GEgg`, `GSentryGun`, `GHiveNode`, `GEggSack` and a set-up `GAtmosProcessor`. `GUnit+0x4FC` is its weapon, read by `CanAttack`;
  it is 0 for the hive node, the egg sack and the processor. `GEgg::OnFilterMessage` (`0x001EBD00`) refuses the move order `0x60032`.
- **Context order.** The unit menus (`GMarineUI`, `GAlienUI`, `GPredatorUI`) hold one context item per kind of
  order, array at `+0x280`, count `+0x28C`. `GAvPPointer::Process` puts the index for what is under the pointer
  at pointer `+0x1BC` (2 is move, 6 no order) from the units' virtual `GetDwimIndex`; `GAvPMenu::Process`
  enables that one. `GAvPMenu::ItemActivated` then calls the pointer's `CommandAttack`, `CommandPickUp`,
  `CommandEnter` and so on by the item's action. The order card sets `bNoCursorChangeAllowMode`
  (`0x00368854`), which freezes the index and the cursor.
  The d-pad between the stances is part of the panel's one picture.
- **Dropship Uplink.** `GOrderingMenu` (vtable `0x0033C720`): rows are `GOrderingButton` and `GUpgradeButton`;
  focus follows them, and `GOrderingSelectButton` buys the focused one. Order, Clear, Select, Exit are told
  apart by action (`+0x110`), `GetCRC` of `OrderingSelectButton`, `OrderingClearButton`,
  `OrderingExitButton`; Exit is on Circle. `GDropShipTimerButton` shows only while a dropship is on its way.
  The frames of all its panels are one mesh, the menu's own picture, in pixels of the 640 x 448 screen; each of its
  strips belongs to one panel.
- **Intro.** A `GSkipLevelIntro` is registered for as long as the mission's intro runs. The HUD appears
  when a unit is selected or the pointer moves, and its credits cover the skip text.
  The button registers 1.5 s into the mission; `bSuspend__9GObjectAI` is set for as long as the object lives (only its
  constructor and destructor write it), and stops the units' own behaviour too.
- **Status panel.** `GInGameStatMenu::Process` (`0x00281DD0`) shows what
  `GAvPPointer::GetOneSelectedGobject(0, 0)` returns, the first object under the pointer (`+0x214`), not
  the selection.

### Ordering reinforcements

The Uplink's items only collect a choice; the purchase needs neither the menu nor a selection.

- **Purchase.** `GMarineOrderingInterface::SendGoods(player, cost, supply, unit)` (`0x001E21B0`; player 1 is the human's)
  reads up to seven class CRCs from `SelectedCRC` (`0x002E56C0`) and clears them. It does nothing when the cost is 0, the
  credits are short or player `+0xF0` (byte) says a dropship is on its way. It fills player `+0xA0` (CRCs, count `+0xE8`),
  `+0xEC` (their supply) and the landing place `+0xE4`: `FindClosestLandingZone` of the given Comm Tech. Without a unit it
  takes the first selected one of the player's bases.
- **Bases.** `ZArray<HGOBJECT>` at player `+0x3C0`, kept by `RegisterBase`: live Comm Techs, Queens or Skull Keepers.
- **Rules** (`GOrderingButton::UpdateButton`, `WithinSupplyLimit`, `Order`): price within the credits left after the choice so
  far; six units at most, a seventh place is for a button with `+0x274` set; unit count `+0x508`, supply under way
  `+0xEC` and chosen supply within the cap `+0x50C`.
- **What is on offer.** `GxTechTree` (`pThe`, `0x003682BC`) holds entries of 8 bytes from `+0x38`, ended by a CRC of 0: class
  CRC, then bytes enabled `+4`, upgradable `+5`, upgraded `+6` and side `+7` (1 is the human player). The CRC is of the class
  name, such as `GMarineMedic`, or a vision mode's (`VISTYPE_Infrared`, `_Electric`, `_PredTech`). `IsEnabled` is true for
  what the tree does not hold, so a menu's button without an entry (the Predators' Shrine and PredGun) is always on sale.
- **Prices.** `GetCost`, `GetSupply` and `GetUpgradeCost` (`0x001E23D0`, `0x001E2450`, `0x001E2410`) read them by class CRC from
  the classes' default data.
- **Names and texts.** A unit's `+0x288` is the `CEmbeddedFillData` (vtable `0x003306A0`) of the menu for it: class CRC `+0x04`,
  name CRC `+0x08`, fields `+0x0C`. Fields are `{u32 name CRC; u16 size; u16 flags; value}` ended by a CRC of 0; children have
  the CRC of the empty name (`0xFFFFFFFF`). A Comm Tech's menu leads through its `GShiftActionButton` (`pCommand`) to the
  `GOrderingMenu`, whose `GOrderingButton`s hold `CreateId`, `pTipHeading`, `pTipText`, `pIconResource`, with the
  `GUpgradeButton` inside holding the upgrade's own heading and text.
- Class CRCs are compared as whole registers, so a caller must pass them sign-extended.
- **Upgrade.** `GUpgradeButton::Upgrade` (`0x001E5530`) calls virtual `+0x118` on each of the player's units derived from the
  class (virtual `+0x24`) unless its byte `+0x26D` or `+0x26A` is set, then `GxTechTree::Upgrade(crc, 1)`, then
  `DecResources` with the price in `$f12`.
- **Predators** use the same `GOrderingMenu`, opened by a selected Shrine (`GSkullKeeper`). Three buttons without a heading hold a
  `GUpgradeVisionModeButton` with its own `Cost`; its `Upgrade` (`0x001E58A0`) marks the tree, then calls
  `CalcVisionModeRadii` on the player's units whose `+0xA08` is set. Player species `+0x114`: 1 Aliens, 2 Marines, 4 Predators.
- **Aliens** use the same `GOrderingMenu`, opened by a selected Queen, for upgrades only: `ItemActivated` ignores the order
  buttons when the player's species is 1, and no button is limited by supply. `GAlienUpgradeMenu`, `GTechTreeButton`,
  `GNewUnitButton` and `GUpgradeUnitButton` are never made in the missions seen; player `+0x1D4` (20 of them) stays empty.
  The Facehugger's `p3dResource` is a `CRendPS2Mesh`; the Egg's skeleton has an inverted bounding box.
- The player's units are linked from player `+0x4E4`: unit at node `+0x04`, next node at `+0x0C`.

### Drawing and reading the HUD

- Everything on the HUD is an item under the menu at `GInGameMenu+0x27C` (first child `+0x08`, next sibling
  `+0x10`). `CRender::Display` (`0x00136FD0`) draws each linked node through `$t9` at `0x001370A4` with the node in
  `$s0`; an item's nodes are `+0x70` (picture), `+0x1D0` (label) and the one `+0x23C` points to (focus frame).
- A unit menu has one item for the unit's own order: hotkey R1 released (`0x6A2E2A46`), action `SpecialButton`.
  The CRC of its name at item `+0x1C` tells which one: `MarineCommTech_SpecialButton` (the Uplink),
  `AlienQueen_SpecialButton`, `PredatorBasic_SpecialButton` (cloak) and so on, compared in
  `GMarineUI`, `GAlienUI` and `GPredatorUI::ItemActivated`. A selection without one common order has no such item.
- **Second special order.** While L1 is held (`GShiftButton`, vtable `0x0035B5A0`: press `0x00284780`, release `0x00284760`)
  `GInGameMenu+0x290` is set and the special item gives another order:

  | item | plain | with L1 |
  |---|---|---|
  | `MarineLoader` | drop the item | leave the loader |
  | `AlienWorker` (Drone) | build a hive node (message `0x6C`), or drop what it carries | drop |
  | `AlienPraetorian` | become a Queen when there is none (`GetQueenExist`), else a Carrier | a Ravager |
  | `AlienQueen` | the ordering menu | grow or leave the egg sack (message `0x5D`, Queen `+0xD6C`) |
  | `AlienEgg` | hatch | become a Praetorian's egg, for the egg's `+0xD44` |
  | `AlienCarrier` | recall the facehuggers | eject them |
  | `PredatorBasic`, `PredatorHydra`, `PredatorEnder` | cloak; frenzy | heal |

  Prices are the `Cost` in the default data of `GHiveNode`, `GEggSack`, `GQueen`, `GAlienCarrier` and `GAlienRavager`.
- **Default data.** `ClassTypeDatabase` (`0x00366FBC`) points to a `ZArray` of class entries ended by 0: class CRC first,
  the default fields at `+0x18`, laid out as those of a `CEmbeddedFillData`.
- **Player profile.** `CPlayerProfile` (`pThe`, `0x003680A8`): `+0x00` is a bit for each mission that may be chosen. The pause
  menu's `pCheatPattern` sets `+0x04` to 7, which shows its cheats.
- `GStatSubMenu`'s own label is the name of the unit under the pointer, else of the selected one. The name itself is the
  string at `GAvPObject+0x300`; an adult Alien with `IsCysticallyEnhanced` (float `+0x54C` above 0) has another at `+0xD5C`.
- Besides health a panel shows energy or credits as amount and most (floats): `GPredator` `+0xD34` and `+0xD30`,
  `GSkullKeeper` (the Shrine) `+0xD5C` and `+0xD58`, `GAtmosProcessor` `+0xD68` and `+0xD6C`.
- The human player's `GPlayerManager` is `GAvPWorld+0x78`: dropship start time `+0xF4` (0 when none), species `+0x114`,
  credits `+0x190` (float), the four control groups' `ZArray<HGOBJECT>` at `+0x2E4` (stride 0x10), unit count
  `+0x508` and cap `+0x50C`. The dropship lands `GDropShipTimerButton+0x24C` seconds after it started.
- A unit's health is at `+0xFC`, the maximum at `+0x100`, its stance at `+0x468` (0 aggressive, 1 defensive,
  2 stand ground, 3 no attack).
- `tGameTime` stays 0 until the briefing is over.
- 2D windows are drawn 8 framebuffer pixels above their coordinates, the pointer and the minimap included.

### The end of a mission

- `AvPGameStats` (`0x003D6570`): `+0x04` is set when the mission is won, `+0x08` is the time it ended.
  `Input_CheatWin__9GAvPWorldFP10CInputData` sets both.
- `GPressKeyToContinueMenu` comes first, as the in-game HUD's current menu. It has one button and registers no navigation
  callbacks. Then `GMissionEndMenu` (Next Level, Replay, Load, Quit); Next Level leads to the next briefing.
- The profile's record is written again at the end of a won mission.
- `GMenu+0x268` is the item that takes the focus first (read at `0x00125400` in `GMenu::Input`); when it is 0 the first
  selectable child does. `GMissionEndMenu` leaves it 0, so it starts on Load. Its Next Level is `+0x2C0`, Replay `+0x2C4`.
- `FindSpecies__10CGameStatsFv` fills the species of the statistics' columns (`+0x34`, 4 words); a column with 0 is not
  shown. Earned `+0x14`, spent `+0x24` (floats), created `+0x44`, killed `+0x54`.
- `Process__23GEndGameSaveProfileMenuFv` skips the save when `bGame_Autosave_On__15GNewProfileMenu` is 0.
