"""Relatório Markdown e HTML simples, com escape de todo texto externo."""
from __future__ import annotations

import html

ROTULOS = {"protegido": "Protegido", "atencao": "Atenção",
           "critico": "Crítico", "nao_protegido": "Não protegido"}


def relatorio_markdown(avaliacao, alertas):
    r = avaliacao["resumo"]
    linhas = [
        "# Relatório de backup e restauração testada",
        "",
        f"Data de referência: {avaliacao['referencia']}",
        "",
        f"> {avaliacao['regra_central']}",
        "",
        "Dados de demonstração. Nenhum sistema real é descrito neste relatório.",
        "",
        "## Resumo",
        "",
        f"Total de jobs: {avaliacao['total']}. Protegidos: {r['protegido']}. "
        f"Atenção: {r['atencao']}. Críticos: {r['critico']}. "
        f"Não protegidos: {r['nao_protegido']}.",
        "",
        "## Jobs",
        "",
        "| Sistema | Criticidade | Situação | Último teste | Próximo teste até | Motivos |",
        "|---|---|---|---|---|---|",
    ]
    for j in avaliacao["jobs"]:
        motivos = "; ".join(j["motivos"]) or "nenhum"
        linhas.append(
            f"| {j['sistema']} | {j['criticidade']} | {ROTULOS[j['situacao']]} | "
            f"{j['ultimo_teste_restauracao'] or 'nunca'} | {j['proximo_teste_ate']} | {motivos} |")
    linhas += ["", "## Alertas", ""]
    linhas += [f"- {a['mensagem']} Próxima ação: {a['proxima_acao']}."
               for a in alertas] or ["Nenhum alerta."]
    return "\n".join(linhas) + "\n"


def relatorio_html(avaliacao, alertas):
    r = avaliacao["resumo"]
    linhas = "".join(
        "<tr>"
        f"<td>{html.escape(j['sistema'])}</td><td>{html.escape(j['criticidade'])}</td>"
        f"<td>{ROTULOS[j['situacao']]}</td>"
        f"<td>{html.escape(j['ultimo_teste_restauracao'] or 'nunca')}</td>"
        f"<td>{html.escape(j['proximo_teste_ate'])}</td>"
        f"<td>{html.escape('; '.join(j['motivos']) or 'nenhum')}</td></tr>"
        for j in avaliacao["jobs"])
    itens = "".join(f"<li>{html.escape(a['mensagem'])}</li>" for a in alertas)
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Backup e restauração testada</title>
<style>
body{{font-family:Georgia,serif;background:#f4efe6;color:#1a2332;margin:0;padding:32px 20px}}
main{{max-width:960px;margin:auto}} table{{width:100%;border-collapse:collapse;background:#fffdf8}}
th,td{{text-align:left;padding:10px;border-bottom:1px solid #d8cfbc;font-size:15px}}
.regra{{border-left:4px solid #b84a2b;padding:8px 16px;font-size:19px}}
@media(max-width:640px){{th,td{{font-size:13px;padding:7px}}}}
</style></head><body><main>
<h1>Backup e restauração testada</h1>
<p>Data de referência: {html.escape(avaliacao['referencia'])}. Dados de demonstração.</p>
<p class="regra">{html.escape(avaliacao['regra_central'])}</p>
<p>Total: {avaliacao['total']}. Protegidos: {r['protegido']}. Atenção: {r['atencao']}.
Críticos: {r['critico']}. Não protegidos: {r['nao_protegido']}.</p>
<table><thead><tr><th>Sistema</th><th>Criticidade</th><th>Situação</th>
<th>Último teste</th><th>Próximo até</th><th>Motivos</th></tr></thead>
<tbody>{linhas}</tbody></table>
<h2>Alertas</h2><ul>{itens or '<li>Nenhum alerta.</li>'}</ul>
</main></body></html>
"""
