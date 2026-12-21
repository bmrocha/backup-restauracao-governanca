# Arquitetura

![Arquitetura](../assets/arquitetura.png)

O fluxo tem seis passos. O registro entra em JSON. A avaliação aplica a política 3-2-1 simplificada, confere a evidência e compara a idade do backup com o RPO. A regra central decide se o sistema pode ser chamado de protegido. Depois vêm a classificação de risco com motivos, a agenda de testes com alertas e o relatório em Markdown ou HTML.

## Módulos

`core.py` concentra as regras: carregamento e validação do arquivo, verificação de evidência, política 3-2-1, avaliação por job, resumo, alertas e agenda. Não importa nada fora da biblioteca padrão e não conhece formato de saída, o que deixa a regra central testável isolada.

`relatorio.py` transforma a avaliação em Markdown e HTML simples. Todo texto vindo do arquivo de entrada passa por escape no HTML.

`cli.py` é a porta de entrada: comandos `avaliar`, `alertas`, `agenda` e `relatorio`, com `--entrada`, `--referencia`, `--formato` e `--saida`. Erro de leitura ou validação retorna código 2 com mensagem curta.

## Decisões

Data de referência explícita. Toda avaliação recebe a data contra a qual atrasos são medidos. Isso torna o resultado reproduzível e o teste determinístico, e permite reavaliar um registro antigo como ele estava em um dia específico.

Motivo sempre escrito. Nenhuma classificação sai sem a lista de motivos em português claro. Relatório de governança que só mostra cor não ajuda ninguém a corrigir.

Sem dependência externa. Governança de backup costuma rodar em servidor restrito. Biblioteca padrão basta para ler JSON, aplicar regra e gerar relatório, então o projeto roda em qualquer Python 3.10 ou mais novo.

## Evolução natural

Coletar o registro direto da ferramenta de backup em vez de arquivo manual, recalcular o checksum do artefato, registrar hora para RPO curto, exigir cópia imutável ou offline na política e enviar o alerta para o canal que a equipe já usa. Cada passo desses pede acesso e permissão reais, por isso ficaram fora desta demonstração.
