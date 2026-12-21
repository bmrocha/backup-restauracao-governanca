import copy
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from backup_governanca.cli import main
from backup_governanca.core import (agenda_restauracao, avaliar_job, avaliar_jobs,
                                    avaliar_politica_321, carregar_jobs,
                                    gerar_alertas, verificar_evidencia)
from backup_governanca.relatorio import relatorio_html, relatorio_markdown

REF = date(2026, 12, 21)
BASE = {
    "id": "j1", "sistema": "Sistema fictício", "criticidade": "critica",
    "rpo_horas": 24, "ultimo_backup_ok": "2026-12-21",
    "copias": [{"midia": "disco", "fora_do_local": False, "imutavel": False},
               {"midia": "nuvem", "fora_do_local": True, "imutavel": True},
               {"midia": "fita", "fora_do_local": True, "imutavel": True}],
    "evidencia": {"sha256": "a" * 64, "tamanho_bytes": 1024, "criptografado": True},
    "ultimo_teste_restauracao": {"data": "2026-12-10", "resultado": "aprovado",
                                 "evidencia": "registro-ficticio"},
}


def job(**mudancas):
    j = copy.deepcopy(BASE)
    j.update(mudancas)
    return j


class TestRegraCentral(unittest.TestCase):
    def test_tudo_certo_e_protegido(self):
        r = avaliar_job(job(), REF)
        self.assertEqual(r["situacao"], "protegido")
        self.assertTrue(r["protegido"])

    def test_sem_teste_nao_e_protegido_mesmo_com_backup_ok(self):
        r = avaliar_job(job(ultimo_teste_restauracao=None), REF)
        self.assertEqual(r["situacao"], "nao_protegido")
        self.assertIn("restauração nunca testada", r["motivos"])

    def test_teste_reprovado_nao_e_protegido(self):
        r = avaliar_job(job(ultimo_teste_restauracao={
            "data": "2026-12-20", "resultado": "reprovado", "evidencia": "x"}), REF)
        self.assertEqual(r["situacao"], "nao_protegido")

    def test_teste_sem_evidencia_nao_e_protegido(self):
        r = avaliar_job(job(ultimo_teste_restauracao={
            "data": "2026-12-20", "resultado": "aprovado", "evidencia": ""}), REF)
        self.assertEqual(r["situacao"], "nao_protegido")

    def test_teste_fora_da_janela_critica(self):
        r = avaliar_job(job(ultimo_teste_restauracao={
            "data": "2026-11-01", "resultado": "aprovado", "evidencia": "x"}), REF)
        self.assertEqual(r["situacao"], "nao_protegido")
        self.assertGreater(r["atraso_teste_dias"], 0)

    def test_janela_varia_por_criticidade(self):
        teste = {"data": "2026-10-01", "resultado": "aprovado", "evidencia": "x"}
        self.assertEqual(avaliar_job(job(criticidade="baixa",
                                         ultimo_teste_restauracao=teste), REF)["situacao"],
                         "protegido")
        self.assertEqual(avaliar_job(job(ultimo_teste_restauracao=teste), REF)["situacao"],
                         "nao_protegido")


class TestPoliticaEvidencia(unittest.TestCase):
    def test_321_conforme(self):
        p = avaliar_politica_321(job())
        self.assertTrue(p["conforme"])
        self.assertEqual((p["copias"], p["midias"], p["fora_do_local"]), (3, 3, 2))

    def test_321_falhas(self):
        p = avaliar_politica_321(job(copias=[
            {"midia": "disco", "fora_do_local": False}]))
        self.assertFalse(p["conforme"])
        self.assertEqual(len(p["falhas"]), 3)

    def test_evidencia_valida(self):
        self.assertEqual(verificar_evidencia(job()), [])

    def test_evidencia_problemas(self):
        problemas = verificar_evidencia(job(evidencia={
            "sha256": "curto", "tamanho_bytes": 0, "criptografado": False}))
        self.assertEqual(len(problemas), 3)

    def test_sem_evidencia(self):
        self.assertEqual(len(verificar_evidencia(job(evidencia=None))), 1)

    def test_backup_atrasado_derruba_para_critico(self):
        r = avaliar_job(job(ultimo_backup_ok="2026-12-10"), REF)
        self.assertTrue(r["backup_atrasado"])
        self.assertEqual(r["situacao"], "critico")

    def test_falha_leve_vira_atencao(self):
        r = avaliar_job(job(criticidade="media", copias=BASE["copias"][:2],
                            ultimo_teste_restauracao={
                                "data": "2026-12-01", "resultado": "aprovado",
                                "evidencia": "x"}), REF)
        self.assertEqual(r["situacao"], "atencao")


class TestConjunto(unittest.TestCase):
    def test_resumo_e_ordenacao(self):
        av = avaliar_jobs([job(), job(id="j2", sistema="Outro fictício",
                                      ultimo_teste_restauracao=None)], REF)
        self.assertEqual(av["resumo"]["protegido"], 1)
        self.assertEqual(av["resumo"]["nao_protegido"], 1)
        self.assertEqual(av["jobs"][0]["situacao"], "nao_protegido")

    def test_alertas_ignoram_protegidos(self):
        av = avaliar_jobs([job(), job(id="j2", ultimo_teste_restauracao=None)], REF)
        alertas = gerar_alertas(av)
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0]["nivel"], "alto")
        self.assertIn("teste de restauração", alertas[0]["proxima_acao"])

    def test_agenda_ordenada_por_vencimento(self):
        av = avaliar_jobs([job(), job(id="j2", ultimo_teste_restauracao=None)], REF)
        agenda = agenda_restauracao(av)
        self.assertEqual(agenda[0]["job"], "j2")
        self.assertTrue(agenda[0]["vencido"])

    def test_exemplo_ficticio_carrega_e_avalia(self):
        caminho = Path(__file__).resolve().parents[1] / "examples" / "jobs-ficticios.json"
        av = avaliar_jobs(carregar_jobs(caminho), REF)
        self.assertEqual(av["total"], 5)
        self.assertEqual(av["resumo"]["protegido"], 1)
        self.assertEqual(av["resumo"]["nao_protegido"], 3)

    def test_id_duplicado_rejeitado(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "j.json"
            p.write_text(json.dumps({"jobs": [job(), job()]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                carregar_jobs(p)

    def test_campo_obrigatorio(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "j.json"
            incompleto = job()
            del incompleto["copias"]
            p.write_text(json.dumps({"jobs": [incompleto]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                carregar_jobs(p)


class TestRelatorioECli(unittest.TestCase):
    def setUp(self):
        self.av = avaliar_jobs([job(sistema="<script>alert(1)</script>",
                                    ultimo_teste_restauracao=None)], REF)
        self.alertas = gerar_alertas(self.av)

    def test_markdown_tem_regra_central(self):
        md = relatorio_markdown(self.av, self.alertas)
        self.assertIn("não conta como protegido", md)
        self.assertIn("Não protegido", md)

    def test_html_escapa_texto_externo(self):
        pagina = relatorio_html(self.av, self.alertas)
        self.assertNotIn("<script>alert(1)</script>", pagina)
        self.assertIn("&lt;script&gt;", pagina)

    def test_cli_relatorio_escreve_arquivo(self):
        entrada = Path(__file__).resolve().parents[1] / "examples" / "jobs-ficticios.json"
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "relatorio.md"
            codigo = main(["relatorio", "--entrada", str(entrada),
                           "--referencia", "2026-12-21", "--saida", str(saida)])
            self.assertEqual(codigo, 0)
            self.assertIn("Relatório de backup", saida.read_text(encoding="utf-8"))

    def test_cli_erro_retorna_2(self):
        self.assertEqual(main(["avaliar", "--entrada", "/nao/existe.json"]), 2)


if __name__ == "__main__":
    unittest.main()
