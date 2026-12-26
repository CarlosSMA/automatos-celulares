"""Geração de uma paisagem sintética para os experimentos urbanos."""

import numpy as np


def generate_terrain(grid_size=128, seed=42):
    """Cria relevo, rede viária, cinturão verde e urbanização inicial."""
    if grid_size < 32:
        raise ValueError("grid_size deve ser pelo menos 32.")

    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:grid_size, 0:grid_size]
    center = (grid_size - 1) / 2
    radius = np.sqrt((x - center) ** 2 + (y - center) ** 2) / grid_size

    elevation = (
        0.55 * np.sin(x / grid_size * 2 * np.pi)
        + 0.35 * np.cos(y / grid_size * 2 * np.pi)
        + 0.5 * np.exp(-((x - 0.72 * grid_size) ** 2 + (y - 0.28 * grid_size) ** 2) / (0.18 * grid_size) ** 2)
        + rng.normal(0, 0.035, size=(grid_size, grid_size))
    )
    elevation = (elevation - elevation.min()) / (elevation.max() - elevation.min())
    gradient_y, gradient_x = np.gradient(elevation)
    slope = np.hypot(gradient_x, gradient_y)
    slope = np.clip(slope / max(float(np.quantile(slope, 0.98)), 1e-12), 0, 1)

    road_width = max(1, round(grid_size * 0.006))
    roads = (
        (np.abs(y - round(0.72 * (grid_size - 1))) <= road_width)
        | (np.abs(x - round(0.54 * (grid_size - 1))) <= road_width)
        | (np.abs(x - y) <= road_width)
    )

    initial_radius = max(2, round(grid_size * 0.025))
    urban_initial = (x - center) ** 2 + (y - center) ** 2 <= initial_radius**2
    greenbelt = (radius >= 0.19) & (radius <= 0.23)

    return {
        "elevation": elevation,
        "slope": slope,
        "roads": roads,
        "greenbelt": greenbelt,
        "urban_initial": urban_initial,
    }
