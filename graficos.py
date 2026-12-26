"""Gráficos dos resultados das simulações."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.animation import FuncAnimation, PillowWriter
import matplotlib.pyplot as plt
import pandas as pd

from modelo_sleuth import SCENARIOS


def generate_figures(results, snapshots_by_scenario, output_dir):
    """Salva séries, mapas de checkpoints, mapas finais e GIF comparativo."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    grouped = results.groupby(["scenario", "year"], as_index=False).agg(
        urban_fraction=("urban_fraction", "mean"),
        box_dimension=("box_dimension", "mean"),
        cluster_count=("cluster_count", "mean"),
    )

    figure, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    metrics = (
        ("urban_fraction", "Área urbanizada (fração)"),
        ("box_dimension", "Dimensão fractal"),
        ("cluster_count", "Número de componentes"),
    )
    for axis, (column, title) in zip(axes, metrics):
        for scenario, series in grouped.groupby("scenario"):
            axis.plot(series["year"], series[column], label=scenario)
        axis.set_title(title)
        axis.set_xlabel("Ano")
        axis.grid(alpha=0.25)
    axes[0].set_ylabel("Média entre repetições")
    axes[-1].legend(fontsize=8)
    figure.tight_layout()
    figure.savefig(output_dir / "evolucao_crescimento.png", dpi=300)
    plt.close(figure)

    snapshot_years = sorted(next(iter(snapshots_by_scenario.values())))
    for scenario, snapshots in snapshots_by_scenario.items():
        for year in snapshot_years:
            figure, axis = plt.subplots(figsize=(5, 5))
            axis.imshow(snapshots[year], cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
            axis.set_title(f"{SCENARIOS[scenario]['label']} - ano {year}")
            axis.set_axis_off()
            figure.tight_layout()
            figure.savefig(output_dir / f"estado_{scenario}_ano_{year:02d}.png", dpi=200)
            plt.close(figure)

    final_maps = {
        scenario: snapshots[max(snapshots)]
        for scenario, snapshots in snapshots_by_scenario.items()
    }
    figure, axes = plt.subplots(1, len(final_maps), figsize=(3.5 * len(final_maps), 4))
    if len(final_maps) == 1:
        axes = [axes]
    for axis, (scenario, urban) in zip(axes, final_maps.items()):
        axis.imshow(urban, cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
        axis.set_title(SCENARIOS[scenario]["label"])
        axis.set_axis_off()
    figure.tight_layout()
    figure.savefig(output_dir / "mapas_finais.png", dpi=300)
    plt.close(figure)

    figure, axes = plt.subplots(1, len(snapshots_by_scenario), figsize=(3.5 * len(snapshots_by_scenario), 4))
    if len(snapshots_by_scenario) == 1:
        axes = [axes]

    def update(year):
        for axis, (scenario, snapshots) in zip(axes, snapshots_by_scenario.items()):
            axis.clear()
            axis.imshow(snapshots[year], cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
            axis.set_title(SCENARIOS[scenario]["label"])
            axis.set_axis_off()
        figure.suptitle(f"Evolução urbana - ano {year}")
        return axes

    animation = FuncAnimation(
        figure,
        update,
        frames=snapshot_years,
        interval=2000,
        repeat=True,
    )
    animation.save(output_dir / "evolucao_comparativa.gif", writer=PillowWriter(fps=0.5), dpi=100)
    plt.close(figure)
