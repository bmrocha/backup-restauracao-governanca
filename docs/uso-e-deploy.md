# Uso e deploy

## Rodar local

Requer Python 3.10 ou mais novo, sem instalar dependência.

```bash
PYTHONPATH=src python3 -m backup_governanca avaliar --referencia 2026-12-21
PYTHONPATH=src python3 -m backup_governanca alertas --formato json
PYTHONPATH=src python3 -m backup_governanca agenda
PYTHONPATH=src python3 -m backup_governanca relatorio --formato markdown --saida relatorio.md
PYTHONPATH=src python3 -m backup_governanca relatorio --formato html --saida relatorio.html
```

Sem `--entrada`, o arquivo lido é `examples/jobs-ficticios.json`. Sem `--referencia`, a data é a de hoje. Código de saída 0 é sucesso e 2 é erro de leitura ou validação.

## Instalar como comando

```bash
pip install .
backup-governanca avaliar --entrada /caminho/registros.json
```

## Usar com registros próprios

Copie `examples/jobs-ficticios.json` e troque os dados. Cada job precisa de `id`, `sistema`, `criticidade`, `rpo_horas` e `copias`. Os campos `ultimo_backup_ok`, `evidencia` e `ultimo_teste_restauracao` são o que a governança cobra: sem eles, o sistema aparece como não protegido, que é o comportamento esperado.

Guarde o arquivo real fora de repositório público. Ele mostra onde a empresa está frágil.

## Agendar a cobrança

Em uma rotina real, o passo natural é rodar `alertas --formato json` em um agendador e entregar a saída para o canal que a equipe já acompanha, com o relatório HTML publicado em página interna de acesso restrito. Esta demonstração gera o alerta e o relatório. O envio fica para a integração de cada ambiente, com as permissões dele.

## Regerar as imagens

```bash
python3 assets/gerar-imagens.py
```

Requer Pillow e as fontes Noto Sans e DejaVu Serif, comuns em Linux. A capa lê os dados fictícios e mostra o relatório que o próprio código produz na data de referência 2026-12-21.
