"""Geração de gráficos, imagens de checkpoints e animações."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot
from matplotlib.animation import FuncAnimation, PillowWriter


class GeradorGraficos:
    """Mantém cenários e parâmetros visuais compartilhados entre os gráficos."""

    def __init__(
        instancia,
        cenarios,
        duracao_quadro=2000,
        resolucao=300,
    ):
        """Guarda os cenários e parâmetros visuais compartilhados."""
        instancia.cenarios = cenarios
        if duracao_quadro <= 0:
            raise ValueError("duracao_quadro deve ser maior que zero.")
        instancia.duracao_quadro = duracao_quadro
        instancia.resolucao = resolucao

    def gerar(instancia, resultados, instantaneos, diretorio_saida):
        """Salva séries temporais, mapas de checkpoints, mapa final e GIF."""
        diretorio_saida = Path(diretorio_saida)
        diretorio_saida.mkdir(parents=True, exist_ok=True)
        resultados_agrupados = (
            resultados.groupby(["cenario", "ano"], as_index=False)
            .agg(
                fracao_urbana=("fracao_urbana", "mean"),
                dimensao_box=("dimensao_box", "mean"),
                quantidade_clusters=("quantidade_clusters", "mean"),
            )
        )
        instancia._gerar_grafico_series(resultados_agrupados, diretorio_saida)
        anos_retrato = sorted(next(iter(instantaneos.values())))
        instancia._gerar_imagens_checkpoint(
            instantaneos, anos_retrato, diretorio_saida
        )
        instancia._gerar_mapa_final(instantaneos, diretorio_saida)
        instancia._gerar_gif(instantaneos, anos_retrato, diretorio_saida)

    def _gerar_grafico_series(instancia, resultados_agrupados, diretorio_saida):
        """Desenha e salva a evolução das métricas médias ao longo dos anos."""
        figura, eixos = matplotlib.pyplot.subplots(1, 3, figsize=(15, 4.5))
        metricas = (
            ("fracao_urbana", "Área urbanizada (fração)"),
            ("dimensao_box", "Dimensão fractal"),
            ("quantidade_clusters", "Número de componentes"),
        )
        for eixo, (coluna, titulo) in zip(eixos, metricas):
            for cenario, serie in resultados_agrupados.groupby("cenario"):
                eixo.plot(serie["ano"], serie[coluna], label=cenario)
            eixo.set_title(titulo)
            eixo.set_xlabel("Ano")
            eixo.grid(alpha=0.25)
        eixos[0].set_ylabel("Média entre repetições")
        eixos[-1].legend(fontsize=8)
        figura.tight_layout()
        figura.savefig(
            diretorio_saida / "evolucao_crescimento.png",
            dpi=instancia.resolucao,
        )
        matplotlib.pyplot.close(figura)

    def _gerar_imagens_checkpoint(
        instancia, instantaneos, anos_retrato, diretorio_saida
    ):
        """Salva uma imagem de estado urbano por cenário e ano selecionado."""
        for cenario, mapas_anuais in instantaneos.items():
            for ano in anos_retrato:
                figura, eixo = matplotlib.pyplot.subplots(figsize=(5, 5))
                eixo.imshow(
                    mapas_anuais[ano],
                    cmap="Greys",
                    interpolation="nearest",
                    vmin=0,
                    vmax=1,
                )
                eixo.set_title(
                    f"{instancia.cenarios[cenario]['rotulo']} - ano {ano}"
                )
                eixo.set_axis_off()
                figura.tight_layout()
                figura.savefig(
                    diretorio_saida / f"estado_{cenario}_ano_{ano:02d}.png",
                    dpi=200,
                )
                matplotlib.pyplot.close(figura)

    def _gerar_mapa_final(instancia, instantaneos, diretorio_saida):
        """Compara em uma figura os mapas finais representativos dos cenários."""
        mapas_finais = {
            cenario: mapas_anuais[max(mapas_anuais)]
            for cenario, mapas_anuais in instantaneos.items()
        }
        figura, eixos = matplotlib.pyplot.subplots(
            1,
            len(mapas_finais),
            figsize=(3.5 * len(mapas_finais), 4),
        )
        if len(mapas_finais) == 1:
            eixos = [eixos]
        for eixo, (cenario, mapa) in zip(eixos, mapas_finais.items()):
            eixo.imshow(
                mapa, cmap="Greys", interpolation="nearest", vmin=0, vmax=1
            )
            eixo.set_title(instancia.cenarios[cenario]["rotulo"])
            eixo.set_axis_off()
        figura.tight_layout()
        figura.savefig(
            diretorio_saida / "mapas_finais.png",
            dpi=instancia.resolucao,
        )
        matplotlib.pyplot.close(figura)

    def _gerar_gif(instancia, instantaneos, anos_retrato, diretorio_saida):
        """Monta o GIF comparativo com duração legível por quadro."""
        figura, eixos = matplotlib.pyplot.subplots(
            1,
            len(instantaneos),
            figsize=(3.5 * len(instantaneos), 4),
        )
        if len(instantaneos) == 1:
            eixos = [eixos]
        animacao = FuncAnimation(
            figura,
            instancia._atualizar_quadro,
            frames=anos_retrato,
            fargs=(eixos, instantaneos),
            interval=instancia.duracao_quadro,
            repeat=True,
        )
        animacao.save(
            diretorio_saida / "evolucao_comparativa.gif",
            writer=PillowWriter(fps=1000 / instancia.duracao_quadro),
            dpi=100,
        )
        matplotlib.pyplot.close(figura)

    def _atualizar_quadro(instancia, ano, eixos, instantaneos):
        """Atualiza os painéis do GIF para o ano exibido."""
        for eixo, (cenario, mapas_anuais) in zip(
            eixos, instantaneos.items()
        ):
            eixo.clear()
            eixo.imshow(
                mapas_anuais[ano],
                cmap="Greys",
                interpolation="nearest",
                vmin=0,
                vmax=1,
            )
            eixo.set_title(instancia.cenarios[cenario]["rotulo"])
            eixo.set_axis_off()
        eixos[0].figure.suptitle(f"Evolução urbana - ano {ano}")
        return eixos
