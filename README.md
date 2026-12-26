# Crescimento urbano com autômato celular SLEUTH

Este projeto implementa em Python um autômato celular sintético inspirado nas regras de crescimento do SLEUTH. Ele compara como a atração rodoviária, a resistência do relevo e um cinturão verde de preservação podem afetar a expansão urbana, a fragmentação e a dimensão fractal por box-counting. O ambiente é uma grade quadrada sintética — não são carregados dados geográficos de uma cidade real.

## Execução

Instale as dependências e rode o entrypoint:

```bash
python -m pip install -r requirements.txt
python main.py
```

Sem argumentos, são executados cinco cenários (`baseline`, `roads`, `terrain`, `preservation` e `combined`), com três repetições por cenário, 20 passos anuais, grade 128×128 e semente 42. As simulações e os gráficos são reprodutíveis para a mesma configuração.

## Opções

```text
--semente INTEGER          Semente aleatória (padrão: 42); alias: --seed
--tamanho-grade INTEGER    Lado da grade quadrada (mínimo 32, padrão: 128); alias: --grid-size
--iteracoes INTEGER        Repetições por cenário (padrão: 3); alias: --iterations
--cenario NOME [...]       Um ou mais cenários; sem a opção, executa todos; alias: --scenario
--diretorio-saida CAMINHO  Diretório-base (padrão: diretório atual); alias: --output-dir
```

Exemplos:

```bash
python main.py --cenario baseline combined --iteracoes 5 --semente 7
python main.py --tamanho-grade 160 --diretorio-saida experimento-01
```

As opções antigas em inglês continuam aceitas como aliases. O modelo usa cenários documentados no código: `baseline` como base, `roads` com maior atração viária, `terrain` com maior resistência à declividade, `preservation` com cinturão verde e `combined` com os três efeitos. A implementação representa regras simplificadas de crescimento espontâneo, formação de novos centros, expansão de borda e expansão influenciada por estradas; não executa calibração estatística do SLEUTH original.

## Resultados

O programa valida box-counting e a Regra 90 antes das simulações. Ele grava:

- `resultados/simulacoes.csv`: métricas (`celulas_urbanas`, `fracao_urbana`, `quantidade_clusters`, `fracao_maior_cluster`, `dimensao_box`) por cenário, repetição e ano.
- `resultados/resumo.csv`: médias e desvios-padrão no último ano, com nomes de colunas em português.
- `figuras/evolucao_crescimento.png`: área, dimensão fractal e componentes conectados ao longo do tempo.
- `figuras/mapas_finais.png`: mapa final de uma repetição representativa por cenário.
- `figuras/estado_<cenario>_ano_<ano>.png`: imagens representativas nos anos 0, 5, 10, 15 e 20.
- `figuras/evolucao_comparativa.gif`: GIF comparando os cenários nos mesmos anos, com cada quadro exibido por 2 segundos.

As imagens de checkpoint e o GIF usam a primeira repetição de cada cenário; os CSVs incluem todas as repetições.

As métricas incluem células/área urbanizada, fração da área urbana pertencente ao maior componente, número de componentes conexos e estimativa da dimensão fractal. Os valores servem para comparar os cenários sintéticos, não como previsões para uma cidade real.
