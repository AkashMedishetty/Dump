// config.h — per-build settings for the touch-cube launch trigger. Edit, then upload cube_trigger.ino.
// Board: ESP32 + LAN8720 Ethernet. Tested pin map below is for WT32-ETH01 v1.4; for Olimex ESP32-POE-ISO set
// BOARD_OLIMEX_POE and re-check free GPIOs against its schematic (Ethernet uses GPIO 0/12/18/19/21/22/23/25/26/27).
#pragma once

// ---------- board ----------
#define BOARD_WT32_ETH01 1          // 1 = WT32-ETH01, 0 = Olimex ESP32-POE / POE-ISO (ETH.begin() defaults)
#define FW_VERSION "1.0.0"

// ---------- network (static IP: no DHCP surprises on a show network) ----------
#define NET_IP      10, 0, 0, 50
#define NET_GATEWAY 10, 0, 0, 1
#define NET_MASK    255, 255, 255, 0
#define HOST_IP     10, 0, 0, 10    // show PC running bridge/show-bridge.mjs
#define HOST_PORT   9000            // bridge "oscIn"
#define LOCAL_PORT  9001            // cube listens here for /cube/state (bridge "cube.port")

// ---------- pins (WT32-ETH01) ----------
#define PIN_SDA     14              // MPR121 SDA (4.7k pull-up to 3V3 on the breakout)
#define PIN_SCL     15              // MPR121 SCL
#define PIN_EDGE     4              // → 74AHCT125 ch1 → 330 Ω → edge strips (WS2815, 12 V)
#define PIN_RINGS    2              // → 74AHCT125 ch2 → 330 Ω → pad rings (WS2812B, 5 V)
#define PIN_FLOOR   17              // → 74AHCT125 ch3 → 330 Ω → floor run (WS2815, 12 V)
#define PIN_GO      32              // → opto-isolated relay module IN (dry contact to the SFX / media trigger input)
#define PIN_ARM     35              // ← ARM key switch to GND, external 10 k pull-up to 3V3 (input-only pin)

// ---------- LEDs ----------
#define PADS          4             // palm pads (MPR121 electrodes E0..E3)
#define EP           30             // pixels per edge (500 mm @ 60/m)
#define RING         24             // pixels per pad ring
#define FP          360             // floor-run pixels (6 m @ 60/m)
#define COLOR_ORDER GRB             // check your strip: WS2815 batches vary (RGB/GRB)
#define BRIGHTNESS  217             // 0..255 global cap (≈ 85 %)
#define POWER_MA   9000             // FastLED power limiter at 12 V (PSU is 17 A; keep 40 % headroom)

// ---------- touch (MPR121) ----------
#define MPR_ADDR    0x5A
#define TOUCH_TH      8             // lower = more sensitive. Palm through 5 mm acrylic on a 110 mm copper pad: 6–10
#define RELEASE_TH    4
#define DEBOUNCE_MS  30

// ---------- show logic (standalone fallback mirrors the screen) ----------
#define HOST_TIMEOUT_MS 5000        // no STATE/PING from the host for this long → standalone
#define HOLD_MS         1000        // all palms held this long → countdown (standalone)
#define COUNT_FROM         3
#define COUNT_STEP_MS   1000
#define GO_CONTACT_MS    500
