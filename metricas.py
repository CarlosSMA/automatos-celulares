"""Métricas espaciais e validações do autômato celular."""

import numpy
from scipy import ndimage


class MetricasEspaciais:
    """Calcula métricas usando escalas e conectividade compartilhadas."""

    def __init__(instancia, escalas=None, conectividade=4):
        """Configura as escalas do box-counting e a conectividade dos clusters."""
        instancia.escalas = (
            (1, 2, 4, 8, 16, 32, 64, 128) if escalas is None else tuple(escalas)
        )
        if not instancia.escalas or any(escala <= 0 for escala in instancia.escalas):
            raise ValueError("escalas deve conter inteiros positivos.")
        if conectividade not in (4, 8):
            raise ValueError("conectividade deve ser 4 ou 8.")
        instancia.conectividade = conectividade
        instancia.vizinhos = (
            numpy.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)
            if conectividade == 4
            else numpy.ones((3, 3), dtype=bool)
        )

    def calcular(instancia, mapa_urbano):
        """Calcula área urbanizada, clusters e dimensão fractal do mapa."""
        mapa_urbano = numpy.asarray(mapa_urbano, dtype=bool)
        if mapa_urbano.ndim != 2:
            raise ValueError("mapa_urbano deve ser uma matriz bidimensional.")

        celulas_urbanas = int(numpy.count_nonzero(mapa_urbano))
        rotulos_clusters, quantidade_clusters = ndimage.label(
            mapa_urbano, structure=instancia.vizinhos
        )
        if quantidade_clusters:
            tamanhos_clusters = numpy.bincount(
                rotulos_clusters.ravel()
            )[1:]
            fracao_maior_cluster = float(tamanhos_clusters.max() / celulas_urbanas)
        else:
            fracao_maior_cluster = 0.0

        return {
            "celulas_urbanas": celulas_urbanas,
            "fracao_urbana": float(mapa_urbano.mean()),
            "quantidade_clusters": int(quantidade_clusters),
            "fracao_maior_cluster": fracao_maior_cluster,
            "dimensao_box": instancia.dimensao_box_counting(mapa_urbano),
        }

    def dimensao_box_counting(instancia, mapa_binario):
        """Estima a dimensão fractal pela inclinação da curva box-counting."""
        mapa_binario = numpy.asarray(mapa_binario, dtype=bool)
        if mapa_binario.ndim != 2:
            raise ValueError("mapa_binario deve ser uma matriz bidimensional.")
        if not mapa_binario.any():
            return 0.0

        altura, largura = mapa_binario.shape
        escalas_validas = [
            escala
            for escala in instancia.escalas
            if escala <= max(altura, largura)
        ]
        contagens = []
        for escala in escalas_validas:
            altura_complementada = ((altura + escala - 1) // escala) * escala
            largura_complementada = ((largura + escala - 1) // escala) * escala
            complementado = numpy.zeros(
                (altura_complementada, largura_complementada), dtype=bool
            )
            complementado[:altura, :largura] = mapa_binario
            blocos = complementado.reshape(
                altura_complementada // escala,
                escala,
                largura_complementada // escala,
                escala,
            )
            contagens.append(numpy.count_nonzero(blocos.any(axis=(1, 3))))

        contagens = numpy.asarray(contagens)
        escalas_validas = numpy.asarray(escalas_validas)
        mascara_valida = contagens > 0
        if numpy.count_nonzero(mascara_valida) < 2:
            return 0.0
        inclinacao, _ = numpy.polyfit(
            numpy.log(1 / escalas_validas[mascara_valida]),
            numpy.log(contagens[mascara_valida]),
            1,
        )
        return float(numpy.clip(inclinacao, 0, 2))

    def aplicar_regra_90(instancia, estado):
        """Aplica uma etapa da Regra 90 com condições de contorno periódicas."""
        estado = numpy.asarray(estado, dtype=bool)
        if estado.ndim != 1:
            raise ValueError("estado deve ser unidimensional.")
        return numpy.roll(estado, 1) ^ numpy.roll(estado, -1)

    def validar(instancia):
        """Verifica resultados esperados para box-counting e Regra 90."""
        if not numpy.isclose(
            instancia.dimensao_box_counting(
                numpy.ones((32, 32), dtype=bool)
            ),
            2.0,
            atol=1e-10,
        ):
            raise AssertionError(
                "A validação de box-counting para uma área preenchida falhou."
            )

        estado_inicial = numpy.array([False, False, True, False, False])
        estado_esperado = numpy.array([False, True, False, True, False])
        if not numpy.array_equal(
            instancia.aplicar_regra_90(estado_inicial), estado_esperado
        ):
            raise AssertionError("A validação da Regra 90 falhou.")
