# BIOS and IOP

- 164 `syscall` instructions with 124 different numbers, each in a small wrapper; the numbers are the
  signed immediates (`addiu $v1, $zero, -0x1A`), negative for the interrupt-safe variants.
- There is no system call table in the file. `kFindAddress` (`0x002BC988`) searches the BIOS in memory
  and `GetSystemCallTableEntry` (`0x002BC9D0`) uses what it finds. `_InitSys` (`0x002BCA40`), called from
  the start code at `0x00100084`, does this first.
- `InitExecPS2` (`0x002BCB50`) copies `0x7A8` bytes of code to `0x80074000` in the kernel (syscalls
  `0x74` and `0x5A`) and installs more patches.
- The IOP side is not in this file: no module images and no library names. `CShell::Construct` (`0x00186B70`)
  resets the IOP with `cdrom0:\IOPRP242.IMG` and loads seven IRX files from the disc, `SIO2MAN.IRX`
  among them; services are bound by their RPC numbers. The game registers no RPC of its own.
- `LoadExecPS2` and `ExecPS2` are never called. `GsGetIMR` (`0x002B4140`) is only reached from a dead
  screenshot helper.
- The names of the event flag wrappers are the SDK's `RFU081_DeleteEventFlag` to
  `RFU090_iReferEventFlagStatus`; `RFU091` (`0x002B3FD0`) is `GetEntryAddress`.
- `SetAlarm`, `iSetAlarm`, `ReleaseAlarm`, `iReleaseAlarm`: `0x002B3BA0`, `0x002B3C00`, `0x002B3BB0`,
  `0x002B3C10`.
