"""Periodic gravity waves and refracted sunlight for the tracking camera."""

from functools import lru_cache
from math import cos, pi, sin, tau

import bpy
import numpy as np
from geometry import add
from scenery import SEA, SPAN, TRAVEL

LOOP_FRAMES = 192
PERIOD = LOOP_FRAMES / 30
SUN_DIRECTION = (4, -6, 7)
WATER_IOR = 1.334


def sample(a, x, y):
    n = a.shape[0]
    ix = np.floor(x).astype("i")
    iy = np.floor(y).astype("i")
    u = x - ix
    v = y - iy
    return (1 - v) * ((1 - u) * a[iy % n, ix % n] + u * a[iy % n, (ix + 1) % n]) + v * (
        (1 - u) * a[(iy + 1) % n, ix % n] + u * a[(iy + 1) % n, (ix + 1) % n]
    )


@lru_cache(maxsize=3)
def initial_spectrum(length, n, peak, angle, spread, depth, seed):
    """TMA depth factor on a directional JONSWAP density on a Cartesian k-grid."""
    g = 9.81
    kx, ky = np.meshgrid(np.fft.fftfreq(n, d=length / n) * tau, np.fft.fftfreq(n, d=length / n) * tau)
    k = np.hypot(kx, ky)
    k[0, 0] = 1e-7
    kd = k * depth
    th = np.tanh(kd)
    om = np.sqrt(g * k * th)
    slope = g * (th + kd * (1 - th**2)) / (2 * om)
    op = np.sqrt(g * tau / peak * np.tanh(tau / peak * depth))
    sigma = np.where(om <= op, 0.07, 0.09)
    fetch = 3.3 ** np.exp(-0.5 * ((om - op) / (sigma * op)) ** 2)
    density = g**2 * om**-5 * np.exp(-1.25 * (op / om) ** 4) * fetch
    density *= th**2 / (1 + 2 * kd / np.sinh(np.minimum(2 * kd, 75)))
    cosine = (kx * cos(angle) + ky * sin(angle)) / k
    direction = np.maximum((1 + cosine) * 0.5, 0) ** spread
    amp = np.sqrt(density * direction * slope / k) * np.exp(-0.5 * (k * length / (pi * n * 0.64)) ** 4)
    # Keep the slow swells and express the shorter waves with painted edges.
    amp *= np.exp(-0.5 * (k / max(5.1, 1.92 * tau / peak)) ** 4)
    rng = np.random.default_rng(seed)
    z = (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))) * amp
    z[0, 0] = 0
    # Each component must complete a whole number of cycles during the shot.
    phase = -1j * tau * np.round(om * PERIOD / tau)
    return z, phase, kx, ky, k


def sea_band(t, length, n, peak, hs, angle, spread, depth, seed):
    initial, phase, kx, ky, k = initial_spectrum(length, n, peak, angle, spread, depth, seed)
    z = initial * np.exp(phase * t)

    def fft(field):
        return np.fft.ifft2(field).real

    h = fft(z)
    scale = hs / (4 * h.std())
    return (h * scale, fft(z * 1j * kx / k) * scale, fft(z * 1j * ky / k) * scale)


def solar_map(bands, t, movie):
    # Project a regular field of sun rays through the surface, using Snell's
    # law, then accumulate flux into the sand plane with a bilinear footprint.
    n = 1024 if movie else 1536
    extent = TRAVEL / 2
    px = extent / n
    x, y = np.meshgrid(np.arange(n) * px, np.arange(n) * px)
    h = np.zeros_like(x)
    for length, (heights, _, _) in bands[:2]:
        factor = heights.shape[0] / length
        h += sample(
            heights,
            (x + TRAVEL * t / (1 if length == TRAVEL else 2)) * factor,
            (y + (0 if length == TRAVEL else 2)) * factor,
        )
    gy, gx = np.gradient(h, px)
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    nx, ny = -gx * nz, -gy * nz
    sunlight = np.array(SUN_DIRECTION, dtype=float)
    sunlight /= np.linalg.norm(sunlight)
    mu = 1 / WATER_IOR
    a = -(nx * sunlight[0] + ny * sunlight[1] + nz * sunlight[2])
    q = mu * a + np.sqrt(1 - mu * mu * (1 - a * a))
    travel = (1.5 + h) / (mu * sunlight[2] + q * nz)
    impact_x = (x - travel * (mu * sunlight[0] + q * nx)) / px
    impact_y = (y - travel * (mu * sunlight[1] + q * ny)) / px
    ix = np.floor(impact_x).astype(int)
    iy = np.floor(impact_y).astype(int)
    fx = impact_x - ix
    fy = impact_y - iy
    out = np.zeros(n * n)
    for i, w in [(0, 1 - fx), (1, fx)]:
        for j, b in [(0, 1 - fy), (1, fy)]:
            out += np.bincount(
                (((iy + j) % n) * n + (ix + i) % n).ravel(), weights=(w * b).ravel(), minlength=n * n
            )
    out = out.reshape((n, n))
    for _ in range(2):
        for axis in [0, 1]:
            out = 0.5 * out + 0.25 * (np.roll(out, -1, axis) + np.roll(out, 1, axis))
    im = bpy.data.images.get("Refracted light on sand") or bpy.data.images.new(
        "Refracted light on sand", width=n, height=n, float_buffer=True, alpha=False
    )
    im.colorspace_settings.name = "Non-Color"
    pix = np.ones((n, n, 4), dtype="f")
    pix[:, :, :3] = out[:, :, None]
    im.pixels.foreach_set(pix.ravel())
    im.update()
    return im


def spectrum(frame, *, movie, night, material=None):
    """Create the camera's ocean grid once and update its wave field for subsequent frames."""
    t = (frame - 1) / LOOP_FRAMES
    depth = 3.2
    wave_scale = 0.38 if night else 0.53
    bands = []
    for wavelength, grid, peak, h, a, spread, seed in [
        (TRAVEL, 512, 6.6, 0.225, 0.54, 13, 42),
        (TRAVEL / 2, 640, 1.64, 0.082, 2.11, 15, 512),
        (TRAVEL / 8, 384, 0.52, 0.011, 1.6, 5, 847),
    ]:
        bands.append(
            (wavelength, sea_band(t, wavelength, grid, peak, h * wave_scale, a, spread, depth, seed))
        )
    n, m = (590, 632) if movie else (812, 814)
    u, v = np.meshgrid(np.linspace(-0.756, 0.756, n), np.geomspace(6.2, 510, m))
    # Spend vertices near the camera and widen the grid toward the horizon.
    lateral = u * v
    x = 12.6 + lateral * cos(0.895) - v * sin(0.895)
    y = -10.1 + lateral * sin(0.895) + v * cos(0.895)
    z = np.full_like(x, SEA)
    dx = np.zeros_like(z)
    dy = dx.copy()
    chop = 1.17
    for j, (length, fields) in enumerate(bands):
        factor = fields[0].shape[0] / length
        att = np.minimum(1, [234, 92, 21][j] / v)
        # Large waves drift past. Details and local wake travel with each pier.
        xx = (x + TRAVEL * t / [1, 2, 4][j]) * factor
        yy = (y + j * 2) * factor
        h, wx, wy = [sample(f, xx, yy) for f in fields]
        z += att * h
        dx += att * chop * wx
        dy += att * chop * wy
    # Wave displacement and a boundary disturbance around piles.
    px = (x + TRAVEL * t + SPAN * 0.5) % SPAN - SPAN * 0.5
    py = np.maximum(np.abs(y) - 1.33, 0)
    radius = np.hypot(px, py)
    z += np.exp(-1.24 * radius) * np.sin(tau * (radius * 1.72 - 5 * t)) * 0.055

    def det(f, g):
        f1, f2 = np.gradient(f)
        g1, g2 = np.gradient(g)
        return f1 * g2 - f2 * g1

    jac = det(x + dx, y + dy) / det(x, y)
    crest = np.clip((0.565 - jac) * 2.2, 0, 1) * np.clip((z - SEA) * 11, 0, 1)
    # Assign per-vertex compression so the shader can break up the crests.
    verts = np.column_stack(((x + dx).ravel(), (y + dy).ravel(), z.ravel())).astype("f")
    if material is None:
        me = bpy.data.objects["Bay"].data
        me.vertices.foreach_set("co", verts.ravel())
        me.attributes["Breaking"].data.foreach_set("value", crest.astype("f").ravel())
        me.update()
        if not night:
            solar_map(bands, t, movie)
        return
    i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    faces = np.column_stack([i, i + 1, i + 1 + n, i + n]).astype("i")
    me = bpy.data.meshes.new("Wave spectrum")
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(len(faces), dtype="i") * 4)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    me.update()
    attr = me.attributes.new("Breaking", "FLOAT", "POINT")
    attr.data.foreach_set("value", crest.astype("f").ravel())
    add(bpy.data.objects.new("Bay", me), None, (0, 0, 0), mat=material)
    return None if night else solar_map(bands, t, movie)
