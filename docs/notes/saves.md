# Profiles and saves

`CProfile` (singleton `0x0036703C`): `LoadGame` (`0x00130000`), `SaveGame` (`0x00130170`),
`BuildGameList` (`0x00130800`). The menus call it from `GLoadPacifyMenu::Process` (`0x00202C20`) and
`GSavePacifyMenu::Process` (`0x00202F40`; the overwrite and end-of-mission menus have their own,
`0x00202640` and `0x002092C0`).

- `SetGameData` gives it the profile payload: pointer `+0x18`, size `+0x1C` (`0x20`), revision `+0x20`
  (`0x1CD9DEE3`), slots `+0x24` (4). `+0x0C` is the target; -1 makes a load fail.
- On the card a profile is a directory `BASLUS-20147<crc>` with a profile record, four slots
  `0.SAV` to `3.SAV` of `0x7E400` bytes each, `List.ico`, `blart.dat` and `icon.sys`.

A slot is an outer record of `0x118` bytes (fields from `0x100`: profile CRC, unknown, data revision,
unknown, payload size, unknown) and a BWJ stream.

**BWJ** is made of little-endian 16-bit words. The first is the mode; the number of shifts that bring
its top set bit to bit 15 is the split. Then, for each control word, sixteen words from its top bit
down: 0 a literal, 1 a back reference of `token >> split` words back and `token & mask` words long; a
zero token ends the stream. Seen with mode `0x07FF`: split 5.

The decoded stream: level name (`0x20`), game time (float), handle bitmap (`0x2000`), game time again,
then objects. An object header is 16 bytes; `0x7FEA419D` starts a top-level object and ends the list,
`0xBADF00DE` starts a nested one and ends any object. `GObject::Save` (`0x0011DA30`) and `Load`
(`0x0011D570`) walk the class's descriptor table: kinds 1 to 5 and 8 are scalars, 6 a pointer with
description and object identity, 7 description and pointer identity, 9 an identity per element. A zero
field id ends a table. After all objects `SaveAll` writes each one's own `SaveEx` payload in handle
order: `GObject` `0x001070A0` (nothing), `GUnit` `0x001C0C80`, `GObjectAI` `0x00223090` (its message
queue), `GPlayerManager` `0x001F5E40`, `GDropShip` `0x001DF840`, `GFOWSaver` `0x00110450`, `GHiveNode`
`0x0019FFC0`, `GAlienCarrier` `0x001A8850`, `GChestBurster` `0x001DD8E0`, `GHugger` `0x001F1DC0`,
`GDropPod` `0x0023EF40`, `GAlarm` `0x00248A30`.

What the fields mean in the game is not worked out.
