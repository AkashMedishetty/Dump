// floor_matrix.glsl — GLSL TOP pixel shader: the LED floor matrix seen top-down (the reveal's ground), with the
// square pulse rings fired on every count and on GO. Matches main.js: 0.16-unit pitch, square LED pixels,
// flat colour only (PhE rules: no glow, no gradients — every pixel is one flat value).
// Uniforms (GLSL TOP → Vectors / Arrays):
//   uTime      absTime.seconds
//   uPitchPx   LED pitch in output pixels (≈ 30 at 1080p reveal framing)
//   uDim       0..1 global level (1 = attract/count, 0.28 = behind the reveal)
//   uRings[8]  vec4(t0, speed px/s, width px, amp) — write from a Script CHOP / Table on each count and GO
//   uInk, uBg  colours (theme ink / ground)
uniform float uTime;
uniform float uPitchPx;
uniform float uDim;
uniform vec4 uRings[8];
uniform vec3 uInk;
uniform vec3 uBg;
out vec4 fragColor;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void main() {
	vec2 res = uTDOutputInfo.res.zw;
	vec2 px = vUV.st * res - 0.5 * res;            // centred output pixels
	vec2 cell = floor(px / uPitchPx + 0.5);
	vec2 c = cell * uPitchPx;                      // pixel centre of this LED
	float d = max(abs(c.x), abs(c.y));             // square (Chebyshev) distance: LED-like rings
	float lit = 0.0;
	for (int i = 0; i < 8; i++) {
		vec4 r = uRings[i];
		if (r.w <= 0.0) continue;
		float front = (uTime - r.x) * r.y;
		lit = max(lit, r.w * clamp(1.0 - abs(d - front) / r.z, 0.0, 1.0));
	}
	float tw = step(0.985, hash(cell + floor(uTime * 4.0))) * 0.25;   // idle shimmer: a few pixels breathe
	lit = max(lit, tw);
	float size = uPitchPx * (0.15 + 0.11 * lit);
	vec2 q = abs(px - c);
	float inside = step(q.x, size * 0.5) * step(q.y, size * 0.5);
	float a = (0.13 + 0.87 * lit) * uDim * inside;
	fragColor = TDOutputSwizzle(vec4(mix(uBg, uInk, a), 1.0));
}
