# Button prompts

Two kinds of pad glyph are drawn: small meshes beside menu items, and characters inside text.

## Meshes

Five `CRendPS2Mesh` publics in `MASTER.TBD`, found by name CRC in the TBD symbol table
([tbd.md](tbd.md)): `TopButton` `0x5F8391BF` (Triangle), `BottomButton` `0xA67152A0` (Cross),
`RightButton` `0x361BAEBF` (Circle), `LeftButton` `0x0CCCE1E0` (Square), `R1Button` `0x0FA27263`.
A `GMenuItem` points at one through `+0xF0`. The glyph does not say what the item does: the order
menu draws Cross for Patrol. The item's hotkey and label do.

They are drawn like any mesh: `CRender::Display` (`0x00136FD0`) calls the resource's `Render` (virtual
`+0x18`, `CRendPS2Mesh` `0x001884E0`) and `CMeshWorkspace::GetMatrix` (`0x001362C0`) asks the resource
for its screen rectangle ([rendering.md](rendering.md)).

## Text

`CzFont::Render` (`0x001390E0`). It lays the letters out on its stack and hands
them to `ProcessSprites` (`0x001897C0`) in one call, `0x001394C4`: `0x18` bytes each from `$sp+0x50` to `$t9`, with
`u16` glyph, `u16` flags, `float` x and y. A glyph record (`font+0x20`, then `0x10 + 16 * glyph`) starts with the
picture's x, y, width and height in 1/16 pixel. `font+0x04` is the width of a space, `+0x08` the gap added to every
letter, `+0x10` the line height; `font+0x24` maps a byte to its glyph, `0xFF` for none. Bytes 7, 8 and 11 followed by
three digits set x forward, x back and y, byte 10 starts a line.
 In `TheFont` (`0x519EE0DF`) the bytes `0xA9` to `0xB4` are Square,
Circle, Triangle, Cross, R1, R2, L1, L2 and the d-pad directions. In `TitleFont` `0xAC` is the
registered sign, so a byte means a button only together with its font.

Strings that name a button in words: the title's `0x9BD83674` ("Press START button"), the load error's
`0x421389F5` and `0x1CE48D9B`, and `0x7B0E244D` in a mission object of `M01` whose screen is not known.
