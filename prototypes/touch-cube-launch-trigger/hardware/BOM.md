# Bill of materials: touch-cube launch trigger

One 500 mm cube on a 450 mm plinth (total height about 1 m, at palm height for a standing VIP), four palm pads on top, an LED run on the floor to the LED wall, and a dry GO contact. Prices are indicative December 2026 street prices (EUR, excluding VAT). Check them locally; the Malaysian and Indian vendors in the source reels build the same thing from local stock.

## Cube shell

| Qty | Part | Spec / notes | ≈ € |
|---|---|---|---|
| 5 | Opal acrylic panels | 5 mm, 490 × 490 mm, LED-diffusing opal (e.g. Plexiglas LED 0M200 SC); the top panel gets the printed palm targets | 120 |
| 12 | Aluminium LED channel | 500 mm, corner (45°) profile with opal diffuser, for the edges | 60 |
| 1 | Corner frame | 20 × 20 mm aluminium extrusion cube frame + 8 three-way corner connectors | 55 |
| 1 | Plinth | 450 × 600 × 600 mm MDF or birch ply, painted matt black, ventilated service door, cable gland at the back | 90 |
| 1 | Vinyl print | 4 palm targets, white on clear, matt laminate, for the top panel | 25 |

## Electronics

| Qty | Part | Spec / notes | ≈ € |
|---|---|---|---|
| 1 | WT32-ETH01 | ESP32 + LAN8720 Ethernet (alternative: Olimex ESP32-POE-ISO; set `BOARD_WT32_ETH01 0`) | 18 |
| 1 | USB-UART adapter | CP2102 / CH340, 3.3 V, for flashing and USB-serial mode | 6 |
| 1 | MPR121 breakout | 12-channel capacitive touch, I²C 0x5A (e.g. Adafruit 1982) | 9 |
| 4 | Copper foil electrodes | 110 mm discs cut from conductive-adhesive copper tape, under the top panel | 8 |
| 1 m | Shielded 2-core cable | electrode leads ≤ 40 cm, shield to GND at the MPR121 end only | 4 |
| 1 | 74AHCT125 | quad level shifter, DIP-14 on perfboard with a 100 nF decoupling cap | 2 |
| 3 | 330 Ω resistors | series resistor at each data output | 0.3 |
| 6 m | WS2815 strip, 12 V, 60/m | edge strips (12 × 30 px = 6 m); IP30 is fine indoors | 60 |
| 6 m | WS2815 strip, 12 V, 60/m | floor run (360 px) in a floor-tape channel or cable ramp with an opal cover | 60 |
| 4 | WS2812B ring, 24 px | about 85 mm OD, one per palm pad | 24 |
| 1 | PSU 12 V 17 A | Mean Well LRS-200-12, enclosed, mounted on the plinth floor | 35 |
| 1 | Buck 12 → 5 V 5 A | for the pad rings and logic | 8 |
| 1 | Fuse block | 4-way blade fuse holder; fuses 5 A, 5 A, 3 A | 10 |
| 3 | Capacitor 1000 µF 25 V | across +/− at each strip input | 2 |
| 1 | IEC inlet | fused switch combo (T3.15 A), panel mount | 8 |
| 1 | Opto-isolated relay module | 1-channel, 5 V coil, dry contact COM/NO | 4 |
| 1 | XLR-3 female panel socket | "GO" contact out (pins 2/3 = NO/COM) | 6 |
| 1 | Key switch | 2-position, removable key in the off position ("ARM") | 12 |
| 1 | RJ45 panel feed-through | Neutrik NE8FDP etherCON or similar | 15 |
| – | Wire | 1.5 mm² for 12 V runs, 0.5 mm² for 5 V, silicone hook-up wire, ferrules, WAGO 221 | 25 |

## Show side

| Qty | Part | Spec / notes |
|---|---|---|
| 1 | Show PC | Any laptop with Chrome or Edge (Web Serial). Runs `index.html` to the LED wall processor (HDMI or DP) and `bridge/show-bridge.mjs` (Node ≥ 18). |
| 1 | Network switch | Unmanaged gigabit is fine. Put the cube, show PC, lighting desk, laser and media server on one show VLAN (10.0.0.0/24). |
| – | Cat6 | Cube to FOH switch, ≤ 90 m. Use etherCON on stage. |
| 1 | Backup GO | The stage manager's QLab or desk sends OSC `/show/go` to the bridge, or the operator presses Space on the show PC. |

**Total electronics and shell:** about €690 in parts, plus about 2 days to build and 0.5 day to tune and test.

## Build notes

1. **Electrodes:** stick one copper disc under the top acrylic, centred on each printed palm. Solder a shielded lead to each disc. Keep the leads apart and away from the LED data lines. Run `mprInit()` with the top panel installed: the MPR121 auto-config sets the baseline through the acrylic. Then tune `TOUCH_TH`/`RELEASE_TH` in `config.h` so a palm triggers but a sleeve brushing past doesn't. Start at 8/4.
2. **Rings:** mount each 24-px ring flush under the acrylic around its electrode. The ring PCB must not overlap the copper.
3. **Edges:** run the strips in the 45° channels in the order of `EDGES` in `cube-core.js` (bottom loop, front-left vertical up, top loop, then the other three verticals up). Use short jumpers at the corners. Inject 12 V at both the start and the end.
4. **Floor run:** the strip starts at the plinth's stage-right face and ends under the LED wall at the operator-chosen entry point. Gaffer it or lay it in a low cable ramp with an opal cover. Inject 12 V again at 3 m.
5. **Grounding:** star ground at the PSU −V. The ESP32, the level shifter, the MPR121 and every strip share it. Without a common ground you get flickering data.
6. **Safety:** fuse every run. Strain-relieve every lead that leaves the plinth. Keep mains wiring in the PSU's own compartment, PAT-test the unit, and keep the service door locked during the show. The GO contact only *requests* an effect: confetti, CO₂ and pyro are fired by their licensed operator's system with its own arm and interlock.
