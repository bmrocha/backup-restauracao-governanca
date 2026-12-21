"""CLI: avaliar, alertas, agenda e relatorio. Somente biblioteca padrão."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .core import agenda_restauracao, avaliar_jobs, carregar_jobs, gerar_alertas
from .relatorio import relatorio_html, relatorio_markdown


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="backup-governanca",
        description="Backup sem restauração testada não conta como protegido.")
    parser.add_argument("comando", choices=["avaliar", "alertas", "agenda", "relatorio"])
    parser.add_argument("--entrada", default="examples/jobs-ficticios.json")
    parser.add_argument("--referencia", help="Data AAAA-MM-DD (padrão: hoje)")
    parser.add_argument("--formato", choices=["texto", "json", "markdown", "html"],
                        default="texto")
    parser.add_argument("--saida", help="Arquivo de saída (padrão: tela)")
    args = parser.parse_args(argv)
    try:
        referencia = date.fromisoformat(args.referencia) if args.referencia else date.today()
        avaliacao = avaliar_jobs(carregar_jobs(args.entrada), referencia)
        alertas = gerar_alertas(avaliacao)
        if args.comando == "relatorio":
            conteudo = (relatorio_html(avaliacao, alertas) if args.formato == "html"
                        else relatorio_markdown(avaliacao, alertas))
        elif args.comando == "alertas":
            conteudo = (json.dumps(alertas, ensure_ascii=False, indent=2)
                        if args.formato == "json"
                        else "\n".join(a["mensagem"] for a in alertas) or "Nenhum alerta.")
        elif args.comando == "agenda":
            agenda = agenda_restauracao(avaliacao)
            conteudo = (json.dumps(agenda, ensure_ascii=False, indent=2)
                        if args.formato == "json" else "\n".join(
                            f"{i['proximo_teste_ate']}  {i['sistema']}"
                            f"  (último teste: {i['ultimo_teste'] or 'nunca'})"
                            for i in agenda))
        else:
            conteudo = (json.dumps(avaliacao, ensure_ascii=False, indent=2)
                        if args.formato == "json" else "\n".join(
                            [avaliacao["regra_central"], ""]
                            + [f"{j['situacao']:<14} {j['sistema']}"
                               + (f" — {'; '.join(j['motivos'])}" if j["motivos"] else "")
                               for j in avaliacao["jobs"]]))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    if args.saida:
        Path(args.saida).write_text(conteudo + "\n", encoding="utf-8")
        print(f"Escrito em {args.saida}")
    else:
        print(conteudo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
