"""The façade for film 10, in metres. x ∈ [-12, 12], z ∈ [0, 15], the wall face at y = 0. Used by both the simulation
masks (content uv = ((x + 12) / 24, z / 15)) and the Blender build, so the projection lands on the architecture."""
FW, FH = 24.0, 15.0

# (cx, z0, width, height) — dark glass openings
DOORS = [(x, 0.6, 2.2, 3.4) for x in (-8, -4, 0, 4, 8)]  # arched: a half-circle of radius width/2 on top
WINDOWS = [(x, 6.5, 1.5, 3.8) for x in (-9, -6, -3, 0, 3, 6, 9)]
ATTIC_WINDOWS = [(x, 12.1, 1.0, 1.0) for x in (-9, -6, 6, 9)]
# (x0, x1, z0, z1, depth) — protruding bands and pilasters
BANDS = [
    (-12.4, 12.4, 0.0, 0.6, 0.18),  # plinth
    (-12.5, 12.5, 5.0, 5.5, 0.4),  # first cornice
    (-12.7, 12.7, 11.0, 11.7, 0.6),  # main cornice
    (-12.3, 12.3, 13.5, 13.8, 0.3),  # attic cap
]
PILASTERS = [(x - 0.3, x + 0.3, 5.5, 11.0, 0.15) for x in (-10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.5, 10.5)]
SILLS = [(cx - w / 2 - 0.15, cx + w / 2 + 0.15, z0 - 0.15, z0, 0.22) for cx, z0, w, h in WINDOWS]
PEDIMENT = (-5.0, 5.0, 13.8, 15.0)  # a low triangle on the attic


def to_px(x, z, W, H):
    return (x + FW / 2) / FW * W, (1 - z / FH) * H
