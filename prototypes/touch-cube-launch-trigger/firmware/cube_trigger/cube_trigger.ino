// cube_trigger.ino — touch-cube launch trigger firmware (ESP32 + LAN8720 Ethernet, Arduino-ESP32 core 3.x).
// Palm pads (MPR121) → PAD events to the show PC over USB serial AND OSC/UDP; the show PC answers with STATE
// messages and the cube runs the matching LED patterns on its edges, pad rings and the floor run to the LED wall.
// If the host goes silent the cube runs the show itself (standalone) and closes the GO contact if the ARM key is on.
//
// This is a port of ../../cube-core.js (same constants and pattern maths) — rehearse on sim.html, then flash.
// Libraries: FastLED (MIT) ≥ 3.6. Everything else is the ESP32 core (Wire, ETH, WiFiUdp).
// Board: "ESP32 Dev Module" for WT32-ETH01 (flash with a USB-UART adapter: IO0 to GND while resetting).
#include <Arduino.h>
#include <Wire.h>
#include <ETH.h>
#include <WiFiUdp.h>
#include <FastLED.h>
#include "config.h"

// ---------------- geometry (identical to cube-core.js) ----------------
static const float V[8][3] = {{-.5f,0,-.5f},{.5f,0,-.5f},{.5f,0,.5f},{-.5f,0,.5f},{-.5f,1,-.5f},{.5f,1,-.5f},{.5f,1,.5f},{-.5f,1,.5f}};
static const uint8_t EDGES[12][2] = {{0,1},{1,2},{2,3},{3,0},{0,4},{4,5},{5,6},{6,7},{7,4},{1,5},{2,6},{3,7}};
static const int8_t ROUTE[10] = {0,1,2,3,4,5,6,7,8,-4};   // -4 = edge 4 travelled downwards
static const uint8_t WARM[3] = {255,196,140}, VIOLET[3] = {86,34,255};

CRGB edge[12 * EP], rings[PADS * RING], floorRun[FP];

// ---------------- state ----------------
enum St { STANDBY, ATTRACT, ENGAGE, HOLD, COUNT, GO, REVEAL, RESET_ };
static const char* ST_NAME[] = {"STANDBY","ATTRACT","ENGAGE","HOLD","COUNT","GO","REVEAL","RESET"};
St state = ATTRACT; int stateN = 0; float since = 0, T = 0, hostSeen = -99;
bool down[PADS] = {0}; float downT[PADS]; bool standalone = false;
uint32_t rawSince[PADS]; bool raw[PADS] = {0};
struct Comet { float x, v, a; bool on; } comets[32];
float contactLeft = 0; bool netUp = false;
WiFiUDP udp;
const IPAddress hostIP(HOST_IP);

static inline float clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
static inline float sstep(float a, float b, float x) { float t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
static inline bool armKey() { return digitalRead(PIN_ARM) == LOW; }
int held() { int h = 0; for (int i = 0; i < PADS; i++) h += down[i]; return h; }
void addComet(float x, float v, float a) { for (auto &c : comets) if (!c.on) { c = {x, v, a, true}; return; } }

// ---------------- OSC out (int / string args only) ----------------
size_t oscPad(uint8_t* b, size_t o, const char* s) { size_t n = strlen(s) + 1; memcpy(b + o, s, n); o += n; while (o & 3) b[o++] = 0; return o; }
void oscSend(const char* addr, const char* tags, int32_t i0 = 0, int32_t i1 = 0, const char* s0 = nullptr) {
  if (!netUp) return;
  uint8_t b[128]; size_t o = oscPad(b, 0, addr); o = oscPad(b, o, tags);
  int ii = 0;
  for (const char* t = tags + 1; *t; t++) {
    if (*t == 'i') { int32_t v = ii++ == 0 ? i0 : i1; b[o++] = v >> 24; b[o++] = v >> 16; b[o++] = v >> 8; b[o++] = v; }
    else if (*t == 's') o = oscPad(b, o, s0 ? s0 : "");
  }
  udp.beginPacket(hostIP, HOST_PORT); udp.write(b, o); udp.endPacket();
}
void emitPad(int i, bool d) { Serial.printf("PAD %d %d\n", i, d ? 1 : 0); oscSend("/cube/pad", ",ii", i, d ? 1 : 0); }
void hello() { Serial.printf("HELLO %s %d\n", FW_VERSION, PADS); oscSend("/cube/hello", ",si", PADS, 0, FW_VERSION); }

// ---------------- state machine ----------------
void enter(St s, int n) {
  if (s == state && n == stateN) return;
  state = s; stateN = n; since = T;
  if (s == GO) { for (int i = 0; i < 6; i++) addComet(-i * 26.f, 900, 1); if (armKey()) contactLeft = GO_CONTACT_MS / 1000.f; if (standalone) oscSend("/cube/go", ","); }
  if (s == COUNT) addComet(0, 520, 1);
}
void hostState(const char* name, int n) {
  hostSeen = T; standalone = false;
  if (!strcmp(name, "PING")) return;
  for (int s = 0; s < 8; s++) if (!strcmp(name, ST_NAME[s])) { enter((St)s, n); return; }
}
void setPad(int i, bool d) {
  if (down[i] == d) return;
  down[i] = d; if (d) { downT[i] = T; addComet(0, 380, .9f); addComet(-14, 380, .9f); }
  emitPad(i, d);
}
void standaloneBrain() {
  int h = held(); bool all = h >= PADS; float st = T - since;
  switch (state) {
    case STANDBY: case ATTRACT: case RESET_: if (h > 0) enter(ENGAGE, h); else if (state == RESET_ && st > 2) enter(ATTRACT, 0); break;
    case ENGAGE: if (all) enter(HOLD, 0); else if (h == 0) enter(ATTRACT, 0); else stateN = h; break;
    case HOLD: if (!all) enter(ENGAGE, h); else if (st >= HOLD_MS / 1000.f) enter(COUNT, COUNT_FROM); break;
    case COUNT: if (st >= COUNT_STEP_MS / 1000.f) { if (stateN > 1) enter(COUNT, stateN - 1); else enter(GO, 0); } break;
    case GO: if (st >= 2.4f) enter(REVEAL, 0); break;
    case REVEAL: if (st >= 12 && h == 0) enter(RESET_, 0); break;
  }
}

// ---------------- LED patterns (port of cube-core.js render) ----------------
void put(CRGB& px, const uint8_t* c, float a) { a = clamp01(a); px = CRGB(c[0] * a, c[1] * a, c[2] * a); }
float topFill(int e, float f, float k) { static const int order[4] = {5,6,7,8}; for (int i = 0; i < 4; i++) if (order[i] == e) return k * 4 > i + f ? 1 : 0; return 0; }
void render() {
  int h = held(); float st = T - since, frac = (float)h / PADS;
  float speed = state == COUNT ? 10.f / (COUNT_STEP_MS / 1000.f) : (state == ATTRACT || state == STANDBY) ? 1.6f : 3.2f;
  float head = fmodf(T * speed, 10.f);
  for (int e = 0; e < 12; e++) {
    const float *A = V[EDGES[e][0]], *B = V[EDGES[e][1]]; bool vertical = A[1] != B[1];
    for (int p = 0; p < EP; p++) {
      float f = (p + .5f) / EP, y = A[1] + (B[1] - A[1]) * f, v = 0;
      switch (state) {
        case STANDBY: v = .04f; break;
        case ATTRACT: v = .06f + .16f * (.5f + .5f * sinf(T * PI / 2)); break;
        case ENGAGE: case HOLD: v = .18f; if (vertical && y <= frac * (.25f + .75f * frac) + .001f) v = 1; if (state == HOLD && y == 1) v = max(v, topFill(e, f, clamp01(st / (HOLD_MS / 1000.f)))); break;
        case COUNT: v = .25f + .75f * expf(-st * 4); break;
        case GO: v = st < .4f ? (((int)(st * 10)) % 2 ? .05f : 1) : .6f + .4f * expf(-(st - .4f) * 2); break;
        case REVEAL: v = .55f + .06f * sinf(T * 1.3f + e); break;
        case RESET_: v = .55f * (1 - sstep(0, 2, st)) + .06f; break;
      }
      if (state != STANDBY && state != REVEAL && state != GO) for (int r = 0; r < 10; r++) {
        int re = ROUTE[r], ee = abs(re); if (ee != e) continue;
        float pos = r + (re < 0 ? 1 - f : f), d = fmodf(fmodf(head - pos, 10.f) + 10.f, 10.f);
        if (d < .9f) v = max(v, 1 - d / .9f);
      }
      put(edge[e * EP + p], WARM, v);
    }
  }
  for (int i = 0; i < PADS; i++) for (int p = 0; p < RING; p++) {
    float v = 0, ang = (float)p / RING; const uint8_t* col = WARM;
    if (down[i]) { float rip = fmodf(T - downT[i], .75f) / .75f; v = .7f + .3f * cosf((ang - rip) * TWO_PI); }
    else if (state == STANDBY) { v = .05f; col = VIOLET; }
    else if (state == ATTRACT || state == ENGAGE || state == HOLD) { col = VIOLET; float d = fmodf(fmodf(ang - T * .5f - i * .25f, 1.f) + 1.f, 1.f); v = .12f + .6f * max(0.f, 1 - d / .18f); }
    else v = (state == GO || state == COUNT) ? 1 : .4f;
    put(rings[i * RING + p], col, v);
  }
  for (int p = 0; p < FP; p++) {
    float v = state == REVEAL ? .15f + .12f * (.5f + .5f * sinf(T * 1.2f - p * .02f)) : state == STANDBY ? 0 : .03f;
    if (state == COUNT) { float fill = (COUNT_FROM - stateN + clamp01(st / (COUNT_STEP_MS / 1000.f))) / (COUNT_FROM + 1); if ((float)p / FP < fill) v = max(v, .35f); }
    if (state == GO && st > .5f) v = max(v, .4f * (1 - sstep(.5f, 2.4f, st)) + .15f);
    for (auto &c : comets) if (c.on) { float d = c.x - p; if (d >= 0 && d < 22) v = max(v, c.a * (1 - d / 22)); }
    put(floorRun[p], WARM, v);
  }
}

// ---------------- MPR121 (datasheet / AN3944 register values, no library) ----------------
void mprW(uint8_t r, uint8_t v) { Wire.beginTransmission(MPR_ADDR); Wire.write(r); Wire.write(v); Wire.endTransmission(); }
bool mprInit() {
  mprW(0x80, 0x63); delay(2); mprW(0x5E, 0x00);                      // soft reset, stop mode
  for (int i = 0; i < 12; i++) { mprW(0x41 + 2 * i, TOUCH_TH); mprW(0x42 + 2 * i, RELEASE_TH); }
  const uint8_t filt[][2] = {{0x2B,1},{0x2C,1},{0x2D,14},{0x2E,0},{0x2F,1},{0x30,5},{0x31,1},{0x32,0},{0x33,0},{0x34,0},{0x35,0}};
  for (auto &f : filt) mprW(f[0], f[1]);
  mprW(0x5B, 0x11);                                                   // debounce 1/1
  mprW(0x5C, 0x10); mprW(0x5D, 0x24);                                 // 16 µA, 0.5 µs, 4 samples, 16 ms period
  mprW(0x7D, 200); mprW(0x7E, 130); mprW(0x7F, 180); mprW(0x7B, 0x0B);// auto-config for 3.3 V (big electrodes behind acrylic)
  mprW(0x5E, 0x80 | PADS);                                            // run: baseline from first sample, PADS electrodes
  Wire.beginTransmission(MPR_ADDR); return Wire.endTransmission() == 0;
}
uint16_t mprTouched() {
  Wire.beginTransmission(MPR_ADDR); Wire.write(0x00); if (Wire.endTransmission(false) != 0) return 0;
  if (Wire.requestFrom((uint8_t)MPR_ADDR, (uint8_t)2) != 2) return 0;
  uint16_t v = Wire.read(); v |= Wire.read() << 8; return v & 0x0FFF;
}

// ---------------- host input: serial lines + OSC ----------------
String line;
void pollSerial() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') { char name[16] = {0}; int n = 0; if (sscanf(line.c_str(), "STATE %15s %d", name, &n) >= 1) hostState(name, n); else if (line.startsWith("PING")) hostState("PING", 0); line = ""; }
    else if (c != '\r' && line.length() < 64) line += c;
  }
}
void pollOSC() {
  int len = udp.parsePacket(); if (len <= 0) return;
  uint8_t b[128]; len = udp.read(b, min(len, 127)); b[len] = 0;
  const char* addr = (const char*)b; size_t o = (strlen(addr) + 4) & ~3; if (o >= (size_t)len) { if (!strcmp(addr, "/cube/ping")) hostState("PING", 0); return; }
  const char* tags = (const char*)b + o; o += (strlen(tags) + 4) & ~3;
  if (!strcmp(addr, "/cube/state") && tags[1] == 's') {
    const char* s = (const char*)b + o; o += (strlen(s) + 4) & ~3; int n = 0;
    if (tags[2] == 'i' && o + 4 <= (size_t)len) n = (int32_t)(b[o] << 24 | b[o + 1] << 16 | b[o + 2] << 8 | b[o + 3]);
    hostState(s, n);
  } else if (!strcmp(addr, "/cube/ping")) hostState("PING", 0);
}

// ---------------- setup / loop ----------------
void onEth(arduino_event_id_t e) {
  if (e == ARDUINO_EVENT_ETH_GOT_IP || e == ARDUINO_EVENT_ETH_CONNECTED) { if (!netUp) { netUp = true; udp.begin(LOCAL_PORT); hello(); } }
  if (e == ARDUINO_EVENT_ETH_DISCONNECTED) netUp = false;
}
void setup() {
  Serial.begin(115200);
  pinMode(PIN_GO, OUTPUT); digitalWrite(PIN_GO, LOW); pinMode(PIN_ARM, INPUT);
  FastLED.addLeds<WS2812B, PIN_EDGE, COLOR_ORDER>(edge, 12 * EP);
  FastLED.addLeds<WS2812B, PIN_RINGS, GRB>(rings, PADS * RING);
  FastLED.addLeds<WS2812B, PIN_FLOOR, COLOR_ORDER>(floorRun, FP);
  FastLED.setBrightness(BRIGHTNESS); FastLED.setMaxPowerInVoltsAndMilliamps(12, POWER_MA);
  FastLED.clear(true);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  if (!mprInit()) Serial.println("ERR MPR121 not found");
  Network.onEvent(onEth);
#if BOARD_WT32_ETH01
  ETH.begin(ETH_PHY_LAN8720, 1, 23, 18, 16, ETH_CLOCK_GPIO0_IN);
#else
  ETH.begin();
#endif
  ETH.config(IPAddress(NET_IP), IPAddress(NET_GATEWAY), IPAddress(NET_MASK));
  hello();
}
void loop() {
  static uint32_t last = millis(), lastHb = 0, lastTouch = 0;
  uint32_t now = millis(); float dt = min(0.05f, (now - last) / 1000.f); last = now; T += dt;
  pollSerial(); pollOSC();
  if (now - lastTouch >= 10) {                       // 100 Hz touch scan + debounce
    lastTouch = now; uint16_t m = mprTouched();
    for (int i = 0; i < PADS; i++) { bool r = m >> i & 1; if (r != raw[i]) { raw[i] = r; rawSince[i] = now; } else if (now - rawSince[i] >= DEBOUNCE_MS) setPad(i, r); }
  }
  standalone = (T - hostSeen) * 1000 > HOST_TIMEOUT_MS;
  if (standalone) standaloneBrain();
  for (auto &c : comets) if (c.on) { c.x += c.v * dt; if (c.x > FP + 40) c.on = false; }
  if ((state == ENGAGE || state == HOLD) && held() > 0 && (int)(T * 3 * held()) != (int)((T - dt) * 3 * held())) addComet(0, 360, .75f);
  contactLeft = max(0.f, contactLeft - dt); digitalWrite(PIN_GO, contactLeft > 0 ? HIGH : LOW);
  if (now - lastHb >= 1000) { lastHb = now; int mask = 0; for (int i = 0; i < PADS; i++) mask |= down[i] << i; Serial.printf("HB %lu %d\n", (unsigned long)now, mask); oscSend("/cube/hb", ",ii", (int32_t)now, mask); }
  static uint32_t lastShow = 0;
  if (now - lastShow >= 16) { lastShow = now; render(); FastLED.show(); }
}
