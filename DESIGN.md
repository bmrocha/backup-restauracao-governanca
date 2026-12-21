# Design das imagens

Referência pesquisada antes de desenhar: capas de repositório sênior no GitHub e editorial técnico, com o método do Simple Design System da Figma como base de token, escala tipográfica e espaçamento consistente. Método adaptado, nada copiado.

## Regra aplicada

Papel quente como fundo e uma folha clara para o relatório, que é o conteúdo real do projeto. Tipografia forte em serifada para o título e sans para o corpo, com mono só na linha de referência do relatório. Grade editorial com duas colunas na capa e seis blocos numerados na arquitetura, respiro largo e uma única cor de destaque, ferrugem, sempre com a mesma função: chamar atenção para a regra central e para quem não está protegido. Verde só para protegido e âmbar só para atenção.

Sem robô, sem cérebro, sem gradiente, sem pílula, sem badge, sem emoji e sem ícone genérico. A imagem mostra o relatório que o código gera a partir dos dados fictícios, não uma tela inventada.

## Conferência

As duas imagens foram abertas e conferidas no tamanho cheio e reduzidas para 390 px de largura. Na primeira versão, a última linha do relatório vazava da folha e foi corrigida apertando o espaçamento das linhas. Depois de aumentar a fonte para leitura no celular, o rodapé da capa passou por baixo da folha e foi encurtado. Título, resumo e situações continuam legíveis em 390 px. O detalhe de cada linha do relatório é texto de apoio e fica pequeno nessa largura, legível com zoom, o que é aceitável para uma capa de README, onde a imagem abre maior.

## Reprodução

`python3 assets/gerar-imagens.py` regera `assets/capa.png` (1600 por 900) e `assets/arquitetura.png` (1600 por 1000) com Pillow.
