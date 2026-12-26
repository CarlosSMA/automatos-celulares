"""Métricas espaciais e verificações para os experimentos."""

import numpy as np
from scipy import ndimage


def box_counting_dimension(binary_map):
    """Estima a dimensão fractal pela inclinação da curva de box-counting."""
    binary_map = np.asarray(binary_map, dtype=bool)
    if binary_map.ndim != 2:
        raise ValueError("binary_map deve ser uma matriz bidimensional.")
    if not binary_map.any():
        return 0.0

    height, width = binary_map.shape
    sizes = [size for size in (1, 2, 4, 8, 16, 32, 64, 128) if size <= max(height, width)]
    counts = []
    for size in sizes:
        padded_height = ((height + size - 1) // size) * size
        padded_width = ((width + size - 1) // size) * size
        padded = np.zeros((padded_height, padded_width), dtype=bool)
        padded[:height, :width] = binary_map
        blocks = padded.reshape(padded_height // size, size, padded_width // size, size)
        counts.append(np.count_nonzero(blocks.any(axis=(1, 3))))

    valid = np.asarray(counts) > 0
    if np.count_nonzero(valid) < 2:
        return 0.0
    slope, _ = np.polyfit(np.log(1 / np.asarray(sizes)[valid]), np.log(np.asarray(counts)[valid]), 1)
    return float(np.clip(slope, 0, 2))


def urban_metrics(urban):
    """Calcula área, componentes conectados e dimensão fractal."""
    urban = np.asarray(urban, dtype=bool)
    if urban.ndim != 2:
        raise ValueError("urban deve ser uma matriz bidimensional.")

    urban_cells = int(np.count_nonzero(urban))
    labels, cluster_count = ndimage.label(
        urban, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)
    )
    if cluster_count:
        sizes = np.bincount(labels.ravel())[1:]
        largest_cluster_fraction = float(sizes.max() / urban_cells)
    else:
        largest_cluster_fraction = 0.0

    return {
        "urban_cells": urban_cells,
        "urban_fraction": float(urban.mean()),
        "cluster_count": int(cluster_count),
        "largest_cluster_fraction": largest_cluster_fraction,
        "box_dimension": box_counting_dimension(urban),
    }


def rule90_step(state):
    """Aplica uma etapa da Regra 90 com condições de contorno periódicas."""
    state = np.asarray(state, dtype=bool)
    if state.ndim != 1:
        raise ValueError("state deve ser unidimensional.")
    return np.roll(state, 1) ^ np.roll(state, -1)


def validate_metrics():
    """Verifica a dimensão de um mapa cheio e uma evolução conhecida da Regra 90."""
    if not np.isclose(box_counting_dimension(np.ones((32, 32), dtype=bool)), 2.0, atol=1e-10):
        raise AssertionError("A validação de box-counting para uma área preenchida falhou.")

    initial = np.array([False, False, True, False, False])
    expected = np.array([False, True, False, True, False])
    if not np.array_equal(rule90_step(initial), expected):
        raise AssertionError("A validação da Regra 90 falhou.")
