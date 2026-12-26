"""Ponto de entrada para os experimentos SLEUTH sintéticos."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from graficos import generate_figures
from metricas import urban_metrics, validate_metrics
from modelo_sleuth import SCENARIOS, simulate_growth
from terreno import generate_terrain


DEFAULT_SEED = 42
DEFAULT_GRID_SIZE = 128
DEFAULT_ITERATIONS = 3
DEFAULT_YEARS = 20
SNAPSHOT_INTERVAL = 5


def parse_args():
    parser = argparse.ArgumentParser(
        description="Simula crescimento urbano sintético com um autômato celular inspirado no SLEUTH."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help=f"Semente aleatória (padrão: {DEFAULT_SEED}).")
    parser.add_argument(
        "--grid-size",
        type=int,
        default=DEFAULT_GRID_SIZE,
        help=f"Lado da grade quadrada (padrão: {DEFAULT_GRID_SIZE}; mínimo: 32).",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=DEFAULT_ITERATIONS,
        help=f"Repetições por cenário (padrão: {DEFAULT_ITERATIONS}).",
    )
    parser.add_argument(
        "--scenario",
        nargs="+",
        choices=tuple(SCENARIOS),
        default=None,
        help="Cenários a executar; sem esta opção, executa todos.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("."),
        help="Diretório-base de saída (padrão: diretório atual).",
    )
    args = parser.parse_args()
    if args.grid_size < 32:
        parser.error("--grid-size deve ser pelo menos 32.")
    if args.iterations < 1:
        parser.error("--iterations deve ser pelo menos 1.")
    if args.scenario and len(set(args.scenario)) != len(args.scenario):
        parser.error("--scenario não deve conter nomes repetidos.")
    return args


def run_experiments(args):
    validate_metrics()
    terrain = generate_terrain(args.grid_size, args.seed)
    scenario_names = args.scenario or list(SCENARIOS)
    snapshot_years = list(range(0, DEFAULT_YEARS + 1, SNAPSHOT_INTERVAL))
    if snapshot_years[-1] != DEFAULT_YEARS:
        snapshot_years.append(DEFAULT_YEARS)
    rows = []
    snapshots_by_scenario = {}

    for scenario_name in scenario_names:
        scenario = SCENARIOS[scenario_name]
        for repetition in range(args.iterations):
            rng = np.random.default_rng(args.seed + repetition)
            history = simulate_growth(terrain, scenario, years=DEFAULT_YEARS, rng=rng)
            if repetition == 0:
                snapshots_by_scenario[scenario_name] = {
                    year: history[year] for year in snapshot_years
                }
            for year, urban in enumerate(history):
                rows.append(
                    {
                        "scenario": scenario_name,
                        "scenario_label": scenario["label"],
                        "repetition": repetition + 1,
                        "year": year,
                        **urban_metrics(urban),
                    }
                )

    results = pd.DataFrame(rows)
    output_dir = args.output_dir
    results_dir = output_dir / "resultados"
    figures_dir = output_dir / "figuras"
    results_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(results_dir / "simulacoes.csv", index=False)

    final_year = results[results["year"] == DEFAULT_YEARS]
    summary = final_year.groupby(["scenario", "scenario_label"], as_index=False).agg(
        urban_cells_mean=("urban_cells", "mean"),
        urban_cells_std=("urban_cells", "std"),
        urban_fraction_mean=("urban_fraction", "mean"),
        urban_fraction_std=("urban_fraction", "std"),
        cluster_count_mean=("cluster_count", "mean"),
        largest_cluster_fraction_mean=("largest_cluster_fraction", "mean"),
        box_dimension_mean=("box_dimension", "mean"),
        box_dimension_std=("box_dimension", "std"),
    )
    summary = summary.fillna(0)
    summary.to_csv(results_dir / "resumo.csv", index=False)
    generate_figures(results, snapshots_by_scenario, figures_dir)
    return results, summary


def main():
    args = parse_args()
    results, summary = run_experiments(args)
    print(f"Simulações concluídas: {len(results)} observações.")
    print(f"Resumo final salvo em: {args.output_dir / 'resultados' / 'resumo.csv'}")
    print(f"Gráficos salvos em: {args.output_dir / 'figuras'}")
    print(f"GIF comparativo salvo em: {args.output_dir / 'figuras' / 'evolucao_comparativa.gif'}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
