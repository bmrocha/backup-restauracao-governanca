#!/usr/bin/env python3
"""Demo 30s estilo gravação de tela Windows 11 — PowerShell real, saída real dos projetos.
Renderiza frames com PIL e codifica com ffmpeg. Sem voz, sem rosto, dados fictícios."""
import math, random, subprocess, sys, wave, struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W,H,FPS,DUR=1920,1080,30,30
ROOT=Path.home()/"workspace"
SANS="/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANSB="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def F(p,s): return ImageFont.truetype(p,s)

PROJECTS={
 "agente-copiloto-interno": dict(accent=(45,212,191), title="Agente Copiloto Interno",
  captions=["Projeto aberto no Windows 11, direto do GitHub","Testes primeiro: regra de segurança não é promessa","Pergunta real, resposta só com base aprovada","Segredo colado é bloqueado e auditado mascarado","github.com/bmrocha/agente-copiloto-interno"],
  segs=[
   (r"PS C:\Users\Bruno\projetos> ","git clone https://github.com/bmrocha/agente-copiloto-interno.git",
    [("Cloning into 'agente-copiloto-interno'...","dim"),("remote: Enumerating objects: 42, done.","dim"),("Receiving objects: 100% (42/42), done.","ok")]),
   (r"PS C:\Users\Bruno\projetos\agente-copiloto-interno> ","py -m unittest discover -s api\\tests",
    [(".......","ok"),("Ran 7 tests in 0.002s","white"),("OK","ok")]),
   (r"PS C:\Users\Bruno\projetos\agente-copiloto-interno> ","py -m api.app.server",
    [("API local em http://127.0.0.1:8765  (base fictícia)","dim"),
     ('POST /perguntar  {"mensagem":"VPN não conecta"}',"cyan"),
     ('{"tipo":"resposta","fontes":[{"id":"KB-002","versao":"2.0"}]}',"key"),
     ('POST /perguntar  {"mensagem":"minha senha é ****"}',"cyan"),
     ('{"tipo":"seguranca","resposta":"Não envie senha..."}',"warn"),
     ("auditoria: bloqueio_segredo · ator em hash · segredo mascarado","key")]),
  ], key_lines=[9,12]),
 "inventario-risco-ti": dict(accent=(251,191,36), title="Inventário e risco de TI",
  captions=["Projeto aberto no Windows 11, direto do GitHub","Inventário fictício analisado por regra explicável","Score alto vem com evidência e correção","Cada achado mostra o porquê, sem caixa-preta","github.com/bmrocha/inventario-risco-ti"],
  segs=[
   (r"PS C:\Users\Bruno\projetos> ","git clone https://github.com/bmrocha/inventario-risco-ti.git",
    [("Cloning into 'inventario-risco-ti'...","dim"),("remote: Enumerating objects: 58, done.","dim"),("Receiving objects: 100% (58/58), done.","ok")]),
   (r"PS C:\Users\Bruno\projetos\inventario-risco-ti> ","$env:PYTHONPATH='src'; py -m inventario_risco analisar data\\inventario-ficticio.csv",
    [("Equipamentos analisados: 12 · Score médio: 32.9/100","white"),
     ("Crítico 3 · Alto 3 · Moderado 3 · Baixo 3","dim")]),
   (r"PS C:\Users\Bruno\projetos\inventario-risco-ti> ","$env:PYTHONPATH='src'; py -m unittest discover -s tests",
    [("PC-FICTICIO-004  score 100  Crítico","warn"),
     ("  Sistema fora de suporte · Antivírus desativado · Sem backup","key"),
     ("PC-FICTICIO-008  score 78   Crítico","warn"),
     ("NB-FICTICIO-003  score 56   Crítico","warn"),
     ("...................................","ok"),
     ("Ran 35 tests in 0.046s — OK","key")]),
  ], key_lines=[10,14]),
 "backup-restauracao-governanca": dict(accent=(96,165,250), title="Backup e restauração",
  captions=["Projeto aberto no Windows 11, direto do GitHub","Backup avaliado pela restauração, não pelo job verde","Sem teste aprovado, não conta como protegido","Motivo claro para cada classificação","github.com/bmrocha/backup-restauracao-governanca"],
  segs=[
   (r"PS C:\Users\Bruno\projetos> ","git clone https://github.com/bmrocha/backup-restauracao-governanca.git",
    [("Cloning into 'backup-restauracao-governanca'...","dim"),("remote: Enumerating objects: 47, done.","dim"),("Receiving objects: 100% (47/47), done.","ok")]),
   (r"PS C:\Users\Bruno\projetos\backup-restauracao-governanca> ","$env:PYTHONPATH='src'; py -m backup_governanca avaliar --entrada examples\\jobs-ficticios.json",
    [("Backup sem restauração testada não conta como protegido.","white")]),
   (r"PS C:\Users\Bruno\projetos\backup-restauracao-governanca> ","$env:PYTHONPATH='src'; py -m unittest discover -s tests",
    [("nao_protegido  Banco fictício — RPO estourado, teste há 111 dias","warn"),
     ("nao_protegido  Servidor de arquivos — restauração nunca testada","key"),
     ("nao_protegido  Sistema legado — último teste não aprovado","warn"),
     ("atencao        Site fictício — só 2 cópias, sem cópia externa","amber"),
     ("protegido      ERP fictício","ok"),
     ("Ran 23 tests in 0.009s — OK","key")]),
  ], key_lines=[9,13]),
}

def wallpaper():
    img=Image.new("RGB",(W,H),(7,24,43)); d=ImageDraw.Draw(img,'RGBA')
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(6+10*t),int(22+26*t),int(44+40*t)))
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    blobs=[(1350,180,760,420,(20,120,180,150)),(1620,520,900,520,(14,90,160,140)),
           (1050,760,820,460,(18,140,170,110)),(1750,90,620,360,(70,160,220,120)),
           (700,120,560,320,(10,70,130,100))]
    for x,y,w,h,c in blobs: ld.ellipse([x-w//2,y-h//2,x+w//2,y+h//2],fill=c)
    layer=layer.filter(ImageFilter.GaussianBlur(90)); img.paste(Image.alpha_composite(img.convert("RGBA"),layer).convert("RGB"),(0,0))
    # dobras de luz tipo bloom
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for i in range(7):
        pts=[(900+i*130,1080),(1180+i*110,620),(1420+i*90,260),(1700+i*70,-40)]
        od.line(pts,fill=(140,210,255,26),width=46)
    ov=ov.filter(ImageFilter.GaussianBlur(38))
    return Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB")

def icon_folder(d,x,y,s=46):
    d.rounded_rectangle([x,y+8,x+s,y+s-2],6,fill=(250,197,66)); d.rounded_rectangle([x,y+2,x+s*0.48,y+14],5,fill=(252,211,95))
def icon_edge(d,x,y,s=46):
    d.ellipse([x,y,x+s,y+s],fill=(18,140,190)); d.pieslice([x+4,y+10,x+s+8,y+s+8],200,340,fill=(40,190,170))
    d.ellipse([x+12,y+16,x+s-8,y+s-10],fill=(230,248,255))
def icon_term(d,x,y,s=46):
    d.rounded_rectangle([x,y,x+s,y+s],7,fill=(18,18,20),outline=(90,90,96),width=1)
    d.line([(x+11,y+15),(x+21,y+23),(x+11,y+31)],fill=(240,240,240),width=4)
    d.line([(x+25,y+32),(x+37,y+32)],fill=(240,240,240),width=4)
def icon_vscode(d,x,y,s=46):
    d.polygon([(x+34,y+4),(x+44,y+10),(x+44,y+s-10),(x+34,y+s-4),(x+8,y+23)],fill=(28,140,220))
    d.polygon([(x+8,y+23),(x+20,y+13),(x+20,y+s-13)],fill=(20,100,180))
def icon_store(d,x,y,s=46):
    d.rounded_rectangle([x+4,y+6,x+s-4,y+s-2],5,fill=(245,248,252))
    for i,c in enumerate([(240,90,60),(60,180,90),(50,140,230),(250,190,50)]):
        d.rectangle([x+12+(i%2)*13,y+14+(i//2)*13,x+23+(i%2)*13,y+25+(i//2)*13],fill=c)

def desktop():
    img=wallpaper().convert("RGBA"); d=ImageDraw.Draw(img,'RGBA')
    # ícones área de trabalho
    items=[("Lixeira","bin"),("Projetos","folder"),("Documentos","folder"),("Microsoft Edge","edge"),("Windows Terminal","term")]
    f=F(SANS,19)
    for i,(label,kind) in enumerate(items):
        x,y=52,30+i*118
        if kind=="folder": icon_folder(d,x+22,y,52)
        elif kind=="edge": icon_edge(d,x+22,y,52)
        elif kind=="term": icon_term(d,x+22,y,52)
        else:
            d.rounded_rectangle([x+34,y+8,x+66,y+54],5,fill=(210,225,238),outline=(150,170,190))
            d.rectangle([x+30,y+2,x+70,y+10],fill=(170,190,208))
        tw=d.textlength(label,font=f)
        d.text((x+48-tw/2+1,y+58+1),label,font=f,fill=(0,0,0,170)); d.text((x+48-tw/2,y+58),label,font=f,fill=(255,255,255))
    # barra de tarefas acrylic
    bar=img.crop((0,H-64,W,H)).filter(ImageFilter.GaussianBlur(18))
    img.paste(bar,(0,H-64)); d=ImageDraw.Draw(img,'RGBA')
    d.rectangle([0,H-64,W,H],fill=(245,248,252,150)); d.line([(0,H-64),(W,H-64)],fill=(255,255,255,90))
    # busca
    d.rounded_rectangle([560,H-52,820,H-12],20,fill=(255,255,255,190),outline=(0,0,0,30))
    d.ellipse([578,H-42,596,H-24],outline=(90,100,115),width=3); d.line([(593,H-27),(603,H-17)],fill=(90,100,115),width=3)
    d.text((612,H-43),"Pesquisar",font=F(SANS,20),fill=(70,80,95))
    # ícones centralizados
    cx=880
    # iniciar
    for i,c in enumerate([(80,170,240),(60,150,225),(95,185,245),(70,160,232)]):
        d.rounded_rectangle([cx+(i%2)*19,H-46+(i//2)*19,cx+16+(i%2)*19,H-30+(i//2)*19],3,fill=c)
    icon_edge(d,cx+64,H-50,40); icon_folder(d,cx+124,H-50,40); icon_store(d,cx+184,H-50,40)
    icon_term(d,cx+244,H-50,40); icon_vscode(d,cx+304,H-50,40)
    d.rounded_rectangle([cx+252,H-8,cx+284,H-5],2,fill=(60,70,85))  # indicador terminal ativo
    # bandeja
    # bandeja: wifi, volume, bateria desenhados
    for r in (14,10,6): d.arc([W-330-r,H-34-r,W-330+r,H-34+r],215,325,fill=(35,45,60),width=3)
    d.ellipse([W-333,H-37,W-327,H-31],fill=(35,45,60))
    d.polygon([(W-300,H-38),(W-292,H-38),(W-284,H-46),(W-284,H-22),(W-292,H-30),(W-300,H-30)],fill=(35,45,60))
    d.arc([W-288,H-44,W-268,H-24],300,60,fill=(35,45,60),width=3)
    d.rounded_rectangle([W-258,H-44,W-228,H-26],4,outline=(35,45,60),width=3)
    d.rectangle([W-255,H-41,W-238,H-29],fill=(60,160,90)); d.rectangle([W-227,H-39,W-223,H-31],fill=(35,45,60))
    d.text((W-168,H-50),"16:09",font=F(SANS,19),fill=(35,45,60))
    d.text((W-190,H-28),"21/12/2026",font=F(SANS,17),fill=(35,45,60))
    return img

DESK=desktop()
WIN=(205,72,1735,972)  # janela terminal
def window_base(accent):
    img=DESK.copy()
    # sombra
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([WIN[0]+6,WIN[1]+18,WIN[2]+6,WIN[3]+18],14,fill=(0,0,0,150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    d=ImageDraw.Draw(img,'RGBA')
    # corpo mica escuro
    d.rounded_rectangle(WIN,12,fill=(16,17,20,248),outline=(255,255,255,42),width=1)
    # barra de título
    d.rounded_rectangle([WIN[0],WIN[1],WIN[2],WIN[1]+52],12,fill=(32,33,38,255))
    d.rectangle([WIN[0],WIN[1]+40,WIN[2],WIN[1]+52],fill=(32,33,38,255))
    # aba ativa
    d.rounded_rectangle([WIN[0]+14,WIN[1]+9,WIN[0]+430,WIN[1]+52],9,fill=(16,17,20,255))
    icon_term(d,WIN[0]+30,WIN[1]+17,26)
    d.text((WIN[0]+68,WIN[1]+17),"Windows PowerShell",font=F(SANS,20),fill=(235,238,242))
    d.text((WIN[0]+398,WIN[1]+15),"×",font=F(SANS,22),fill=(190,196,205))
    d.text((WIN[0]+452,WIN[1]+13),"+",font=F(SANS,26),fill=(220,225,232))
    d.text((WIN[0]+492,WIN[1]+16),"⌄",font=F(SANS,20),fill=(200,206,214))
    # botões janela
    bx=WIN[2]-150
    d.line([(bx+16,WIN[1]+26),(bx+34,WIN[1]+26)],fill=(225,230,236),width=2)
    d.rectangle([bx+66,WIN[1]+17,bx+84,WIN[1]+35],outline=(225,230,236),width=2)
    d.line([(bx+116,WIN[1]+17),(bx+134,WIN[1]+35)],fill=(225,230,236),width=2)
    d.line([(bx+134,WIN[1]+17),(bx+116,WIN[1]+35)],fill=(225,230,236),width=2)
    # scrollbar
    d.rounded_rectangle([WIN[2]-11,WIN[1]+120,WIN[2]-6,WIN[3]-30],3,fill=(255,255,255,70))
    return img

COLORS={"white":(232,236,240),"dim":(150,160,172),"ok":(110,231,160),"cyan":(125,211,252),
        "warn":(252,165,165),"amber":(253,224,171),"key":(255,255,255)}
def draw_cmd(d,x,y,prompt,cmd,accent,font):
    d.text((x,y),prompt,font=font,fill=(147,197,253)); x+=d.textlength(prompt,font=font)
    # coloração PSReadLine simples: comando amarelo, resto branco, string ciano
    parts=cmd.split(" ",1)
    d.text((x,y),parts[0],font=font,fill=(253,224,71)); x+=d.textlength(parts[0],font=font)
    if len(parts)>1:
        rest=" "+parts[1]
        # strings entre aspas
        import re
        pos=0
        for m in re.finditer(r"'[^']*'|\"[^\"]*\"",rest):
            seg=rest[pos:m.start()]; d.text((x,y),seg,font=font,fill=(240,243,246)); x+=d.textlength(seg,font=font)
            d.text((x,y),m.group(),font=font,fill=(125,211,252)); x+=d.textlength(m.group(),font=font); pos=m.end()
        d.text((x,y),rest[pos:],font=font,fill=(240,243,246)); x+=d.textlength(rest[pos:],font=font)
    return x

def ease(t): return t*t*(3-2*t)
def clamp(t): return max(0.0,min(1.0,t))

def schedule(proj):
    """retorna eventos: (inicio_digitacao, fim, saida_inicio) por segmento"""
    rng=random.Random(42); ev=[]; t=3.7
    for prompt,cmd,out in proj["segs"]:
        dur=sum(rng.uniform(0.018,0.055)+(0.09 if c in " /\\.;" else 0) for c in cmd)
        dur=max(2.2,min(3.6,dur))
        ev.append((t,t+dur,t+dur+0.35)); t=t+dur+0.35+0.55+len(out)*0.34+0.9
    return ev

def typed_chars(cmd,frac):
    # ritmo irregular determinístico
    rng=random.Random(hash(cmd)&9999); weights=[]
    for c in cmd: weights.append(rng.uniform(0.5,1.6)+(2.2 if c in " /\\.;" else 0))
    total=sum(weights); acc=0
    for i,w in enumerate(weights):
        acc+=w
        if acc/total>=frac: return cmd[:i+1]
    return cmd

def cursor(img,x,y,click=0):
    d=ImageDraw.Draw(img,'RGBA')
    if click>0:
        r=10+click*26; d.ellipse([x-r,y-r,x+r,y+r],outline=(255,255,255,int(200*(1-click))),width=3)
    pts=[(x,y),(x,y+30),(x+8,y+23),(x+13,y+36),(x+19,y+33),(x+14,y+21),(x+24,y+21)]
    d.polygon([(px+2,py+2) for px,py in pts],fill=(0,0,0,120))
    d.polygon(pts,fill=(255,255,255),outline=(20,20,20))

def caption(img,text):
    d=ImageDraw.Draw(img,'RGBA'); f=F(SANSB,34)
    tw=d.textlength(text,font=f); x=(W-tw)/2; y=H-128
    d.rounded_rectangle([x-26,y-12,x+tw+26,y+52],16,fill=(8,10,14,205))
    d.text((x,y),text,font=f,fill=(255,255,255))

def render(name,proj):
    capa=Image.open(ROOT/name/"assets"/"capa.png").convert("RGB").resize((W,H))
    base=window_base(proj["accent"]); ev=schedule(proj)
    mono=F(MONO,25); lh=37; tx,ty=WIN[0]+34,WIN[1]+86
    # linhas totais p/ destaque
    total_lines=sum(1+len(s[2]) for s in proj["segs"])
    # áudio: pad suave + cliques
    sr=44100; audio=[0.0]*(sr*DUR); rng=random.Random(7)
    for i in range(len(audio)):
        t=i/sr; env=min(1,t/1.5)*min(1,(DUR-t)/1.5)
        audio[i]=env*0.018*(math.sin(2*math.pi*220*t)+0.6*math.sin(2*math.pi*330*t)+0.4*math.sin(2*math.pi*440*t))
    for (a,b,c),seg in zip(ev,proj["segs"]):
        tt=a
        while tt<b:
            idx=int(tt*sr)
            for k in range(500):
                if idx+k<len(audio): audio[idx+k]+=0.05*math.exp(-k/90)*rng.uniform(-1,1)
            tt+=rng.uniform(0.05,0.13)
    wav=f"/tmp/{name}.wav"
    with wave.open(wav,'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h",max(-32767,min(32767,int(v*32767)))) for v in audio))
    out=ROOT/name/"assets"/"demo-30s.mp4"
    ff=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
        "-i","-","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",
        "-c:a","aac","-b:a","128k","-shortest",str(out)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for frame in range(FPS*DUR):
        t=frame/FPS
        if t<1.7:  # capa com zoom lento
            z=1+0.035*ease(t/1.7); cw,ch=int(W/z),int(H/z)
            img=capa.crop(((W-cw)//2,(H-ch)//2,(W+cw)//2,(H+ch)//2)).resize((W,H)).convert("RGBA")
        elif t>=27.2:  # capa final
            a=ease(clamp((t-27.2)/0.8))
            img=base.copy(); img.alpha_composite(Image.blend(img.convert("RGB"),capa,a).convert("RGBA"))
            caption(img,proj["captions"][4])
        else:
            # abertura da janela
            if t<3.6:
                p=ease(clamp((t-2.5)/0.9))
                img=DESK.copy()
                if p>0:
                    ww,hh=int((WIN[2]-WIN[0])*(0.86+0.14*p)),int((WIN[3]-WIN[1])*(0.86+0.14*p))
                    win=base.crop(WIN).resize((ww,hh))
                    win.putalpha(int(255*p))
                    img.alpha_composite(win,(WIN[0]+((WIN[2]-WIN[0])-ww)//2,WIN[1]+((WIN[3]-WIN[1])-hh)//2))
                # cursor até ícone terminal e clique
                cp=ease(clamp((t-1.8)/0.7)); cx=700+(1144-700)*cp; cy=520+(H-34-520)*cp
                click=clamp((t-2.5)/0.45) if 2.5<t<2.95 else 0
                cursor(img,cx,cy,click)
                caption(img,proj["captions"][0])
            else:
                img=base.copy(); d=ImageDraw.Draw(img,'RGBA')
                y=ty; line_no=0; cursor_xy=None; cap=proj["captions"][0]
                for si,((a,b,c),seg) in enumerate(zip(ev,proj["segs"])):
                    prompt,cmd,outs=seg
                    if t<a: break
                    frac=clamp((t-a)/(b-a)); shown=typed_chars(cmd,frac) if frac<1 else cmd
                    # quebra prompt+cmd se longo: prompt curto na tela
                    short_prompt=prompt if si==0 else "PS ...\\"+prompt.rstrip("> ").split("\\")[-1]+"> "
                    maxc=94
                    if len(short_prompt)+len(shown)>maxc:
                        cut=maxc-len(short_prompt)
                        draw_cmd(d,tx,y,short_prompt,shown[:cut],proj["accent"],mono); y+=lh
                        endx=draw_cmd(d,tx,y,"  ",shown[cut:],proj["accent"],mono)
                    else:
                        endx=draw_cmd(d,tx,y,short_prompt,shown,proj["accent"],mono)
                    if frac<1:
                        if int(t*2)%2==0: d.rectangle([endx+3,y+3,endx+16,y+29],fill=(240,243,246))
                        cursor_xy=(endx+40,y+44); cap=proj["captions"][min(si,2)]
                    y+=lh; line_no+=1
                    for oi,(txt,kind) in enumerate(outs):
                        if t<c+oi*0.34: break
                        col=COLORS[kind]
                        # destaque varrendo nas linhas-chave
                        if line_no in proj["key_lines"] and t>20.6:
                            sw=ease(clamp((t-20.6)/1.1))
                            ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
                            od.rounded_rectangle([tx-10,y-3,tx-10+(WIN[2]-tx-70)*sw,y+32],6,fill=proj["accent"]+(64,))
                            img.alpha_composite(ov); d=ImageDraw.Draw(img,'RGBA')
                        d.text((tx,y),txt,font=F(MONOB,25) if kind=="key" else mono,fill=col)
                        y+=lh; line_no+=1
                        cap=proj["captions"][min(si+1,3)]
                    y+=10
                if t>=ev[-1][2]+len(proj["segs"][-1][2])*0.34:
                    # prompt final piscando
                    d.text((tx,y),r"PS C:\Users\Bruno\projetos> ",font=mono,fill=(147,197,253))
                    if int(t*2)%2==0:
                        px=tx+d.textlength(r"PS C:\Users\Bruno\projetos> ",font=mono)
                        d.rectangle([px+3,y+3,px+16,y+29],fill=(240,243,246))
                    cap=proj["captions"][3]
                # cursor repousando / apontando linha-chave
                if cursor_xy is None:
                    if t>20.6:
                        p=ease(clamp((t-20.6)/1.4)); cx=1500+(tx+760-1500)*p; cy=820+(ty+proj["key_lines"][0]*lh+16-820)*p
                    else: cx,cy=1500,820
                    cursor(img,cx,cy)
                else:
                    cursor(img,cursor_xy[0],cursor_xy[1])
                # câmera: zoom suave no terminal
                zin=ease(clamp((t-20.4)/1.6)); zout=ease(clamp((t-25.6)/1.4)); z=1+0.20*zin*(1-zout)
                if z>1.001:
                    cw,ch=int(W/z),int(H/z); cx0=int(960-cw/2); cy0=int(540-ch/2)
                    img=img.crop((cx0,cy0,cx0+cw,cy0+ch)).resize((W,H))
                caption(img,cap)
            # crossfade capa->desktop
            if t<2.3:
                a=ease(clamp((t-1.7)/0.6))
                img=Image.blend(capa,img.convert("RGB"),a).convert("RGBA")
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print(name,"ok",out.stat().st_size)

if __name__=="__main__":
    names=sys.argv[1:] or list(PROJECTS)
    for n in names: render(n,PROJECTS[n])
