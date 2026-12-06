# Licensing

RoboSeq, like Dinghy under it, is free software under the GNU General Public License, version 3 only (`GPL-3.0-only`, full text in
`LICENSE`). You may use, study, change and share it. If you give someone a firmware built from it, give them its
complete source under the same licence too.

## Who made what

| | |
| --- | --- |
| The platform: `firmware/hal/`, `firmware/loader/`, `crt0.S`, `app.ld`, `firmware/src/` (`usb.c`, `ota.c`, `recovery.c`, `lcd.c`, `gfx.c`, `libc.c`, `bootguard.h`, `uac_fir.h`), `tools/` | Copyright (C) 2026 Leo Kuroshita (@kurogedelic), Hügelton Instruments ([Felucca](https://github.com/hugelton/Felucca)), with the changes of [SLOOP](https://github.com/isod89/sloop-fm1) (isod89) |
| The SMK-37 board layer: `firmware/hal/smk_input.h`, `fm1_flash_map.h`, the SMK-37 parts of `fm1_cc.h`, `fm1_flash.h`, `fm1_lcd_hw.h`, `lcd.c`, `ota.c`, `bootguard.h`, `firmware/loader/`, `tools/fm1pkg_make.py`, `tools/fm1_install.py`, `tools/build.py`; `firmware/src/smk_wheel.h`; `tests/ota_test.c`, `ldr_test.c`, `install_test.py`, `smk_wheel_test.c`, `smk_pkg_test.py` | Copyright (C) 2026 M. Geisler (genkigenki/makkuro), from [genkigenki/sloop-fm1](https://github.com/genkigenki/sloop-fm1) branch `smk37` (the reference port of the [fm1-to-smk37](https://github.com/genkigenki/fm1-to-smk37) kit) |
| The TRS MIDI IN `firmware/src/midi_uart.c` | Felucca's, as sloopDX carries it, with the ring read by content from Felucca [Salt] 0.9-salt14 by ChanceTheMaker (found by keremimo) |
| The update loader's screen: `firmware/loader/ldr_screen.c`, `tests/ldr_screen_test.c` | Copyright (C) 2026 zvenson (from OberVave, the Firmware Hub's look); the idea, a loader that draws, its 5 x 7 letters and the order of things from [Skiff](https://github.com/illuminus5/skiff) by illuminus5, GPL-3.0 |
| From OberVave: the storage (blobs, slots), `LCD_IDLE`, the SMK-37 wiring of `platform.c`, `store.h`, the pad event queue in `smk_input.h`, `tests/smk_flash_test.c`, `tests/run_tests.sh`, the CI workflow | Copyright (C) 2026 zvenson |
| The wiring `platform.c`, the host mode `tests/`, the docs in `docs/` | zvenson |
| RoboSeq: the app `firmware/src/roboseq.c` (from Dinghy's `dinghy.c` by zvenson) and its `rs_*` files, `reference/roboseq.html`, `tests/roboseq/`, `tests/run_roboseq.sh`, `tests/parity/`, `tests/golden/`, `tools/art/`, `tools/trace/`, `tools/tone-ref/` (but `compressor.py`, a model of Chromium's compressor), `tools/video/`, `tools/emu_selfcheck.py`, `tools/docker/`, RoboSeq in the browser `web/app/`, the page `web/index.html` and its cheat sheet `web/cheat.html` with their tools `web/make_site.py`, `web/make_og.py`, `web/render_demos.sh` (the installer's `web/fm1pkg.js` and `fm1ota.js` are SLOOP's, Leo Kuroshita's, unchanged), the `Makefile`, the CI `.github/workflows/build.yml` (in place of Dinghy's `release.yml`), RoboSeq's logo, `docs/roboseq/`, `docs/releases/`, the project docs | Copyright (C) 2026 Joakim (joakimskurk) |
| The changes to Dinghy's own files, listed in `PLATFORM.md`: each of those files says so at its top ("Changed for RoboSeq") | Copyright (C) 2026 Joakim (joakimskurk) |

## Third-party material

| What | Licence | Where |
| --- | --- | --- |
| Terminus font 8x16 (ter-u16n), rendered into `firmware/gen/felucca_font.h` | SIL OFL 1.1 | `assets/fonts/Terminus-LICENSE.txt` |
| JieLi AC79 SDK: `uboot.boot`, `cfg_tool.bin`, `eq_cfg_hw.bin` are read from your SDK checkout at build time and placed in the package; no SDK files are in this tree | Apache-2.0 (its text: `LICENSES/Apache-2.0.txt`) | <https://gitee.com/Jieli-Tech/fw-AC79_AIoT_SDK> |

## The logo

Dinghy's logo, the designburg signet (Copyright (C) designburg, all rights reserved, not under the GPL), marks Dinghy
itself and is not in this repository, nor in its README kept here (`docs/dinghy/README.md`); a fork uses its own logo.

RoboSeq's own logo is `assets/roboseq-logo.svg` / `roboseq-logo.png` and `assets/roboseq-icon.png`: the firmware's
robots and lettering, written by `tools/art/logo.py`, GPL-3.0-only as the rest of RoboSeq.

## Trademarks

"Felucca" and "Hügelton Instruments" are names of Hügelton Instruments; "M-VAVE", "FM-1", "SMK-37" and "MKE-P37"
belong to their owners. Dinghy is not made or endorsed by them.
