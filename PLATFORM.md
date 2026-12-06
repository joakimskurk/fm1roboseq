# PLATFORM

RoboSeq runs on **Dinghy 0.4**, imported as source (the first commit of this repo, unchanged).

- upstream: https://github.com/zvenson/dinghy
- commit: `22acb9165ebc8baa712af3aff8c507e230c1e028` (2026-10-23, "Dinghy 0.4")
- and upstream's `f77bf032` (2026-11-03): `firmware/hal/fm1_flash_map.h` accepts the UC25HQ80 (`0xB36014`) of
  FM-1s sold since autumn 2026 beside the Puya `0x856014` (without it the update loader refuses to install on them);
  `tests/roboseq/flash_id_test.c` holds it
- that is all of **Dinghy 0.5**'s code (2026-11-07, checked 2026-11-10): its other changes are its README and its
  `release.yml`, which RoboSeq does not use (`build.yml`, zvenson/fm1-build)
- and **Dinghy 0.6.1**'s platform (`db6625d`, 2026-11-27; taken 2026-12-06): `firmware/src/lcd.c` starts the screen
  with M-VAVE's own ST7789V values in M-VAVE's order (porch, gate, VCOM, the supplies, 60 Hz, both gammas, one data
  line, full brightness), so the newer FM-1s (the FM-1/M-VAVE logo under the screen) are no longer washed out,
  without reds, or blank; the update loader takes the same file (`firmware/loader/loader.c`). 0.6's hooks come with
  it, off unless an app defines them: `LCD_MIRROR` (lcd.c) and `MIDI_RT_HOOK` (`midi_uart.c`, `usb.c`,
  `tests/host.c`). These four files now equal 0.6.1's. The rest of 0.6 is its own app's kit (`dinghy.c`,
  `kit_*.h`, `screen_mirror/`: MIDI clock, FM-1 Mirror, backup over SysEx), which RoboSeq does not use
- Dinghy's docs are in `docs/dinghy/` (`API.md`, `RULES.md`, `MAKE-IT-YOURS.md`, `SMK37.md`), with its README as
  `docs/dinghy/README.md` (the toolchain, the SDK, the host mode), a note at its top saying whose it is

## What differs from upstream

Kept small, so a later Dinghy can be merged by diffing these files.

| file | change |
| --- | --- |
| `firmware/src/dinghy.c` | renamed `roboseq.c`: the app; `APP_NAME "ROBOSEQ"`, `STORE_MAGIC` "RSEQ" |
| `tools/build.py` | compiles `roboseq.c`; outputs `roboseq.*`; identity `FM-1_7626737` for every build (D31, D49); loader screen "ROBOSEQ" in mint `0x8FFA`; data family `ROBOSEQ` |
| `build.sh` | a comment |
| `tests/run_host.sh` | builds `roboseq.c` as `build/host/roboseq` |
| `tests/run_tests.sh` | `roboseq.*` names; the SMK-37 packages' identities `_7626737`; the loader's screen tested with RoboSeq's own name and colour (`tools/build.py`), so a letter its font lacks fails |
| `firmware/loader/ldr_screen.c` | a Q in the loader's 5 x 7 letters (at the end of `LDR_CH` and its font): Dinghy's has none, so the loader showed "ROBOSE" (2026-12-06; J and Z are missing upstream too) |
| `tests/install_test.py` | `roboseq.*` names |
| `README.md` | moved to `docs/dinghy/README.md`; RoboSeq's README in its place |
| `docs/*.md` | moved to `docs/dinghy/`, as they are |
| `assets/logo.svg`, `logo.png`, `docs/screen.png` | removed: Dinghy's logo (designburg's, all rights reserved, not under the GPL) and its screen, both shown only in Dinghy's README; RoboSeq's own logo is `assets/roboseq-logo.*` |
| `LICENSES/Apache-2.0.txt` | added: the licence of the three JieLi SDK files the package carries (`LICENSING.md`) |
| `.github/workflows/release.yml` | replaced by `build.yml` (zvenson/fm1-build, as SkurkyMello) |
| `firmware/src/platform.c` | with `DINGHY_WEB` (and `DINGHY_HOST`) it includes `web/app/web_host.c` in place of `tests/host.c`: RoboSeq in the browser (D44), the same three lines as FM-1 Clock's |

Each of Dinghy's files changed here says so at its top: "Changed for RoboSeq by Joakim (joakimskurk), 2026;
PLATFORM.md lists the changes" (GPL-3.0 section 5(a)); the docs in `docs/dinghy/` in a comment or their note.

Nothing else in `firmware/hal/`, `firmware/loader/`, `firmware/app.ld`, `platform.c` or `tests/host.c` is changed but
upstream's own `f77bf032`, 0.6.1's four files above and the loader's Q.

## Updating Dinghy

1. Diff the new upstream against the commit above for the imported paths.
2. Apply upstream changes; re-apply the table above.
3. `make test`, CI's firmware job, a boot in fm1-emu.
4. Update the commit here.
