"""Regras simplificadas de crescimento urbano inspiradas no SLEUTH."""

import numpy
from scipy import ndimage


class ModeloSleuth:
    """Executa regras de crescimento com parâmetros compartilhados por instância."""

    CENARIOS = {
        "baseline": {
            "rotulo": "Base",
            "atracao_rodoviaria": 0.15,
            "resistencia_relevo": 0.0,
            "cinturao_verde": False,
        },
        "roads": {
            "rotulo": "Atração viária",
            "atracao_rodoviaria": 0.90,
            "resistencia_relevo": 0.0,
            "cinturao_verde": False,
        },
        "terrain": {
            "rotulo": "Resistência do relevo",
            "atracao_rodoviaria": 0.15,
            "resistencia_relevo": 0.85,
            "cinturao_verde": False,
        },
        "preservation": {
            "rotulo": "Cinturão verde",
            "atracao_rodoviaria": 0.15,
            "resistencia_relevo": 0.0,
            "cinturao_verde": True,
        },
        "combined": {
            "rotulo": "Efeitos combinados",
            "atracao_rodoviaria": 0.75,
            "resistencia_relevo": 0.65,
            "cinturao_verde": True,
        },
    }

    def __init__(
        instancia,
        terreno,
        cenario,
        semente=42,
        difusao=25,
        propagacao=35,
        expansao=45,
    ):
        """Guarda paisagem, cenário, semente e coeficientes de crescimento."""
        if cenario not in instancia.CENARIOS:
            raise ValueError(f"Cenário desconhecido: {cenario}")
        instancia.terreno = terreno
        instancia.cenario = instancia.CENARIOS[cenario]
        instancia.semente = semente
        instancia.difusao = difusao
        instancia.propagacao = propagacao
        instancia.expansao = expansao
        instancia.vizinhos = ((-1, 0), (1, 0), (0, -1), (0, 1))
        instancia.conectividade = numpy.array(
            [[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool
        )

    def simular(instancia, anos=20):
        """Gera o mapa urbano do ano inicial até o último passo simulado."""
        if anos < 1:
            raise ValueError("anos deve ser pelo menos 1.")
        gerador = numpy.random.default_rng(instancia.semente)
        urbano = instancia.terreno["urbano_inicial"].copy()
        historico = [urbano.copy()]

        for _ in range(anos):
            tentativas_difusao = max(1, round(instancia.difusao / 25))
            for _ in range(tentativas_difusao):
                centro = instancia._adicionar_celula_aleatoria(urbano, gerador)
                if centro is not None and gerador.random() < instancia.propagacao / 100:
                    coordenada_y, coordenada_x = centro
                    vizinhos = [
                        (coordenada_y + deslocamento_y, coordenada_x + deslocamento_x)
                        for deslocamento_y, deslocamento_x in instancia.vizinhos
                        if 0
                        <= coordenada_y + deslocamento_y
                        < urbano.shape[0]
                        and 0
                        <= coordenada_x + deslocamento_x
                        < urbano.shape[1]
                    ]
                    gerador.shuffle(vizinhos)
                    for vizinho_y, vizinho_x in vizinhos:
                        if instancia._pode_crescer(
                            vizinho_y, vizinho_x, urbano, gerador
                        ):
                            urbano[vizinho_y, vizinho_x] = True
                            break

            instancia._expandir_borda(urbano, gerador)
            instancia._expandir_estradas(urbano, gerador)
            historico.append(urbano.copy())

        return historico

    def _pode_crescer(instancia, coordenada_y, coordenada_x, urbano, gerador):
        """Avalia se uma célula pode urbanizar considerando restrições do cenário."""
        if urbano[coordenada_y, coordenada_x] or (
            instancia.cenario["cinturao_verde"]
            and instancia.terreno["cinturao_verde"][coordenada_y, coordenada_x]
        ):
            return False
        resistencia = (
            instancia.cenario["resistencia_relevo"]
            * instancia.terreno["declividade"][coordenada_y, coordenada_x]
        )
        return gerador.random() < 1 - resistencia

    def _adicionar_celula_aleatoria(instancia, urbano, gerador):
        """Escolhe e urbaniza uma célula não ocupada que passe pelas restrições."""
        disponiveis = ~urbano
        if instancia.cenario["cinturao_verde"]:
            disponiveis &= ~instancia.terreno["cinturao_verde"]
        candidatas = numpy.argwhere(disponiveis)
        if not len(candidatas):
            return None

        for indice in gerador.permutation(len(candidatas)):
            coordenada_y, coordenada_x = candidatas[indice]
            if instancia._pode_crescer(
                coordenada_y, coordenada_x, urbano, gerador
            ):
                urbano[coordenada_y, coordenada_x] = True
                return int(coordenada_y), int(coordenada_x)
        return None

    def _expandir_borda(instancia, urbano, gerador):
        """Tenta ocupar células livres na vizinhança do tecido urbano atual."""
        fronteira = (
            ndimage.binary_dilation(urbano, structure=instancia.conectividade)
            & ~urbano
        )
        candidatas = numpy.argwhere(fronteira)
        gerador.shuffle(candidatas)

        for coordenada_y, coordenada_x in candidatas:
            if (
                gerador.random() < instancia.expansao / 100
                and instancia._pode_crescer(
                    coordenada_y, coordenada_x, urbano, gerador
                )
            ):
                urbano[coordenada_y, coordenada_x] = True

    def _expandir_estradas(instancia, urbano, gerador):
        """Estimula crescimento da borda urbana próxima às rodovias sintéticas."""
        atracao = instancia.cenario["atracao_rodoviaria"]
        if atracao <= 0:
            return

        fronteira_urbana = (
            ndimage.binary_dilation(urbano, structure=instancia.conectividade)
            & ~urbano
        )
        zona_rodoviaria = ndimage.binary_dilation(
            instancia.terreno["rodovias"], iterations=2
        )
        candidatas = numpy.argwhere(fronteira_urbana & zona_rodoviaria)
        if not len(candidatas):
            return

        tentativas = max(1, round(atracao * 3))
        for indice in gerador.permutation(len(candidatas))[:tentativas]:
            coordenada_y, coordenada_x = candidatas[indice]
            if gerador.random() < atracao and instancia._pode_crescer(
                coordenada_y, coordenada_x, urbano, gerador
            ):
                urbano[coordenada_y, coordenada_x] = True
