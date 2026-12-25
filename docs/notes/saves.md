# Profiles and saves

`CProfile` (singleton `0x0036703C`): `LoadGame` (`0x00130000`), `SaveGame` (`0x00130170`),
`BuildGameList` (`0x00130800`). The menus call it from `GLoadPacifyMenu::Process` (`0x00202C20`) and
`GSavePacifyMenu::Process` (`0x00202F40`; the overwrite and end-of-mission menus have their own,
`0x00202640` and `0x002092C0`).

- `SetGameData` gives it the profile payload: pointer `+0x18`, size `+0x1C` (`0x20`), revision `+0x20`
  (`0x1CD9DEE3`), slots `+0x24` (4). `+0x0C` is the target; -1 makes a load fail.
- Nothing else holds the number of slots: with `+0x24` at 5, `GameName` lists, `SaveGame` writes and
  `LoadGame` loads a fifth, `4.SAV`, and so on to `7.SAV` (seen live). The menus show as many as the list
  holds, see [menus](menus.md); put back to 4, no menu shows the others.
- A title is `"%s\n%s\n%d/%02d/%d %d:%02d:%02d"`: profile, mission, date.
- `LevelList` (`0x002E9D20`, 30 of 16 bytes) names the missions: `+0x00` the level's file, `+0x08` the short name
  (`M4`, `A1`, `P2`, and `MT1` for a tutorial), `+0x0C` the target time. `CShell` starts with the file of the level it runs
  (`M01/background.tbd`); the numbers in the files' names are not the missions'.
- A loaded save sets `tGameTime__10CGameTimer` (`0x003673A4`) back to its own time.
- `GameName(profile, n)` builds the list once (flag `+0x05`), and -1 forgets it. The list is `GameList`
  (`0x003B23A0`: pointers, then their count) of `CProfileDef`: the title at 0, the path at `+0x80`, then the
  record's fields below. `CreateSave` (`0x0012F7F0`) clears revision and size, and `SaveGame` sets the
  revision last, so a save that failed is not listed as one.
- `SaveGame(profile, ?, title, slot, ?)` reads neither its first nor its last argument and returns 0 when it
  worked. `CShell::LoadGame` only notes the slot (`+0x400`) and asks the main loop (bit 2 of `+0x808`).
- `SaveGame` writes two files, each opened anew, written and closed before the next: the profile's record (`SaveProfile`,
  `0x0012FCE0`), then the slot. It opens nothing for reading and lists nothing in between.
- On the card a profile is a directory `BASLUS-20147<crc>` with a profile record, four slots
  `0.SAV` to `3.SAV` of `0x7E400` bytes each, `List.ico`, `blart.dat` and `icon.sys`.

- All of it goes through eleven library calls: `sceMcOpen`, `Close`, `Read`, `Write`, `Seek`, `Mkdir`, `Delete`, `GetDir`,
  `GetInfo`, `Format` and `Sync`. Each is started and then waited for with `sceMcSync(0, 0, &result)`, after its own return
  value was put in `result`. Names start with `/` or `./`. A file is only written after opening it with mode `0x202`, as a
  whole: a slot is written, padded to its full size, and its record written again at the start.
- `TargetCount`, `DescribeTarget` and `PrepTarget` ask `sceMcGetInfo` for the kind (2), the free kilobytes and whether the
  card is formatted. Only port 0 is asked.
- "Saving", "Creating profile" and "Recovering profile" stay for three seconds however fast the card is: the `lui` at
  `0x00202FA0`, `0x0020A8B4` and `0x0020A2E0` holds the 3.0.

- Writing a mission's save takes the PS2 about ten seconds: eight are the compressor's search for repeats (the loop from
  `0x00108FB4` to `0x0010906C`), one the search for object identities (`GetKey__10CHashTableFPv`, called by `SavePointer`,
  a table read from its start each time).
- The date in a save's title is `sceCdReadClock` made local by `sceScfGetLocalTimefromRTC`, with the time zone and summer
  time of the PS2's own settings; its one caller is at `0x001FEE80`.

A slot is an outer record of `0x118` bytes (fields from `0x100`: profile CRC, unknown, data revision,
unknown, size of the profile payload, unknown) and a BWJ stream.

**BWJ** is made of little-endian 16-bit words. The first is the mode; the number of shifts that bring
its top set bit to bit 15 is the split. Then, for each control word, sixteen words from its top bit
down: 0 a literal, 1 a back reference of `token >> split` words back and `token & mask` words long; a
zero token ends the stream. Seen with mode `0x07FF`: split 5.

`CBWJCompressor` works in a buffer of `0x4000` bytes. When it is full and more comes, it packs up to one window (the mode, in
words) before the end, moves the last window before the next word and what is left to the front, and fills up again. A repeat
is the first of the longest in the window, does not reach past the word it is for, and is cut at the end of what is packed;
one word is a literal. A stream made by these rules from a decoded save was the game's own, byte for byte.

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

What they write, in words:

- `GUnit`: the time of its first animation, by `CRender::DescribeAnimation`. For an animation that is not there the word is
  whatever the stack held. `GHiveNode` adds `+0xD54`; `GAlienCarrier` the word at `+8` of each of its slots (`+0xDBC`, `0x10`
  apart, count `+0xD84`); `GChestBurster` puts `+0x1C0` before it, `GDropShip` the state of its brain; `GHugger` adds the handle
  of what it holds on to (`+0x110`); `GDropPod` adds `+0x1C0`.
- `GObjectAI`: the count of messages in the ring at `+0x58`, then each one's size and bytes.
- `GAlarm`: 0 and the three words all alarms share if it is the first alarm, else 1. The flag for that
  (`bLoadSaveFill__6GAlarm`) is never cleared after a save, so a second save in one session leaves the three words out.
- `GFOWSaver`: a count of words, then a bit for each place that is out of the fog.
- `GPlayerManager`: only the player with handle 1: `AvPGameStats`, `0x10` bytes from `+0x3A4`, and four lists of three arrays.

An object gets its identity (`+0x1C`) from `GObject::Save` when it has none, one more than the last (`newlabel_999`, from
`0x11111111`). A pointer to an object that is written later and has none yet is therefore written as 0 and is lost.

All this was written again from a copy of the memory and compared with the game's own bytes in 29 saves of the three
campaigns: the same but for the words from the stack.

What the fields mean in the game is not worked out.
