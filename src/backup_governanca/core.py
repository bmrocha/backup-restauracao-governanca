"""Regras de governança de backup.

Regra central: backup sem restauração testada, aprovada e dentro do prazo
não conta como protegido, mesmo que o job tenha terminado com sucesso.

Este módulo não executa backup nem restauração. Ele avalia registros
(fornecidos em JSON) contra uma política 3-2-1 simplificada, confere a
evidência declarada e classifica risco e atraso.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

MAX_ARQUIVO_BYTES = 5 * 1024 * 1024
_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
CRITICIDADES = {"critica", "alta", "media", "baixa"}
# Janela máxima (dias) entre testes de restauração aprovados, por criticidade.
JANELA_RESTAURACAO_DIAS = {"critica": 30, "alta": 60, "media": 90, "baixa": 180}


def _data(valor, campo):
    if valor is None:
        return None
    try:
        return datetime.fromisoformat(str(valor).replace("Z", "+00:00")).date()
    except ValueError as exc:
        raise ValueError(f"Data inválida em {campo}: {valor!r}") from exc


def carregar_jobs(caminho):
    """Lê e valida o arquivo JSON de jobs. Retorna lista de dicts."""
    p = Path(caminho)
    if p.stat().st_size > MAX_ARQUIVO_BYTES:
        raise ValueError("Arquivo maior que o limite de 5 MB.")
    dados = json.loads(p.read_text(encoding="utf-8"))
    jobs = dados.get("jobs") if isinstance(dados, dict) else dados
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("Esperada lista não vazia em 'jobs'.")
    vistos = set()
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError("Cada job deve ser um objeto JSON.")
        for campo in ("id", "sistema", "criticidade", "rpo_horas", "copias"):
            if campo not in job:
                raise ValueError(f"Job sem campo obrigatório: {campo}")
        if job["id"] in vistos:
            raise ValueError(f"Id de job duplicado: {job['id']}")
        vistos.add(job["id"])
        if job["criticidade"] not in CRITICIDADES:
            raise ValueError(f"Criticidade inválida no job {job['id']}")
        if not isinstance(job["rpo_horas"], (int, float)) or job["rpo_horas"] <= 0:
            raise ValueError(f"rpo_horas deve ser positivo no job {job['id']}")
        if not isinstance(job["copias"], list):
            raise ValueError(f"copias deve ser lista no job {job['id']}")
    return jobs


def verificar_evidencia(job):
    """Confere a evidência declarada do último backup. Retorna lista de problemas."""
    problemas = []
    ev = job.get("evidencia") or {}
    if not ev:
        return ["sem evidência registrada do último backup"]
    if not _SHA256.match(str(ev.get("sha256", ""))):
        problemas.append("checksum SHA-256 ausente ou malformado")
    tamanho = ev.get("tamanho_bytes")
    if not isinstance(tamanho, (int, float)) or tamanho <= 0:
        problemas.append("tamanho do artefato ausente ou zero")
    if ev.get("criptografado") is not True:
        problemas.append("artefato sem criptografia declarada")
    return problemas


def avaliar_politica_321(job):
    """Política 3-2-1 simplificada: 3 cópias, 2 mídias, 1 fora do local."""
    copias = job["copias"]
    midias = {c.get("midia") for c in copias if c.get("midia")}
    fora = sum(1 for c in copias if c.get("fora_do_local"))
    imutaveis = sum(1 for c in copias if c.get("imutavel"))
    falhas = []
    if len(copias) < 3:
        falhas.append(f"apenas {len(copias)} cópia(s), política pede 3")
    if len(midias) < 2:
        falhas.append("cópias em um único tipo de mídia, política pede 2")
    if fora < 1:
        falhas.append("nenhuma cópia fora do local")
    return {
        "copias": len(copias), "midias": len(midias),
        "fora_do_local": fora, "imutaveis": imutaveis,
        "conforme": not falhas, "falhas": falhas,
    }


def avaliar_job(job, referencia=None):
    referencia = referencia or date.today()
    janela = JANELA_RESTAURACAO_DIAS[job["criticidade"]]
    politica = avaliar_politica_321(job)
    problemas_evidencia = verificar_evidencia(job)

    ultimo_backup = _data(job.get("ultimo_backup_ok"), "ultimo_backup_ok")
    idade_backup_h = None
    backup_atrasado = True
    if ultimo_backup:
        idade_backup_h = (referencia - ultimo_backup).days * 24
        backup_atrasado = idade_backup_h > job["rpo_horas"]

    teste = job.get("ultimo_teste_restauracao") or {}
    data_teste = _data(teste.get("data"), "ultimo_teste_restauracao.data")
    aprovado = teste.get("resultado") == "aprovado"
    dias_desde_teste = (referencia - data_teste).days if data_teste else None
    # Regra central.
    restauracao_valida = bool(
        data_teste and aprovado and dias_desde_teste <= janela
        and teste.get("evidencia")
    )
    proximo_teste = (data_teste + timedelta(days=janela)) if data_teste else referencia
    atraso_teste_dias = max(0, (referencia - proximo_teste).days) if data_teste else None

    motivos = list(politica["falhas"]) + problemas_evidencia
    if ultimo_backup is None:
        motivos.append("sem registro de backup concluído")
    elif backup_atrasado:
        motivos.append(
            f"último backup há {idade_backup_h}h, acima do RPO de {job['rpo_horas']}h")
    if not data_teste:
        motivos.append("restauração nunca testada")
    elif not aprovado:
        motivos.append("último teste de restauração não foi aprovado")
    elif not teste.get("evidencia"):
        motivos.append("teste de restauração sem evidência registrada")
    elif dias_desde_teste > janela:
        motivos.append(
            f"teste de restauração há {dias_desde_teste} dias, janela é {janela}")

    if not restauracao_valida:
        situacao = "nao_protegido"
    elif motivos:
        situacao = "critico" if job["criticidade"] in ("critica", "alta") else "atencao"
    else:
        situacao = "protegido"

    return {
        "id": job["id"], "sistema": job["sistema"],
        "criticidade": job["criticidade"], "responsavel": job.get("responsavel", ""),
        "situacao": situacao, "protegido": situacao == "protegido",
        "restauracao_valida": restauracao_valida,
        "politica_321": politica, "problemas_evidencia": problemas_evidencia,
        "ultimo_backup_ok": ultimo_backup.isoformat() if ultimo_backup else None,
        "idade_backup_horas": idade_backup_h, "backup_atrasado": backup_atrasado,
        "ultimo_teste_restauracao": data_teste.isoformat() if data_teste else None,
        "dias_desde_teste": dias_desde_teste, "janela_teste_dias": janela,
        "proximo_teste_ate": proximo_teste.isoformat(),
        "atraso_teste_dias": atraso_teste_dias, "motivos": motivos,
    }


def avaliar_jobs(jobs, referencia=None):
    referencia = referencia or date.today()
    resultados = [avaliar_job(j, referencia) for j in jobs]
    ordem = {"nao_protegido": 0, "critico": 1, "atencao": 2, "protegido": 3}
    resultados.sort(key=lambda r: (ordem[r["situacao"]], r["sistema"]))
    resumo = {s: sum(1 for r in resultados if r["situacao"] == s)
              for s in ("protegido", "atencao", "critico", "nao_protegido")}
    return {
        "referencia": referencia.isoformat(),
        "regra_central": "Backup sem restauração testada, aprovada e dentro do "
                         "prazo não conta como protegido.",
        "total": len(resultados), "resumo": resumo, "jobs": resultados,
    }


def gerar_alertas(avaliacao):
    """Alertas em texto estruturado, prontos para e-mail, chat ou JSON."""
    alertas = []
    for r in avaliacao["jobs"]:
        if r["situacao"] == "protegido":
            continue
        nivel = "alto" if r["situacao"] in ("nao_protegido", "critico") else "medio"
        alertas.append({
            "nivel": nivel, "job": r["id"], "sistema": r["sistema"],
            "situacao": r["situacao"], "responsavel": r["responsavel"],
            "mensagem": f"[{nivel.upper()}] {r['sistema']}: {r['situacao']}. "
                        + "; ".join(r["motivos"]),
            "proxima_acao": "Agendar teste de restauração com evidência"
                            if not r["restauracao_valida"]
                            else "Corrigir os motivos listados e reavaliar",
        })
    return alertas


def agenda_restauracao(avaliacao):
    """Agenda de testes ordenada por vencimento (atrasados primeiro)."""
    itens = [{
        "job": r["id"], "sistema": r["sistema"], "criticidade": r["criticidade"],
        "ultimo_teste": r["ultimo_teste_restauracao"],
        "proximo_teste_ate": r["proximo_teste_ate"],
        "atraso_dias": r["atraso_teste_dias"],
        "vencido": r["atraso_teste_dias"] is None or r["atraso_teste_dias"] > 0,
    } for r in avaliacao["jobs"]]
    return sorted(itens, key=lambda i: i["proximo_teste_ate"])
