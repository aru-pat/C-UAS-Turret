# Print files (rev C, Dec 8 2026)

One STL per printed part, straight from `cad/concept/build.py` (mm, Z up = NX Z up).
Matching STEP files (for NX) are in `cad/step/`. Each part is in its assembly position.

| File | Part | Print now? |
|---|---|---|
| sleeve.stl | Laser sleeve | yes (test print) |
| tiltpin.stl | Tilt pin | yes |
| motorcover.stl | Motor cover (optional) | yes |
| plate.stl | Floor plate | yes |
| spacer_top.stl, spacer_bottom.stl | Nucleo spacers | yes |
| cover.stl, hatch.stl | Cover + hatch | yes (bed must fit 253 x 230) |
| head.stl, head_back.stl | Head + back plate | wait for the flange hub (check 16 mm hole circle) |
| ubracket.stl | U-bracket | wait for the hub + 608 bearing |
| deck.stl | Deck | wait for the lazy susan |

Rev C changes (caliper measurements Dec 8): Nucleo spacers moved to the measured holes, base back wall 7 mm deeper
(the Nucleo is 133.2 long), motor 42 square with a 21 mm shaft, camera pocket open at the back with a Ø16 lens hole,
head back hole Ø22, deck wire slot 22 wide, cover 12 V hole Ø20, hub circle 16 mm (listing).
Floor plate now has printed posts: 2 for the PCB (Nucleo standoff studs self-tap in) and 4 for the Pi (M2 x 5 screws). No metal standoffs needed.

## Rev D (Dec 9): head v2
- head.stl = front shell, head_back.stl = push-fit door. 52 x 62 x 35 (+ door).
- Camera: TIGHT slot 36.4 x 36.4 (prints ~36.1). Laser: tight Ø6.5 bore, nose stops on the front wall.
- Door: push-fit lip with crush bumps, ONE horizontal bar across the middle 1/3 of the camera's back (Ø14 cut-out for the Ø12.56 cable boot), short tube behind the laser. No clips, pins or tabs. Only screws in the head = 4 hub screws.
- ubracket.stl: arms 66 mm apart inside (base 96 wide). motorcover.stl and tiltpin.stl moved/resized to match.
- sleeve.stl removed (not used anymore).
- GUESSES: lens 4 mm above the camera centre; cable boot 3 mm below centre. Measure before the final head print.
- Print: head front-face-down + door outside-face-down, NO supports, walls 40/60 mm/s, PETG 240/75, fan 30-40%. U-bracket base down, tree supports ON.
- The 2D drawings (cad/drawings) are still rev C for the head and U-bracket; use the STEP files for those.
