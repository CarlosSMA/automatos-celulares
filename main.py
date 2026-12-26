"""Ponto de entrada dos experimentos urbanos sintéticos."""

import argparse
from pathlib import Path

import pandas

from graficos import GeradorGraficos
from metricas import MetricasEspaciais
from modelo_sleuth import ModeloSleuth
from terreno import TerrenoSintetico


class ExperimentoSleuth:
    """Coordena parâmetros, cenários, simulações, métricas e arquivos gerados."""

    def __init__(instancia, argumentos):
        """Prepara os parâmetros compartilhados e os componentes do experimento."""
        instancia.argumentos = argumentos
        instancia.anos = 20
        instancia.intervalo_retrato = 5
        instancia.terreno = TerrenoSintetico(
            tamanho_grade=argumentos.tamanho_grade,
            semente=argumentos.semente,
        ).gerar()
        instancia.metricas = MetricasEspaciais()
        instancia.gerador_graficos = GeradorGraficos(
            cenarios=ModeloSleuth.CENARIOS,
            duracao_quadro=2000,
        )

    @staticmethod
    def ler_argumentos():
        """Define e interpreta as opções do terminal em português."""
        analisador = argparse.ArgumentParser(
            description=(
                "Simula crescimento urbano sintético com autômato celular "
                "inspirado no SLEUTH."
            )
        )
        analisador.add_argument(
            "--semente",
            "--seed",
            dest="semente",
            type=int,
            default=42,
            help="Semente aleatória (padrão: 42).",
        )
        analisador.add_argument(
            "--tamanho-grade",
            "--grid-size",
            dest="tamanho_grade",
            type=int,
            default=128,
            help="Lado da grade quadrada, mínimo 32 (padrão: 128).",
        )
        analisador.add_argument(
            "--iteracoes",
            "--iterations",
            dest="iteracoes",
            type=int,
            default=3,
            help="Repetições por cenário (padrão: 3).",
        )
        analisador.add_argument(
            "--cenario",
            "--scenario",
            dest="cenario",
            nargs="+",
            choices=tuple(ModeloSleuth.CENARIOS),
            default=None,
            help="Cenários a executar; sem esta opção, executa todos.",
        )
        analisador.add_argument(
            "--diretorio-saida",
            "--output-dir",
            dest="diretorio_saida",
            type=Path,
            default=Path("."),
            help="Diretório-base de saída (padrão: diretório atual).",
        )
        argumentos = analisador.parse_args()
        if argumentos.tamanho_grade < 32:
            analisador.error("--tamanho-grade deve ser pelo menos 32.")
        if argumentos.iteracoes < 1:
            analisador.error("--iteracoes deve ser pelo menos 1.")
        if argumentos.cenario and len(set(argumentos.cenario)) != len(
            argumentos.cenario
        ):
            analisador.error("--cenario não deve conter nomes repetidos.")
        return argumentos

    def executar(instancia):
        """Valida as métricas, roda os cenários e persiste dados e figuras."""
        instancia.metricas.validar()
        resultados, instantaneos = instancia._executar_simulacoes()
        diretorio_resultados = instancia.argumentos.diretorio_saida / "resultados"
        diretorio_figuras = instancia.argumentos.diretorio_saida / "figuras"
        diretorio_resultados.mkdir(parents=True, exist_ok=True)
        resultados.to_csv(
            diretorio_resultados / "simulacoes.csv", index=False
        )
        resumo = instancia._criar_resumo(resultados)
        resumo.to_csv(diretorio_resultados / "resumo.csv", index=False)
        instancia.gerador_graficos.gerar(
            resultados,
            instantaneos,
            diretorio_figuras,
        )

        print(f"Simulações concluídas: {len(resultados)} observações.")
        print(f"Resumo salvo em: {diretorio_resultados / 'resumo.csv'}")
        print(f"Figuras salvas em: {diretorio_figuras}")
        print(
            "GIF comparativo salvo em: "
            f"{diretorio_figuras / 'evolucao_comparativa.gif'}"
        )
        print(resumo.to_string(index=False))

    def _executar_simulacoes(instancia):
        """Executa repetições por cenário e coleta métricas e mapas de checkpoint."""
        cenarios = instancia.argumentos.cenario or list(ModeloSleuth.CENARIOS)
        anos_retrato = list(
            range(0, instancia.anos + 1, instancia.intervalo_retrato)
        )
        if anos_retrato[-1] != instancia.anos:
            anos_retrato.append(instancia.anos)
        linhas = []
        instantaneos = {}

        for nome_cenario in cenarios:
            for repeticao in range(instancia.argumentos.iteracoes):
                modelo = ModeloSleuth(
                    terreno=instancia.terreno,
                    cenario=nome_cenario,
                    semente=instancia.argumentos.semente + repeticao,
                )
                historico = modelo.simular(anos=instancia.anos)
                if repeticao == 0:
                    instantaneos[nome_cenario] = {
                        ano: historico[ano] for ano in anos_retrato
                    }
                for ano, mapa_urbano in enumerate(historico):
                    linhas.append(
                        {
                            "cenario": nome_cenario,
                            "rotulo_cenario": modelo.cenario["rotulo"],
                            "repeticao": repeticao + 1,
                            "ano": ano,
                            **instancia.metricas.calcular(mapa_urbano),
                        }
                    )
        return pandas.DataFrame(linhas), instantaneos

    def _criar_resumo(instancia, resultados):
        """Agrega médias e desvios-padrão das métricas no último ano."""
        resultados_finais = resultados[
            resultados["ano"] == instancia.anos
        ]
        resumo = resultados_finais.groupby(
            ["cenario", "rotulo_cenario"], as_index=False
        ).agg(
            media_celulas_urbanas=("celulas_urbanas", "mean"),
            desvio_celulas_urbanas=("celulas_urbanas", "std"),
            media_fracao_urbana=("fracao_urbana", "mean"),
            desvio_fracao_urbana=("fracao_urbana", "std"),
            media_quantidade_clusters=("quantidade_clusters", "mean"),
            media_fracao_maior_cluster=("fracao_maior_cluster", "mean"),
            media_dimensao_box=("dimensao_box", "mean"),
            desvio_dimensao_box=("dimensao_box", "std"),
        )
        return resumo.fillna(0)


if __name__ == "__main__":
    ExperimentoSleuth(ExperimentoSleuth.ler_argumentos()).executar()
