# Simple menus for NanoVNA-D (Slushy90 / C0zy fork)

Branch `simple` of this fork of DiSlord's NanoVNA-D. Goal: keep **every** stock
function (port 2 included) but make the menus easier, for the 2.8" NanoVNA-H.
No measurement code is touched. **Left out on the H: SD card support** (file save/load,
`config.ini`, the SD console commands), to free flash. Take screenshots over USB instead.

## Build

    make TARGET=F072          # 2.8" NanoVNA-H, output build/H.bin

Flash over DFU at 0x08000000 (STM32CubeProgrammer with Full chip erase **unticked**,
or dfu-util). Flash use without SD card support: 88,888 of
98,304 bytes, so about 9 KB is free.

## On the chart

Tap the chart (or press the jog) for a **quick menu for that chart**. It stays open while you change things:
SCALE, BAND / RANGE, SHOW SMITH / SWR, MARKER (lowest, highest or by hand), ZOOM IN, ZOOM OUT,
CALIBRATE (the band on screen), MAIN MENU, CLOSE. Without a menu: tap the numbers up the side to change
the scale, or the start / stop frequency along the bottom to type a new one.

The big readout shows the marker value, frequency, R and X, and which calibration is in use.
**NO CAL** means none fits this range (or, in THROUGH, port 2 was never calibrated).

## Main menu

1. **ANTENNA SWR**: HF, 2m, 70cm, marine VHF, ALL or a typed range.
2. **SMITH CHART**: port 1, current range.
3. **THROUGH PORT1 TO 2**: loss in dB, with its own ranges.
4. **CABLE LENGTH**: under 3 m, 3 to 25 m, over 25 m, velocity factor, or type a known length to find the VF.
5. **FREQUENCY**, 6. **CALIBRATE**, 7. **MARKERS**, 8. **ADVANCED** (stock DISPLAY, MEASURE, PAUSE), 9. **SETTINGS**.

## Calibration

CALIBRATE walks through OPEN, SHORT, LOAD and an optional port 1 to port 2 step, checks the parts were
really swapped, and saves to that band's slot (0 HF, 1 2m, 2 70cm, 3 MARINE, 4 ALL). Picking a band loads its
own calibration, or ALL if that is the only one that fits. MANUAL is the stock calibration menu.

## Where the code is

- `ui.c`, just above `menu_top`: bands, calibration picking (`simple_pick_cal`), views (`simple_set_view`),
  quick menus (`menu_quick_*`), guided calibration (`simple_calibrate`), chart shortcuts (`simple_touch`).
- `plot.c`: `simple_view()` works out which simple chart is on screen from the settings. Anything the simple
  menus don't use (a second trace, another format...) brings the stock display and menu back by itself.
  `cell_draw_simple_info` and `cell_draw_simple_axis` draw the readout and axis.
- `main.c`: start-up defaults (HF SWR).

## Important

- Stock NanoVNA-D and DipStick share the same calibration flash area in different
  formats. Calibrate with this firmware's own CALIBRATE menu while it is on, and
  expect to redo DipStick's calibration when switching back.
- Menu buttons hold about 12 characters per line (fewer with a tick icon).
- Simulator: `tools/sim` runs the built `H.elf` in an ARM emulator (Unicorn) with a made-up
  antenna, filter and cable, taps the menus and saves screenshots. After a build:
  `pip install unicorn pyelftools pillow`, then run `tools/sim/check_charts.py` and `check_paths.py` with python3 from an empty folder.
  It shows screens and menu logic only, not RF, touch hardware, timing or stack use.

- SD card support is switched off for the H by the `NANOVNA_F303` test around
  `__USE_SD_CARD__` in `nanovna.h`. `VNA_MODE_RESERVED_TIFF` keeps the saved settings bits in place.

## Status and ideas

- Done and checked in the simulator, **not yet tried on a unit**: everything above.
- Ideas: choke and crystal jobs, a second marker in the simple views.
- Workflow: changes are committed and pushed; a .bin is only built on request.

The companion project, DipStick Lite in landscape, is on
github.com/Slushy90/NanoVNA-DipStick, branch `landscape`.
