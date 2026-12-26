"""Geração de paisagens sintéticas para os experimentos urbanos."""

import numpy


class TerrenoSintetico:
    """Armazena os parâmetros e gera os mapas da paisagem sintética."""

    def __init__(instancia, tamanho_grade=128, semente=42):
        """Guarda o tamanho da grade e a semente usados na geração."""
        if tamanho_grade < 32:
            raise ValueError("tamanho_grade deve ser pelo menos 32.")
        instancia.tamanho_grade = tamanho_grade
        instancia.semente = semente

    def gerar(instancia):
        """Cria relevo, declividade, rodovias, cinturão verde e núcleo urbano."""
        tamanho = instancia.tamanho_grade
        gerador = numpy.random.default_rng(instancia.semente)
        coordenada_y, coordenada_x = numpy.mgrid[0:tamanho, 0:tamanho]
        centro = (tamanho - 1) / 2
        raio_normalizado = numpy.sqrt(
            (coordenada_x - centro) ** 2 + (coordenada_y - centro) ** 2
        ) / tamanho

        elevacao = (
            0.55 * numpy.sin(coordenada_x / tamanho * 2 * numpy.pi)
            + 0.35 * numpy.cos(coordenada_y / tamanho * 2 * numpy.pi)
            + 0.5
            * numpy.exp(
                -(
                    (coordenada_x - 0.72 * tamanho) ** 2
                    + (coordenada_y - 0.28 * tamanho) ** 2
                )
                / (0.18 * tamanho) ** 2
            )
            + gerador.normal(0, 0.035, size=(tamanho, tamanho))
        )
        elevacao = (elevacao - elevacao.min()) / (elevacao.max() - elevacao.min())
        gradiente_y, gradiente_x = numpy.gradient(elevacao)
        declividade = numpy.hypot(gradiente_x, gradiente_y)
        declividade = numpy.clip(
            declividade / max(float(numpy.quantile(declividade, 0.98)), 1e-12),
            0,
            1,
        )

        largura_rodovia = max(1, round(tamanho * 0.006))
        rodovias = (
            numpy.abs(coordenada_y - round(0.72 * (tamanho - 1))) <= largura_rodovia
        ) | (
            numpy.abs(coordenada_x - round(0.54 * (tamanho - 1))) <= largura_rodovia
        ) | (numpy.abs(coordenada_x - coordenada_y) <= largura_rodovia)

        raio_inicial = max(2, round(tamanho * 0.025))
        urbano_inicial = (
            (coordenada_x - centro) ** 2 + (coordenada_y - centro) ** 2
            <= raio_inicial**2
        )
        cinturao_verde = (raio_normalizado >= 0.19) & (raio_normalizado <= 0.23)

        return {
            "elevacao": elevacao,
            "declividade": declividade,
            "rodovias": rodovias,
            "cinturao_verde": cinturao_verde,
            "urbano_inicial": urbano_inicial,
        }
