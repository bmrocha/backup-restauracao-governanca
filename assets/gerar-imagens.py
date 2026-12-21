#!/usr/bin/env python3
"""Sistema visual do portfólio de Bruno Martins Rocha.

Referências estudadas antes de desenhar:
- Linear: console escuro, monocromático, um acento, grade de 4px, contenção.
- Vercel: preto/branco de alto contraste, tipografia grande, cor como pontuação.
- Stripe: editorial contido, respiro generoso, acento só onde importa.
- Capas de repositório GitHub: lidas em menos de 1s a 400px; nome, uma
  afirmação e no máximo duas linhas de apoio. O resto é ruído.

Regras: fundo quase preto, branco, cinza; um acento por projeto; título
enorme; dado real do projeto como imagem; nada de card genérico, robô,
gradiente, pílula, badge ou emoji.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W, H = 1920, 1080
BG = (8, 9, 11)
SURFACE = (17, 19, 22)
LINE = (38, 41, 46)
WHITE = (245, 246, 248)
MUTED = (154, 160, 170)
FAINT = (104, 110, 120)

F = "/usr/share/fonts/truetype/noto/"
def font(name, size):
    return ImageFont.truetype(F + name, size)

DISPLAY = "NotoSansDisplay-Bold.ttf"
BOLD = "NotoSans-Bold.ttf"
REG = "NotoSans-Regular.ttf"
MED = "NotoSans-Medium.ttf"
MONO = "NotoSansMono-Regular.ttf"
MONOB = "NotoSansMono-Bold.ttf"

M = 120  # margem

def base(accent, kicker):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # fio superior com acento curto
    d.rectangle([M, 84, W - M, 86], fill=LINE)
    d.rectangle([M, 84, M + 72, 86], fill=accent)
    d.text((M, 116), kicker, font=font(MONO, 27), fill=MUTED)
    d.text((W - M, 116), "BRUNO MARTINS ROCHA", font=font(MONO, 27),
           fill=FAINT, anchor="ra")
    return img, d

def title(d, lines, y=210, size=118, accent_last=False, accent=None):
    f = font(DISPLAY, size)
    for i, ln in enumerate(lines):
        color = accent if (accent_last and i == len(lines) - 1) else WHITE
        d.text((M, y), ln, font=f, fill=color)
        y += int(size * 1.08)
    return y

def subtitle(d, text, y, width=1180):
    f = font(REG, 40)
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    for ln in lines:
        d.text((M, y), ln, font=f, fill=MUTED)
        y += 56
    return y

def footer(d, left, right):
    d.rectangle([M, H - 118, W - M, H - 116], fill=LINE)
    d.text((M, H - 88), left, font=font(MONO, 26), fill=FAINT)
    d.text((W - M, H - 88), right, font=font(MONO, 26), fill=FAINT, anchor="ra")

# ---------------------------------------------------------------- agente
def capa_agente(out):
    accent = (45, 212, 191)
    img, d = base(accent, "COPILOT STUDIO  ·  POWER AUTOMATE  ·  PYTHON")
    y = title(d, ["Responder certo.", "Para a pessoa certa."], size=112)
    y = subtitle(d, "Agente de atendimento interno que só responde com base "
                    "aprovada, respeita o perfil de quem pergunta e registra "
                    "cada decisão.", y + 28, width=1120)
    # faixa de decisão: três estados reais do agente, sem card
    y += 64
    states = [("BASE APROVADA", "responde com fonte", accent),
              ("SEM RESPOSTA", "passa para uma pessoa", WHITE),
              ("SENHA NA CONVERSA", "bloqueia e orienta", (248, 113, 113))]
    col = (W - 2 * M) // 3
    for i, (a, b, c) in enumerate(states):
        x = M + i * col
        d.rectangle([x, y, x + 44, y + 5], fill=c)
        d.text((x, y + 30), a, font=font(MONOB, 28), fill=WHITE)
        d.text((x, y + 78), b, font=font(REG, 32), fill=MUTED)
    footer(d, "github.com/bmrocha/agente-copiloto-interno",
           "projeto aberto  ·  base fictícia  ·  testes")
    img.save(out)

def arq_agente(out):
    accent = (45, 212, 191)
    img = Image.new("RGB", (1920, 1200), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([M, 84, W - M, 86], fill=LINE)
    d.rectangle([M, 84, M + 72, 86], fill=accent)
    d.text((M, 116), "ARQUITETURA", font=font(MONO, 27), fill=MUTED)
    d.text((M, 190), "Quem decide o quê", font=font(DISPLAY, 92), fill=WHITE)
    steps = [("01", "Colaborador", "pergunta no Teams"),
             ("02", "Copilot Studio", "entende e conduz"),
             ("03", "Power Automate", "orquestra a ação"),
             ("04", "API Python", "regra, acesso, auditoria")]
    y = 420
    col = (W - 2 * M) // 4
    for i, (n, a, b) in enumerate(steps):
        x = M + i * col
        d.text((x, y), n, font=font(MONO, 30), fill=accent)
        d.text((x, y + 64), a, font=font(BOLD, 40), fill=WHITE)
        d.text((x, y + 124), b, font=font(REG, 31), fill=MUTED)
        if i < 3:
            d.line([x + col - 70, y + 18, x + col - 24, y + 18], fill=FAINT, width=3)
            d.polygon([(x + col - 24, y + 10), (x + col - 24, y + 26),
                       (x + col - 8, y + 18)], fill=FAINT)
    d.rectangle([M, 700, W - M, 702], fill=LINE)
    rows = [("Base aprovada", "só artigo versionado entra na resposta"),
            ("Perfil antes da resposta", "colaborador não vê conteúdo de gestor"),
            ("Sem resposta segura", "handoff para uma pessoa, com contexto"),
            ("Auditoria", "hash do ator, sem senha e sem dado pessoal")]
    y = 756
    for a, b in rows:
        d.text((M, y), a, font=font(BOLD, 36), fill=WHITE)
        d.text((760, y + 3), b, font=font(REG, 34), fill=MUTED)
        y += 92
    img.save(out)

# ------------------------------------------------------------- inventário
def capa_inventario(out):
    accent = (245, 158, 11)
    img, d = base(accent, "PYTHON  ·  GOVERNANÇA  ·  RISCO EXPLICÁVEL")
    y = title(d, ["Inventário que", "aponta o risco."], size=112)
    y = subtitle(d, "A lista de equipamentos vira uma fila de correção "
                    "priorizada, com a regra e a evidência de cada score.",
                 y + 28, width=1120)
    # dado real da base fictícia como imagem: barras de score
    y += 56
    data = [("PC-004", 100), ("PC-008", 78), ("NB-003", 56),
            ("PC-002", 30), ("PC-001", 0)]
    bw = 1180
    for name, score in data:
        d.text((M, y), name, font=font(MONO, 29), fill=MUTED)
        x0 = M + 210
        d.rectangle([x0, y + 6, x0 + bw, y + 18], fill=SURFACE)
        if score:
            c = (248, 113, 113) if score >= 50 else accent
            d.rectangle([x0, y + 6, x0 + bw * score // 100, y + 18], fill=c)
        d.text((x0 + bw + 36, y - 8), str(score), font=font(MONOB, 36),
               fill=WHITE)
        y += 58
    footer(d, "github.com/bmrocha/inventario-risco-ti",
           "base fictícia  ·  35 testes")
    img.save(out)

def arq_inventario(out):
    accent = (245, 158, 11)
    img = Image.new("RGB", (1920, 1200), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([M, 84, W - M, 86], fill=LINE)
    d.rectangle([M, 84, M + 72, 86], fill=accent)
    d.text((M, 116), "ARQUITETURA", font=font(MONO, 27), fill=MUTED)
    d.text((M, 190), "Da lista ao relatório", font=font(DISPLAY, 92), fill=WHITE)
    steps = [("01", "Importa", "CSV ou JSON da coleta"),
             ("02", "Padroniza", "nome, data e duplicidade"),
             ("03", "Aplica regras", "6 regras de risco claras"),
             ("04", "Relata", "score, evidência, correção")]
    y = 420
    col = (W - 2 * M) // 4
    for i, (n, a, b) in enumerate(steps):
        x = M + i * col
        d.text((x, y), n, font=font(MONO, 30), fill=accent)
        d.text((x, y + 64), a, font=font(BOLD, 40), fill=WHITE)
        d.text((x, y + 124), b, font=font(REG, 31), fill=MUTED)
        if i < 3:
            d.line([x + col - 70, y + 18, x + col - 24, y + 18], fill=FAINT, width=3)
            d.polygon([(x + col - 24, y + 10), (x + col - 24, y + 26),
                       (x + col - 8, y + 18)], fill=FAINT)
    d.rectangle([M, 700, W - M, 702], fill=LINE)
    rows = [("Fora de suporte", "peso maior, risco imediato"),
            ("Antivírus ou backup ausente", "vem logo depois na fila"),
            ("Campo vazio", "inventário incompleto também é risco"),
            ("Score 0 a 100", "quem lê refaz a conta e discorda com argumento")]
    y = 756
    for a, b in rows:
        d.text((M, y), a, font=font(BOLD, 36), fill=WHITE)
        d.text((760, y + 3), b, font=font(REG, 34), fill=MUTED)
        y += 92
    img.save(out)

# ----------------------------------------------------------------- backup
def capa_backup(out):
    accent = (96, 165, 250)
    img, d = base(accent, "BACKUP  ·  RESTAURAÇÃO  ·  GOVERNANÇA")
    y = title(d, ["Backup sem teste", "não é proteção."], size=112)
    y = subtitle(d, "Política 3-2-1, evidência conferida e agenda de "
                    "restauração. Quem não testou, não está protegido.",
                 y + 28, width=1120)
    y += 72
    # números reais do relatório fictício, tipografia como imagem
    stats = [("1", "protegido", accent), ("1", "em atenção", (245, 158, 11)),
             ("3", "não protegidos", (248, 113, 113))]
    col = (W - 2 * M) // 3
    for i, (n, label, c) in enumerate(stats):
        x = M + i * col
        d.text((x, y), n, font=font(DISPLAY, 150), fill=c)
        d.text((x + 6, y + 178), label, font=font(REG, 36), fill=MUTED)
    footer(d, "github.com/bmrocha/backup-restauracao-governanca",
           "dados fictícios  ·  23 testes")
    img.save(out)

def arq_backup(out):
    accent = (96, 165, 250)
    img = Image.new("RGB", (1920, 1200), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([M, 84, W - M, 86], fill=LINE)
    d.rectangle([M, 84, M + 72, 86], fill=accent)
    d.text((M, 116), "ARQUITETURA", font=font(MONO, 27), fill=MUTED)
    d.text((M, 190), "A regra no centro", font=font(DISPLAY, 92), fill=WHITE)
    steps = [("01", "Lê os jobs", "registro em JSON"),
             ("02", "Confere 3-2-1", "cópias, mídia, fora do local"),
             ("03", "Cobra evidência", "backup e teste registrados"),
             ("04", "Classifica", "protegido ou não, sem meio termo")]
    y = 420
    col = (W - 2 * M) // 4
    for i, (n, a, b) in enumerate(steps):
        x = M + i * col
        d.text((x, y), n, font=font(MONO, 30), fill=accent)
        d.text((x, y + 64), a, font=font(BOLD, 40), fill=WHITE)
        d.text((x, y + 124), b, font=font(REG, 31), fill=MUTED)
        if i < 3:
            d.line([x + col - 70, y + 18, x + col - 24, y + 18], fill=FAINT, width=3)
            d.polygon([(x + col - 24, y + 10), (x + col - 24, y + 26),
                       (x + col - 8, y + 18)], fill=FAINT)
    d.rectangle([M, 700, W - M, 702], fill=LINE)
    rows = [("Crítico", "restauração testada todo mês"),
            ("Teste reprovado", "não protegido até corrigir e retestar"),
            ("Sem evidência", "não conta, mesmo com backup em dia"),
            ("RPO estourado", "alerta com o motivo, não só a cor")]
    y = 756
    for a, b in rows:
        d.text((M, y), a, font=font(BOLD, 36), fill=WHITE)
        d.text((760, y + 3), b, font=font(REG, 34), fill=MUTED)
        y += 92
    img.save(out)

ROOT = Path.home() / "workspace"
JOBS = [
    ("agente-copiloto-interno", capa_agente, arq_agente),
    ("inventario-risco-ti", capa_inventario, arq_inventario),
    ("backup-restauracao-governanca", capa_backup, arq_backup),
]
if __name__ == "__main__":
    for slug, capa, arq in JOBS:
        assets = ROOT / slug / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        capa(assets / "capa.png")
        arq(assets / "arquitetura.png")
        print(slug, "ok")
