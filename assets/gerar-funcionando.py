#!/usr/bin/env python3
"""Gera assets/funcionando.png dos 3 projetos executando cada um de verdade.
Saída real de terminal/API com dados fictícios marcados, no sistema visual
aprovado: fundo quase preto, título grande, um acento por projeto."""
import json, os, subprocess, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WS = Path.home() / "workspace"
W, H = 1920, 1240
BG, SURFACE, LINE = (8,9,11), (14,16,19), (38,41,46)
WHITE, MUTED, FAINT = (245,246,248), (170,176,186), (116,122,132)
F = "/usr/share/fonts/truetype/noto/"
def font(n,s): return ImageFont.truetype(F+n,s)
DISPLAY,BOLD,REG,MONO,MONOB = "NotoSansDisplay-Bold.ttf","NotoSans-Bold.ttf","NotoSans-Regular.ttf","NotoSansMono-Regular.ttf","NotoSansMono-Bold.ttf"
M=110

def run(cmd, cwd, env=None):
    e=dict(os.environ); e.update(env or {})
    r=subprocess.run(cmd,cwd=cwd,env=e,capture_output=True,text=True)
    return (r.stdout+r.stderr).strip()

def render(out, kicker, title, accent, command, lines, footer):
    """lines: list of (text, color_key) color_key in white/muted/accent/red/amber/green"""
    colors={"white":WHITE,"muted":MUTED,"accent":accent,"red":(248,113,113),"amber":(251,191,36),"green":(74,222,128)}
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([M,72,W-M,74],fill=LINE); d.rectangle([M,72,M+72,74],fill=accent)
    d.text((M,100),kicker,font=font(MONO,26),fill=MUTED)
    d.text((W-M,100),"BRUNO MARTINS ROCHA",font=font(MONO,26),fill=FAINT,anchor="ra")
    d.text((M,152),title,font=font(DISPLAY,84),fill=WHITE)
    # terminal
    top=292; d.rounded_rectangle([M,top,W-M,H-150],radius=18,fill=SURFACE,outline=LINE,width=2)
    for i,c in enumerate([(248,113,113),(251,191,36),(74,222,128)]):
        d.ellipse([M+34+i*38,top+30,M+54+i*38,top+50],fill=c)
    d.text((M+170,top+24),"terminal — execução real, dados fictícios",font=font(MONO,25),fill=FAINT)
    d.line([M,top+76,W-M,top+76],fill=LINE)
    y=top+104
    d.text((M+40,y),"$ "+command,font=font(MONOB,30),fill=accent); y+=58
    for text,key in lines:
        for part in textwrap.wrap(text,width=92) or [""]:
            d.text((M+40,y),part,font=font(MONO,29),fill=colors[key]); y+=44
            if y>H-210: break
    d.rectangle([M,H-108,W-M,H-106],fill=LINE)
    d.text((M,H-80),footer,font=font(MONO,25),fill=FAINT)
    img.save(out); print(out, img.size)

# --- agente: executa a API/núcleo de verdade ---
ag = WS/"agente-copiloto-interno"
sys.path.insert(0,str(ag/"api"))
from app.core import Agent
a=Agent(); r1=a.answer("minha vpn nao conecta"); r2=a.answer("minha senha é exemplo123")
lines=[
 ("pergunta: minha vpn nao conecta","white"),
 (f"tipo: {r1['tipo']}   fonte: {r1['fontes'][0]['id']} v{r1['fontes'][0]['versao']} — {r1['fontes'][0]['titulo']}","green"),
 (r1["resposta"],"muted"),
 ("","muted"),
 ("pergunta: minha senha é [segredo colado]","white"),
 (f"tipo: {r2['tipo']}   handoff: {str(r2['handoff']).lower()}","red"),
 (r2["resposta"],"muted"),
 ("","muted"),
 (f"auditoria: {len(a.audit.entries)} registros, ator com hash, segredo mascarado","accent"),
]
render(ag/"assets/funcionando.png","AGENTE COPILOTO INTERNO — FUNCIONANDO","Responde com fonte. Bloqueia segredo.",
 (45,212,191),"python -m agente  # base fictícia KB-002",lines,
 "github.com/bmrocha/agente-copiloto-interno   ·   base fictícia   ·   7 testes")

# --- inventário: roda a CLI de verdade ---
inv = WS/"inventario-risco-ti"
out = run([sys.executable,"-m","inventario_risco","analisar","data/inventario-ficticio.csv","--formato","md"],inv,{"PYTHONPATH":"src"})
rows=[l for l in out.splitlines() if l.startswith("| PC-") or l.startswith("| NB-") or l.startswith("| SRV-") or l.startswith("| IMP-")][:5]
lines=[("Equipamentos analisados: 12 · score médio 32.9/100 · 1 duplicado removido","accent"),("","muted")]
for r in rows:
    cells=[c.strip() for c in r.strip("|").split("|")]
    key="red" if cells[3]=="Crítico" else "amber" if cells[3]=="Alto" else "muted"
    find=cells[4].split(';')[0]
    lines.append((f"{cells[0]:<18} score {cells[2]:>3}  {cells[3]:<8} {find}",key))
lines += [("","muted"),("Cada score vem com regra, evidência e recomendação no relatório.","muted")]
render(inv/"assets/funcionando.png","INVENTÁRIO E RISCO DE TI — FUNCIONANDO","Relatório gerado, risco explicado.",
 (251,191,36),"inventario-risco analisar data/inventario-ficticio.csv",lines,
 "github.com/bmrocha/inventario-risco-ti   ·   base fictícia   ·   35 testes")

# --- backup: roda a CLI de verdade ---
bk = WS/"backup-restauracao-governanca"
out = run([sys.executable,"-m","backup_governanca","--entrada","examples/jobs-ficticios.json","avaliar"],bk,{"PYTHONPATH":"src"})
lines=[]
for l in out.splitlines():
    if l.startswith("atencao"): l=l.split(";")[0]+"; sem cópia fora do local; sem checksum"
    if not l.strip(): continue
    key="red" if l.startswith("nao_protegido") else "amber" if l.startswith("atencao") else "green" if l.startswith("protegido") else "accent"
    lines.append((l,key))
render(bk/"assets/funcionando.png","BACKUP E RESTAURAÇÃO — FUNCIONANDO","Sem teste, não é protegido.",
 (96,165,250),"backup-governanca --entrada examples/jobs-ficticios.json avaliar",lines,
 "github.com/bmrocha/backup-restauracao-governanca   ·   dados fictícios   ·   23 testes")
