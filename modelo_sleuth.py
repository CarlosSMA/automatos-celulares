"""Dinâmica simplificada de crescimento urbano inspirada no SLEUTH."""

import numpy as np
from scipy import ndimage


SCENARIOS = {
    "baseline": {
        "label": "Base",
        "road_attraction": 0.15,
        "terrain_resistance": 0.0,
        "greenbelt": False,
    },
    "roads": {
        "label": "Atração viária",
        "road_attraction": 0.90,
        "terrain_resistance": 0.0,
        "greenbelt": False,
    },
    "terrain": {
        "label": "Resistência do relevo",
        "road_attraction": 0.15,
        "terrain_resistance": 0.85,
        "greenbelt": False,
    },
    "preservation": {
        "label": "Cinturão verde",
        "road_attraction": 0.15,
        "terrain_resistance": 0.0,
        "greenbelt": True,
    },
    "combined": {
        "label": "Efeitos combinados",
        "road_attraction": 0.75,
        "terrain_resistance": 0.65,
        "greenbelt": True,
    },
}

DIFFUSION = 25
BREED = 35
SPREAD = 45
NEIGHBORS = ((-1, 0), (1, 0), (0, -1), (0, 1))
FOUR_CONNECTED = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)


def _can_grow(y, x, urban, terrain, scenario, rng):
    if urban[y, x] or (scenario["greenbelt"] and terrain["greenbelt"][y, x]):
        return False
    resistance = scenario["terrain_resistance"] * terrain["slope"][y, x]
    return rng.random() < 1 - resistance


def _add_random_valid_cell(urban, terrain, scenario, rng):
    available = ~urban
    if scenario["greenbelt"]:
        available &= ~terrain["greenbelt"]
    candidates = np.argwhere(available)
    if not len(candidates):
        return None

    order = rng.permutation(len(candidates))
    for index in order:
        y, x = candidates[index]
        if _can_grow(y, x, urban, terrain, scenario, rng):
            urban[y, x] = True
            return int(y), int(x)
    return None


def _grow_edges(urban, terrain, scenario, rng):
    frontier = ndimage.binary_dilation(urban, structure=FOUR_CONNECTED) & ~urban
    cells = np.argwhere(frontier)
    rng.shuffle(cells)

    for y, x in cells:
        if rng.random() < SPREAD / 100 and _can_grow(y, x, urban, terrain, scenario, rng):
            urban[y, x] = True


def _grow_near_roads(urban, terrain, scenario, rng):
    attraction = scenario["road_attraction"]
    if attraction <= 0:
        return

    urban_fringe = ndimage.binary_dilation(urban, structure=FOUR_CONNECTED) & ~urban
    road_zone = ndimage.binary_dilation(terrain["roads"], iterations=2)
    candidates = np.argwhere(urban_fringe & road_zone)
    if not len(candidates):
        return

    attempts = max(1, round(attraction * 3))
    for index in rng.permutation(len(candidates))[:attempts]:
        y, x = candidates[index]
        if rng.random() < attraction and _can_grow(y, x, urban, terrain, scenario, rng):
            urban[y, x] = True


def simulate_growth(terrain, scenario, years=20, rng=None):
    """Simula anos de crescimento e devolve os mapas do ano zero até o final."""
    if years < 1:
        raise ValueError("years deve ser pelo menos 1.")
    if rng is None:
        rng = np.random.default_rng(42)

    urban = terrain["urban_initial"].copy()
    history = [urban.copy()]

    for _ in range(years):
        spontaneous_attempts = max(1, round(DIFFUSION / 25))
        for _ in range(spontaneous_attempts):
            center = _add_random_valid_cell(urban, terrain, scenario, rng)
            if center is not None and rng.random() < BREED / 100:
                y, x = center
                neighbors = [
                    (y + dy, x + dx)
                    for dy, dx in NEIGHBORS
                    if 0 <= y + dy < urban.shape[0] and 0 <= x + dx < urban.shape[1]
                ]
                rng.shuffle(neighbors)
                for ny, nx in neighbors:
                    if _can_grow(ny, nx, urban, terrain, scenario, rng):
                        urban[ny, nx] = True
                        break

        _grow_edges(urban, terrain, scenario, rng)
        _grow_near_roads(urban, terrain, scenario, rng)
        history.append(urban.copy())

    return history
