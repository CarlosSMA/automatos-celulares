# Registro de ideias dos prompts utilizados

Este arquivo resume as ideias e solicitações que orientaram a criação e a evolução do projeto. Os itens são paráfrases do histórico da conversa, não transcrições integrais dos prompts.

1. **Planejar o sistema:** desenvolver um autômato celular inspirado no SLEUTH para simular crescimento urbano em Python, com dependências declaradas, `main.py` como entrada, documentação e parâmetros padrão configuráveis por flags.
2. **Definir o escopo experimental:** usar a especificação existente no `AGENTS.md`: grade sintética 128×128, cenários de atração rodoviária, resistência do relevo e cinturão verde, e métricas de área urbanizada, fragmentação e dimensão fractal. Permitir configurar semente, tamanho da grade, repetições, cenários e diretório de saída.
3. **Explicar o modelo implementado:** descrever as variáveis, os parâmetros, as regras de crescimento e as diferenças entre os cenários `baseline` e `combined`, incluindo as limitações da simulação sintética.
4. **Registrar a reprodutibilidade:** esclarecer se execuções com a mesma semente e configuração reproduzem resultados e se os arquivos existentes são sobrescritos.
5. **Visualizar a evolução:** salvar mapas de estado em intervalos de cinco anos e montar um GIF comparativo, com cada quadro visível por dois segundos.
6. **Refatorar a organização do código:** usar nomes de funções e variáveis em português, organizar cada módulo em classes com parâmetros compartilhados nos construtores quando apropriado e documentar cada método.

O modelo resultante é uma implementação simplificada e sintética, não uma calibração do SLEUTH original nem uma previsão para uma cidade real.
