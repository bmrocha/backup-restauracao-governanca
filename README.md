![Capa: Backup sem restauração testada não é proteção](assets/capa.png)

# Backup e restauração testada com governança

Projeto de portfólio de **Bruno Martins Rocha**, construído em dezembro de 2026. É uma demonstração honesta: nenhum cliente, sistema ou resultado real é descrito aqui, e todos os dados de exemplo são fictícios e estão marcados como fictícios.

A ideia é simples e vem da prática de infraestrutura. Job de backup que termina com sucesso não prova nada se ninguém nunca restaurou. Este projeto avalia registros de jobs de backup contra uma política 3-2-1 simplificada, confere a evidência declarada, cobra a agenda de testes de restauração e classifica cada sistema em protegido, atenção, crítico ou não protegido.

> Regra central: backup sem restauração testada, aprovada e dentro do prazo não conta como protegido.

## English summary

Portfolio project built in December 2026. It evaluates backup job records against a simplified 3-2-1 policy, checks declared evidence (checksum, size, encryption), enforces a restore-test schedule by criticality, and classifies each system as protected, attention, critical or not protected. Central rule: a backup without an approved, evidenced and in-date restore test does not count as protected. All sample data is fictional. Standard library only.

## O que ele faz

O registro de cada job traz sistema, criticidade, RPO em horas, cópias com mídia e localização, evidência do último backup e o último teste de restauração. A avaliação confere três cópias, dois tipos de mídia e uma cópia fora do local. Depois confere checksum SHA-256, tamanho do artefato e criptografia declarada, compara a idade do último backup com o RPO e verifica se o teste de restauração foi aprovado, tem evidência e está dentro da janela da criticidade: 30 dias para crítica, 60 para alta, 90 para média e 180 para baixa.

Quem falha na regra central cai direto para não protegido, mesmo com o backup em dia. Quem passa no teste mas falha em outra regra fica em atenção ou crítico, conforme a criticidade. Cada resultado sai com os motivos escritos, a data limite do próximo teste e o atraso em dias. Alertas saem em texto ou JSON, prontos para colar em e-mail ou chat, e o relatório sai em Markdown ou HTML simples.

## Demonstração — projeto funcionando

Execução real da CLI sobre os jobs fictícios: 3 não protegidos, 1 em atenção e 1 protegido, cada um com o motivo. Backup sem restauração testada não conta como protegido.

![Projeto funcionando: classificação protegido e não protegido](assets/funcionando.png)

## Arquitetura

![Arquitetura: do registro do job ao alerta](assets/arquitetura.png)

O núcleo em `src/backup_governanca/core.py` concentra as regras e não conhece formato de saída. O módulo `relatorio.py` gera Markdown e HTML com escape de todo texto vindo do arquivo de entrada. A CLI em `cli.py` expõe quatro comandos: `avaliar`, `alertas`, `agenda` e `relatorio`. Só biblioteca padrão do Python, sem dependência externa para rodar. Pillow é usado apenas pelo script que gera as imagens deste repositório.

Detalhes em [docs/arquitetura.md](docs/arquitetura.md) e a política completa em [docs/politica-backup.md](docs/politica-backup.md).

## Como rodar

Requer Python 3.10 ou mais novo. Sem instalar nada:

```bash
PYTHONPATH=src python3 -m backup_governanca avaliar --referencia 2026-12-21
PYTHONPATH=src python3 -m backup_governanca alertas --referencia 2026-12-21 --formato json
PYTHONPATH=src python3 -m backup_governanca agenda --referencia 2026-12-21
PYTHONPATH=src python3 -m backup_governanca relatorio --referencia 2026-12-21 --formato html --saida relatorio.html
```

Sem `--referencia`, a data usada é a de hoje. Sem `--entrada`, o arquivo é `examples/jobs-ficticios.json`. Para usar registros próprios, copie o formato do exemplo e aponte `--entrada` para o seu arquivo.

Testes:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

São 23 testes cobrindo a regra central, a política 3-2-1, a evidência, o atraso contra o RPO, a agenda, os alertas, o escape de HTML e a CLI.

## Estrutura

```text
backup-restauracao-governanca/
  assets/          capa, arquitetura e o script que gera as imagens
  docs/            arquitetura, política, segurança e uso
  examples/        jobs fictícios de demonstração
  src/backup_governanca/
    core.py        regras de governança e classificação de risco
    relatorio.py   relatório Markdown e HTML
    cli.py         comandos avaliar, alertas, agenda e relatorio
  tests/           testes automatizados
  DESIGN.md        regra visual das imagens
  POST-LINKEDIN-RASCUNHO.md
```

## Segurança e LGPD

O projeto não executa backup nem restauração, não acessa rede e não guarda senha, chave ou dado pessoal. Ele lê um arquivo JSON local, valida campos obrigatórios, rejeita id duplicado e arquivo acima de 5 MB, e escapa todo texto externo no relatório HTML. Em uso real, o arquivo de registros pode revelar nomes de sistemas e janelas de fragilidade, então deve ficar fora de repositório público e com acesso restrito. Backup que contém dado pessoal continua sujeito à LGPD: finalidade, retenção, criptografia, controle de acesso e descarte precisam estar definidos na política da organização. Este projeto ajuda a cobrar a evidência, não substitui essa política. Mais em [docs/seguranca-lgpd.md](docs/seguranca-lgpd.md).

## Limitações honestas desta demonstração

Isto é um projeto de portfólio construído agora, em dezembro de 2026, com dados fictícios. Não foi usado em produção, não tem cliente e não mede resultado de empresa nenhuma. A evidência é conferida no formato declarado: o código valida que o checksum tem cara de SHA-256, mas não abre o artefato de backup para recalcular o hash. A política 3-2-1 aqui é simplificada e não cobre imutabilidade obrigatória, cópia offline, retenção, RTO nem teste de restauração em ambiente isolado, embora o registro já guarde a marca de cópia imutável. A idade do backup é calculada em dias inteiros, então RPO menor que 24 horas pede registro com hora em uma evolução natural do formato. Alertas são gerados em texto e JSON; enviar para e-mail, chat ou sistema de chamados fica para a integração de quem adotar.

## Licença

MIT. Veja [LICENSE](LICENSE).
