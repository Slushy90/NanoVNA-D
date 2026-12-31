# Simple menus for NanoVNA-D (Slushy90 / C0zy fork)

Branch `simple` of this fork of DiSlord's NanoVNA-D. Goal: keep **every** stock
function (port 2 included) but make the menus easier, for the 2.8" NanoVNA-H.
No measurement code is touched. **Left out on the H: SD card support** (file save/load,
`config.ini`, the SD console commands), to free flash. Take screenshots over USB instead.

## Build

    make TARGET=F072          # 2.8" NanoVNA-H, output build/H.bin

Flash over DFU at 0x08000000 (STM32CubeProgrammer with Full chip erase **unticked**,
or dfu-util). Flash use without SD card support: 82,300 of
98,304 bytes, so about 16 KB is free.

## Top menu

1. **ANTENNA SWR**: HF 1.5-31 MHz, 2m 144-146, 70cm 430-440, Marine VHF 156-163,
   or Custom range. Each preset: port 1, one SWR trace, marker 1 following the
   lowest SWR (marker tracking on, search set to minimum).
2. **SMITH CHART**: port 1 Smith chart over the current range.
3. **THROUGH PORT1 TO 2**: S21 loss in dB over the current range.
4. **FREQUENCY**: stock STIMULUS (start, stop, centre, span, CW).
5. **CALIBRATE**: stock, with clearer part names and LOAD (stock RECALL) beside SAVE.
6. **MARKERS**: stock.
7. **ADVANCED**: stock DISPLAY (all formats, scale, transform, smoothing), MEASURE.
8. **SETTINGS**: stock CONFIG.
9. **PAUSE / RESUME SWEEP**

## Where the code is (ui.c)

- `simple_trace()`, `menu_simple_swr_cb()`, `menu_simple_smith_cb()`,
  `menu_simple_thru_cb()`: the presets, just above `menu_top`. They only call
  stock functions (`set_sweep_frequency`, `set_trace_type`, `set_trace_enable`,
  `apply_VNA_mode`, `props_mode` marker tracking).
- `menu_antenna`, `menu_advanced`, `menu_top`: the new menus.
- `menu_calop`, `menu_cal`: label changes and the LOAD entry.

## Important

- Stock NanoVNA-D and DipStick share the same calibration flash area in different
  formats. Calibrate with this firmware's own CALIBRATE menu while it is on, and
  expect to redo DipStick's calibration when switching back.
- Menu buttons hold about 12 characters per line (fewer with a tick icon).
- Simulator: `tools/sim` runs the built `H.elf` in an ARM emulator (Unicorn) with a made-up
  antenna, filter and cable, taps the menus and saves screenshots. After a build:
  `pip install unicorn pyelftools pillow`, then `python3 tools/sim/tour.py` from an empty folder.
  It shows screens and menu logic only, not RF, touch hardware, timing or stack use.

- SD card support is switched off for the H by the `NANOVNA_F303` test around
  `__USE_SD_CARD__` in `nanovna.h`. `VNA_MODE_RESERVED_TIFF` keeps the saved settings bits in place.

## Status and ideas

- Next: guided calibration, presets that load their own calibration with a NO CAL
  warning, more one-tap jobs, big marker readout, Simple/Expert switch.

- Done: the menu layout and presets above (not yet tested on a unit).
- Ideas once tested: more preset bands, a preset for cable loss or VSWR across a
  range, bigger marker readout, trimming unused stock extras if flash runs out.
- Workflow: changes are committed and pushed; a .bin is only built on request.

The companion project, DipStick Lite in landscape, is on
github.com/Slushy90/NanoVNA-DipStick, branch `landscape`.
