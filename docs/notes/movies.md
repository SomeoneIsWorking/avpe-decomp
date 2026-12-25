# Movies

`GVideoPlayer` (singleton `0x003672BC`, vtable `0x00334420`) plays a `.pss` inside its constructor
(`0x0016B6A0`): it stops the game timer when `+0x40` is set, shuts the sample audio down, calls
`PS2_PlayMovie` (`0x00180730`), then swaps both framebuffers and starts the audio again. `Process`
(`0x0016B810`) asks for the next level at `+0x38` and deletes the player; the destructor
(`0x0016B950`) clears the singleton.

`Input_Cancel` (`0x0016B800`) is empty and `Cancel` (`0x0016B9E0`) only calls it. The skip is in
`readMpeg` (`0x00180D70`): its loop (`0x00180DC0`, decoder in `$s2`, the player's `+0x3C` "no skip" flag
in `$fp`) reads the pad itself and, for buttons in mask `0x840` once the decoder has shown 11 frames
(`+0x08`), calls `videoDecAbort` (`0x00183C20`) on `pVideoDec` (`0x0036741C`). That sets decoder
`+0xA8`, which the worker takes to 3. The loop then reaches `videoDecFlush` at `0x00180F40` and
`termAll` (`0x00180BB0`) removes the threads, buffers and stream.

Three threads of one priority play the film: `readMpeg`, the decoder (`videoDecMain`, `0x00183DC0`) and `defMain` (`0x00181030`), which does
nothing but give its turn away (`RotateThreadReadyQueue`). The finished pictures wait in the buffer that `0x00367424` points to. While it is full
`decBs0` (`0x00183E30`) gives its turn away too, in the loop at `0x00183E90`; a place gets free only in `handler_endimage` (`0x001817C0`),
an interrupt after a TV field.
