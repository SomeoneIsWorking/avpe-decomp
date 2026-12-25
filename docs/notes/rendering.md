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
`CRendAPI::EndFrame` (`0x00178B00`) ends the frame. It asks the time over and over (`0x001790D8` to `0x00179110`) until 0.032, 0.049
or 0.065 s have passed since the frame's start, the first of them not yet reached, then waits for the drawing (`sceGsSyncPath`) and
for the next field (`sceGsSyncV`) and swaps the pictures. Last it starts the
texture buffer's transfer (GIF) and the drawing list's (VIF1, `0x001791AC`) and returns while they run: the list, `ViewportData` and what
the list refers to must stay as they are until then, and nothing in the game checks it before the next `EndFrame`, which writes
`ViewportData` before it waits. The community 60 fps patch flips the branch at `0x00179110`: the next field
alone then sets the rate.

A frame's list is made of batches, each a key with its first address and its end (`ClaimOpaqueKey`). The quadword before the end is a
`cnt` tag with `MSCNT`. `EndLayer` (`0x0017A960`) sorts the keys, writes a `next` tag at each end, and where a batch's picture is not in
the GS (`TextureIsResident`) it writes a call to `GateTexture` (`0x002D15D0`: `FLUSH`, `FLUSHA`, `MSCNT`, `MSKPATH3` off) over the quadword
before the end of the batch in front. The ground's batches (`GetDMABucket`, `0x0017C2D0`, 0x630 bytes) unpack with `STCYCL` CL 9, WL 7, and
their `STCYCL` 1, 1 stands in that same quadword (`+0x62C`): with the gate it is gone, and a model's batch that follows is unpacked with
gaps, past its buffer into the one that is being kicked. Otherwise only the list's start and the lights' batches set the cycle to 1, 1.

## Two pictures, and what lies over them

`EndFrame` calls `FRAMEBUFFER_SwapBuffers(index, whole)` before it starts the drawing list. While frame N is drawn, the television
shows frame N - 1, and N goes into the picture that N - 2 was drawn into.

`whole` is `CRenderer` `+0x58`, not zero. A whole frame begins with a wiped picture. A frame of a single thing (`RenderThisBegin`,
`RenderThis`, `RenderThisEnd`) does not: it is drawn over what that picture still holds. The loading sign
(`DrawLoadingIcon__17GMissionGoalsMenu`), the loading screen (`DoRender__14GLoadingScreen`), a missing controller's message and the
load error menu use it. `Display__17GMissionGoalsMenuFb` draws the briefing three times, so that both pictures hold it before the sign goes
over them.

Colours laid over a picture:

- `CRendAPI` `+0x40` to `+0x4C`: red, green, blue and strength of the fade over the whole picture, written by `SetFade` and drawn at the
  end of `EndFrame`, over everything, when the strength is above 0, as (colour - picture) x strength + picture.
- A layer (`0x48` each) has the number of its window, and `BeginLayer(layer)` draws both of its colours, strength last: the one at `+0x20`
  to `+0x2C` over the layers below it, the one at `+0x34` to `+0x40` over those and itself. The layers above are not touched.

| Layer | What is in it | Colours |
|---|---|---|
| 0 | the world, "Battle in Progress!" | after: white as a frenzied Predator blows itself up (`GPredatorEnderFadeOut`) |
| 6 | the model display of a menu | before: black, half |
| 7 | the mission's figures and map, menus, messages | after: `GSceneFader`. Before: black under the two messages below |

The figures are black for a moment as a mission starts because of `GSceneFader`: they are drawn from the first frame on, a counter that is
not filled yet as a bare "%d".

A missing controller's message and `GLevelLoadErrorMenu` ("Error Loading Level", made in `MainLoop__6CShell` when
`LoadGame__8CProfile` fails, as with a save that is cut short) set layer 7's first colour to full black and draw themselves alone, four times.

## Time

`CGameTimer::Process` takes the console's clock once a frame: `tFrameTime` is what went by, 0 in a pause, `tPauseFrameTime` goes on
through both, `tGameTime` is the sum. `GObject::EngineProcess` calls each object's `Process` at `0x00128698` and counts down the time an
object asked to be left alone. `CMover::Process` and `GPathfindingMover::Process` add the time up and run `ProcessTimeslice` once for each
0.0333292 s, so units move 30 times a second at any frame rate. Rates of fire are `now + interval` and come out in whole frames.
`GForceDelay`'s `Create` (`0x00206E04`) holds the start back until five seconds are over, `CGameTimer::Stall` waits the same way.

The briefing: `GMissionGoalsScreen`'s constructor (`0x00204E60`) loads `M01\logo.tbd` or another mission's with
`LoadSplashScreen`, which draws the picture once, as a sprite in window 4 as wide as the frame and black on its right half,
before `pThe__17GMissionGoalsMenu` is set. The text page is window 5 (its rectangle from `+0x24C`). The loading sign is one
sprite, redrawn alone. Nothing wipes the screen again but the page's ground and, over the loading sign, the exit button's black
mesh. The exit button's "press" line is a sprite for each letter.

The world is drawn in windows 0 and 6: `GAvPCamera::SetNewViewport` (`0x001AE240`) gives both the viewport and
`CMatrix::Perspective(fov, aspect, near, far)` (`0x001801D0`) with the aspect `0x3FAAAAA8` (4:3), near 2 and far 75.
The front end's camera does the same in its constructor (`GMenuCamera`), as does the Uplink's model display
(`GOrdering3dDisplay`).

## A mission's frame

From recordings of the drawing in nine missions of all three factions and the main menu. One picture is drawn straight through: colour at
`FBP` 0 and 0x1180 by turns, 24 bit depth at 0x2300, nothing is done to it afterwards. 120 to 310 draws, 110 to 270 of them the world. No
texture has smaller levels (`MXL` is 0 everywhere). In order:

| What | How |
|---|---|
| Clear | sprites, depth test always; a black quad |
| Ground and rock | chunks of up to 288 vertices, textures of 128 or 256 pixels, 8 bit with a 32 bit palette, no blending |
| A second ground layer | the same chunks, blended by the corners' alpha (`0101`) |
| Blob shadows | 32 x 32 texture, one alpha at all corners, 50 and less while the unit cloaks or fades, `ATST` never with `AFAIL` colour only |
| Marks on the ground | blood, scorch, 32 x 32 or 64 x 64, any strength up to 122, one for each mark; as the shadows they are laid over the ground's own triangles, so their texture coordinates reach past the texture; several may be in one draw. Mist, smoke and flames are squares from corner to corner of theirs |
| Plants | alpha test greater than 64 with `AFAIL` colour only: the soft rim gets colour, not depth |
| Units | one draw for each part, no blending |
| Cloaked units | among the mist, sorted from far to near: parts at alpha 127 and 45 that write depth, then an added (`0201`) skin and a larger, faint one at 64 and 14 |
| Mist | 32 x 32 texture, `0101`, alpha up to about 20, one for each square, colour only |
| Lava's glow, sparks | added (`0201`), colour only |
| Panel, letters, pointer | flat: `Q` is 1, no depth test |

- The world has `TME`, `FST` 0 with `Q` = 1/w (0.024 to 0.037 in a mission) and the test greater or equal. Depth is linear in `Q`. The menu's
  backdrop is in perspective too, but is not tested against the depth.
- Mist, glow and blob shadows never write depth, so the depth picture holds solid things only at any point of the frame.
- Light and fog of war are the corners' colours, which VU1 works out, multiplied on the texture. What is hidden is black there.

- The mist's sheets float 0.8 to 1.5 above flat ground.
- The matrix from world to clip space is at `0x003C6760` (row vectors) while a mission runs. The world's up is +z, and clip space's
  +y is down the picture. The camera looks 51.3 degrees down and is never rolled; as a mission starts its right is +x and it looks along -y.
  Turned, only the rows of x and y change: that of z stays (0, -3.254, -0.824, -0.781) at any turn. The field of view is 21.7 degrees high, near and far are 2 and 75. A marine is about 1.8 high.

- Scenery (`GDecor`, `Process` `0x001E8DE0`, `GDecorManager::Process` `0x001E86E0`) takes a colour with alpha from
  `GFOWManager::TintFOW`, kept at `+0x30C` (alpha `+0x318`). At alpha 0 it is not drawn. When its place is first seen the alpha
  rises to 1 in about 0.6 s, so a tall piece is see-through for that long.

## Fog of war

`GFOWManager` (`pThe` at `0x00366DC0`) holds one float for each square of 1 by 1: the values at `+0x48`, row length `+0x3C`, size `+0x40` and
`+0x44`, the world's corner `+0x34` and `+0x38`. A negative value is a place never seen; any other is the game time at which what is left of
its light has gone. Three colours: seen now `+0x68`, never seen `+0x78`, seen before `+0x88`; in Marine 1 they are 1, 0 and 0.5.

- `PlotFOW` sets the squares within a unit's sight to the game time and 3.5 s. A ring 1.5 wider becomes "seen before" where nothing was seen yet.
  `GVisualizationObject::Process` calls it for each unit about every 0.2 s. A square is fully lit until its last 2 s, in which it fades.
- **Ground:** `RenderMap` (`0x0017AE50`) looks a value up for each corner of a square, so the edge of the light runs through a square.
- **Objects:** `TintFOW` (`0x0010E920`) gives an object one colour, that of the square its own place lies in. The colour moves there by 2 a second:
  from black to full light takes half a second.
- **Plants and other small decor** are kept by `GDecorManager` (`pThe` at `0x00367958`): `Manage` makes a stub of a `GDecor`
  (place `+0x00`, colour `+0x18`, model `+0x28`, its centre `+0x2C` and radius `+0x38`), `Process` tints those in view. One that comes into view has its
  colour at once. A model may be a group of bushes up to 4 from its place. All of it stays black until that place is
  seen, also the bushes that stand on lit ground: Marine 1's start has such a group at (188.8, 14.4), top right in the first picture.
- A save has one bit for each square, whether it was seen (`GFOWSaver::SaveEx`).

## Culling rectangle

`CRendBaseMesh::GetScreenBoundingBox` (`0x00135AF0`) projects the box at mesh `+0x1C` with
`TransformPoint` (`0x00175BF0`) and the matrix of `CalcScreenMatrix` (`0x00176240`):
`y = (c.y / c.w) * halfH + centreY`, in framebuffer pixels from the top.

## What VU1 draws

`PS2ProcessVerts` (`0x00188720`) builds the packet and does no coordinate maths; words 28 and 29 of it
(stored at `0x001892CC` and `0x001892D4`, skinned `0x00189588` and `0x00189590`) are UV offsets.
The stream of a submesh (mesh `+0x4C`, record `+0x10`):

```text
+0x00  u16 count, u16 count of one VU1 batch, u16 packet offset (from +4), u16 next block (from +6, 0 for none)
+0x08  float scale x, y, z                 the box's max corner
+4+off DMAtag RET | NOP | UNPACK V4-16     per vertex: (x, y, z, u) (nx, ny, nz, v), int16
```

The vertices are triangle strips. The lowest bit of `u` says that the vertex ends a triangle: two in a row without it
start a new strip, a single one only leaves a triangle out.

A submesh may have several such streams, its animation frames: `+0x08` is their count (`s16`), `+0x10` points at the table of their
addresses. `PS2ProcessVerts`' float argument (`$f12`, kept in `$f20`) is the frame; between two of them the vertices are blended by its
fraction. The mark of a slider in the audio menu is moved this way.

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

`PS2ProcessVerts` takes the model's light as a pointer to a `CVector4` (`$a2`, kept in `$s2`). At `0x00188F04` an alpha below 1 makes the model a
fading one, which is blended; at `0x001891C0` the light multiplies the material's colours and its opacity (`+0x3C`), so between the two an
alpha changes the corners and nothing else. VU1 writes 128 times the opacity to the corner, without the fraction and never above 127: 0.95, as
Marine 1's bushes have, is 121. The routine never uses `sp+0x114` to `sp+0x123`.

Every model is drawn with `PRIM.ABE` on; the way it is mixed is a number in its packet at `+0x18`, worked out at `sp+0x140` and complete at
`0x00189174`: 0 nothing mixed, 1 by alpha, 2 added; `0x80` says that the corners come as 16 bit numbers. VU1 (micro `0x047`) takes its low
4 bits as the quadword of a table at its address 0 (`0x002CEB10`, sent with every frame) and writes the low 16 bits of that quadword's `y` to
`ALPHA`: 0, `0x44`, `0x48`, 0, 6, 0 for 0 to 5. Quadwords 6 to 11 hold GIF tags, whose half there is `0x4000`: `PRE` and 14 bits that say nothing;
from 12 on it is `ViewportData`. Plants are drawn with 1, stones and bones with 0. The low 3 bits of `+0x14` pick `TEST` from the same table's
`x`; its `0x10` is set by `EndLayer` where `TEX0` follows at `+0x1C`.

## Where text is drawn

`CRender::Attach(const char*, ...)` formats a text into a copy of its own, `+0x0C` in the object at the node's `+0x20`.
`CzFont::Render` lays that copy out anew every frame; at `CzFont_Render_text` `$t6` points at it and no letter has been read.

`CzFont::Render` lays its letters out in framebuffer pixels from an origin. The origin is the vector `$a3`
points to, multiplied as a row vector by the matrix of the current window (`WorkSpace + 0x8C0 +
window * 0x210 + 0x140`); `x / w` and `y / w` are framebuffer pixels already, with no window centre to
add. With `$a3` = 0 the origin is the corner.

## Flat pictures

Four ways lead to the screen, each with its own place for the horizontal scale:

- Meshes: the window's slot, `slot[4].x` and `slot[5].x`, for the whole frame; or for one mesh its matrix, which
  `PS2ProcessVerts` copies to `sp + 0x160` first (done at `0x001887D0`) and puts in the packet from there. VU1 multiplies it
  by the window's own matrix. Every flat mesh of the menus seen so far is in window 7, whose units are pixels.
- Letters and billboards (`ProcessSprites`, `0x001897C0`): a packet with the window at `+0x10`, the transformed origin at
  `+0x2C` (`0, 0, -1, 1` when there is none), the letter's place at `+0x3C` and from `+0x60` a box of int16 sixteenths
  (left, top, right, bottom) in each `0x10` bytes. The packet is complete at `0x00189D64`. VU1 adds
  `slot[5] - slot[4]`, the window's left edge. More of it is under [Letters](#letters).
- Shapes placed in pixels (`SFXBegin` with `$a2` = 0): `SFXBuildState` (`0x001849E0`) sends them all through window 7, a
  640 x 480 pixel projection, whatever the current window is; layer 7's meshes use that window too. `SFXEndPrim` (`0x00184DF0`) takes the vertices from
  `WorkSpace + 0x2E6C`, `0x38` bytes each, their number at `WorkSpace + 0x3FEC`. VU1 drops what lies outside the window.
- Window 2's slot holds eight scissors, one for each window: left, right, top, bottom as u16.

Selection rings (`GSelect`, a `GMarkSelect`) are sprites in window 0 without an origin: `GfsWorld::World2Screen` gives
their place in pixels. The mission cursor is such a sprite in window 3.

`LoadCamera` and `LoadProjection` work out a window's matrices: world to clip space at `+0xC0`, its inverse at `+0x100`,
world to pixels at `+0x140`; the projection is kept at `+0x40`. The camera is loaded into window 0 every frame. Window 6
keeps the matrices of its projection.

`CRendAPI::BeginLayer` (`0x00179220`) sets the window's viewport from the layer's rect every frame and draws the quads that
clear the layer's depth and give it its colour. They are shapes in pixels, so they lie at window 7's far depth, behind
everything drawn after them. `GOrdering3dDisplay` (the Uplink's 3D unit) cuts layer 6, so window 6, down to its panel, with
a projection of the panel's own shape.

## Letters

`ProcessSprites` takes an array of `SpriteElement`, `0x18` bytes each: `u16` glyph, `u16` flags (`1` the last one, `2` left out),
`float` x, y and z, scale, a pointer to its colour. At `0x00189D64` `$s2` is the packet, `$s4` its end, `$s5` the element, `$s7` the
sorting key, whose `+0x0C` is the `CRendTexture` and `+0x10` the depth.

| packet | what |
|---|---|
| `+0x10` | window |
| `+0x14`, `+0x18` | flags, the way it is mixed with what is there |
| `+0x2C` | origin, four floats |
| `+0x3C` | the element's x, y, z and scale |
| `+0x4C` | colour, four floats from 0 to 127 |
| `+0x60` | quads: the box, then u0, v0, u1, v1 in 1/16 texel with half a texel added, the lowest bit of u0 set while more quads come |

A font's pictures: `font+0x14` is a `SpriteBatch` (`+0x08` its textures, `+0x0C` the glyph table, whose `+0x04` points at a `u16` for each
glyph, the number of its texture). `CRendTexture+0x04` points at `{block, pixels, colours, kind}`: the picture is `2 << (kind & 7)`
square, `kind >> 3` is 0 for 32 bits a pixel, 1 for 4 and 2 for 8 with a palette, whose 256 colours are kept in the GS's order
(`(i & 0xE7) | ((i & 8) << 1) | ((i & 16) >> 1)`). Alpha goes up to 128. Both fonts are 256 x 256 sheets of 8 bits: light ink with soft
edges, going evenly from one colour at the top to another at the foot, a dark shadow around it, and coloured signs among the letters. A texel
is a pixel; every text seen has scale 1. A label that is not chosen has alpha 88.9.

## Materials and menu panels

A submesh's `+0x04` points at `{u16, u16 material, pointer to the table}`. A material has `0x5C` bytes: the name's CRC, texture `+0x04`,
flags `+0x08`, then three floats each for ambient `+0x0C`, emissive `+0x18` (added), diffuse `+0x24` (times the light) and specular
`+0x30`, alpha `+0x3C`. `PS2ProcessVerts` reads it after `0x001887D0` (`$s4` the submesh). `$s3` there is a chain of materials
that replace parts of it, from the node's `+0x28`: its flags `0x2` set the emissive colour, `0x4` the diffuse one, `0x10` the alpha,
`0x20000000` ends the chain.

A menu's panels are flat meshes of one colour in window 7, whose matrix only moves them:

| material | colour | what |
|---|---|---|
| `195241D4` | alpha 0.40: `.07 .25 .53`, `.11 .49 .80`, Predators `.64 .11 .11` | ground |
| `890E24F0` | grey 0.29, alpha 0.40 | ground of what cannot be had |
| `00BB424C` | alpha 0.95: `.29 .83 .87`, Predators `.85 .48 .21` | the frame's line, about 3 units wide |
| `C42D73A2` | grey 0.60, alpha 0.95 | the same of what cannot be had |
| `7CF11D5F` | `.96 .98 1`, alpha 0.50 | around the chosen row of a list |
| `2AF9F676` | black, alpha 0.90 | behind the Bestiary's text |

The chosen button of a menu is drawn twice at the same place. The edges that belong to a single triangle are the outlines; those of
a ground are one edge of its line's.

## Layers and the model display

`CRendAPI+0x80` points at the layers, `0x48` bytes each, their count at `+0x7C`: flags `+0x04` (`0x4` clears the colour,
`0x8` the depth, `0x10` drawn), place `+0x08` as left, right, top, bottom from 0 to 1, a background colour `+0x20` drawn
over what the layer already holds, an overlay colour `+0x34`. `BeginLayer` makes the window's viewport from the place each
frame. A cleared layer takes `colour_931`, 0 to 255, shared by all layers; a quarter of it reaches the picture. A part above `0x7F` wraps
around.

`GOrdering3dDisplay` shows one model in layer 6. Its data give look-at `+0x244`, eye `+0x250`, spin rate `+0x25C`, view box
`+0x260` in 640 x 480 (left, top, right, bottom); its constructor turns them into the layer's place, camera and projection.
`Show(resource, still)` attaches the model. The place is at `+0x1C0`, the angles at `+0x4C`. `pThe` is the newest one; it
restores the one before (`+0x240`) when it goes.

Drawing goes through `CRender` nodes; a unit's and a menu item's is at `+0x70`:

| node | what |
|---|---|
| `+0x08`, `+0x0C` | pointers to the place and the angles |
| `+0x1C`, `+0x20` | the instance drawn, its resource (a unit has the resource at `+0xF0` too) |
| `+0x28` | the light |
| `+0x30` | the layer |
| `+0x44` | flags; `0x8` draws it without looking whether it is in view |

A `CRendDynamicSkeleton` holds the frame its matrices were built in at `+0x44` (`BuildMatrix`; whoever asks for an attachment
point later in the frame reuses them) and its bones from `+0x60`: count `+0x04`, attachment points `+0x08` (place and name CRC,
16 bytes each), children `+0x0C`, matrix `+0x10` (row vectors). Heads and weapons are attached to it and are no part of a
unit's model; the head's point is named by `HeadAttachPoint`. `CRendStaticSkeleton` has its box's corners at `+0x1C` (largest)
and `+0x28` (smallest), z up, the head left out.
