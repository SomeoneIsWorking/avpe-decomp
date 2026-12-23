# Rendering

## Screen

The framebuffer is 640 x 448: `CRendAPI::GetResolution` (`0x00178930`) returns `theResolution`
(`0x003C9FE0`), and `sceGsSetDefDrawEnv` centres it at `(2048, 2048)` with `XYOFFSET` `1728, 1824`.
Pointer limits and culling use 448 lines.

Windows are separate: nine `CWindowData` of `0x210` bytes from `0x003C66A0`, the current one at
`0x003C6680`. `BeginLayer` (`0x00179220`) scales layers by 640 x 480, and most windows are 640 x 480, so
rows 448 to 480 of such a window are never seen. Centre `+0x1D0`/`+0x1D8`, half size `+0x1D4`/`+0x1DC`,
matrices from `+0xC0` and `+0x140`.

`CMatrix::LookAt` holds the 4:3 aspect as `lui v0, 0x3F80` at `0x0017FC74`.
`CRendAPI::EndFrame` (`0x00178B00`) ends the frame; the community 60 fps patch flips the branch at
`0x00179110` in it (not studied).

The world is drawn in windows 0 and 6: `GAvPCamera::SetNewViewport` (`0x001AE240`) gives both the viewport and
`CMatrix::Perspective(fov, aspect, near, far)` (`0x001801D0`) with the aspect `0x3FAAAAA8` (4:3), near 2 and far 75.
The front end's camera does the same in its constructor (`GMenuCamera`), as does the Uplink's model display
(`GOrdering3dDisplay`).

## Culling rectangle

`CRendBaseMesh::GetScreenBoundingBox` (`0x00135AF0`) projects the box at mesh `+0x1C` with
`TransformPoint` (`0x00175BF0`) and the matrix of `CalcScreenMatrix` (`0x00176240`):
`y = (c.y / c.w) * halfH + centreY`, in framebuffer pixels from the top.

## What VU1 draws

`PS2ProcessVerts` (`0x00188720`) builds the packet and does no coordinate maths; words 28 and 29 of it
(stored at `0x001892CC` and `0x001892D4`, skinned `0x00189588` and `0x00189590`) are UV offsets.
The stream of a submesh (mesh `+0x4C`, record `+0x10`):

```text
+0x00  u16 count, u16 count, u16 packet offset (from +4), u16 0
+0x08  float scale x, y, z                 the box's max corner
+4+off DMAtag RET | NOP | UNPACK V4-16     per vertex: (x, y, z, u) (nx, ny, nz, v), int16
```

The programs are in `SpriteMeshDMA` (`0x002CEB00`), sent every frame: `UNPACK` of 64 quadwords to
address 0, `BASE 0x58`, `OFFSET 0x100`, and six `MPG` for micro `0x000` to `0x4FF` and `0x7F0`. Code
starts at `0x002CEF50`; `_$code_mesh` is micro `0x06F`, `_$comp_verts` `0x180`.

```text
pos    = int16 * scale
clip   = (pos, 1) * (model * view-projection of the window)     micro 0x09A..0x0A9
screen = clip.xyz / clip.w * slot[4].xyz + slot[5].xyz          micro 0x216, 0x217
```

The slot is `ViewportData` (`0x002CEBD0`, `0x60` per window), written by `EndFrame`
(`0x00178DB4` to `0x00178E88`) from the window: `slot[4]` the half size, `slot[5]` the centre plus
`1728, 1824`, **minus 8 in y** (the constant at `0x00178DCC`). `CalcScreenMatrix` does not have the 8, so
everything is drawn 8 pixels above its culling rectangle. Window 2's slot carries the scissor table
instead.

## Where text is drawn

`CzFont::Render` lays its letters out in framebuffer pixels from an origin. The origin is the vector `$a3`
points to, multiplied as a row vector by the matrix of the current window (`WorkSpace + 0x8C0 +
window * 0x210 + 0x140`); `x / w` and `y / w` are framebuffer pixels already, with no window centre to
add. With `$a3` = 0 the origin is the corner.
