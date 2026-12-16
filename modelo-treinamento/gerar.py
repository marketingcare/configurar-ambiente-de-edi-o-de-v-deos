#!/usr/bin/env python3
"""Gera o projeto HyperFrames de um treinamento CARE a partir de um treinamento.json.

Uso: python3 gerar.py <treinamento.json> <pasta-do-projeto-hyperframes>

O projeto precisa ter em assets/: gsap.min.js, logo-care-recortada.png, o vídeo-base
(campo "video"), o recorte da legenda (campo "video_legenda", só com faixa_legenda) e sfx/ com clique-mouse.mp3 e pop-sutil.mp3 (CC0, @fastmotion/sfx).
"""
import html
import json
import os
import sys

W, H = 1920, 1080
CARD_X, CARD_Y, CARD_W = 120, 160, 1680
CARD_H_MAX = 886  # altura máxima do cartão (barra de progresso ainda cabe embaixo)
INTRO, OUTRO = 6.0, 7.0
TEAL, CORAL, NAVY = "#22BFC4", "#F07872", "#062A33"
CORAL_ESCURO = "#C9504A"  # fundo de selos com texto branco (contraste AA)


def esc(s):
    return html.escape(s, quote=True)


def zoom_em(zooms, t):
    """Zoom que vale no instante t (último keyframe já iniciado)."""
    z = 1.0
    for k in zooms:
        if k[0] <= t + 0.4:
            z = k[3]
    return z


def cam_xy(cx, cy, z, fw, fh, faixa=0):
    """Centraliza (cx, cy) na área visível acima da faixa de legenda."""
    x = fw / 2 - cx * z
    y = (fh - faixa) / 2 - cy * z
    x = min(0, max(fw - fw * z, x))
    # com faixa: o zoom nunca mostra a legenda ampliada acima da faixa sem zoom
    y = min(0, max((fh - faixa) * (1 - z) if faixa else fh - fh * z, y))
    return round(x, 2), round(y, 2)


# ---------------------------------------------------------------- fundo comum
FUNDO_CSS = f"""
  background:
    radial-gradient(1200px 700px at 12% 0%, rgba(34,191,196,.20), transparent 60%),
    radial-gradient(900px 600px at 100% 100%, rgba(240,120,114,.12), transparent 60%),
    linear-gradient(160deg, #0A3A47 0%, #062A33 55%, #041C23 100%);
"""


def gerar_index(cfg, dur_tela):
    total = INTRO + dur_tela + OUTRO
    t_tela = INTRO
    t_out = INTRO + dur_tela
    sons = []

    # Sons sutis e exclusivos dos treinamentos (CC0, ver assets/sfx/CREDITOS.md): só clique de mouse e pop.
    CLIQUE, POP = "clique-mouse.mp3", "pop-sutil.mp3"
    durs = {CLIQUE: 0.12, POP: 0.072}

    faixas = []  # fim do último som em cada faixa (evita sobreposição na mesma faixa do Studio)

    def som(sid, arq, t, vol):
        ini, fim = t + 1 / 30, t + 1 / 30 + durs[arq]
        for n, f in enumerate(faixas):
            if f <= ini:
                faixas[n] = fim
                break
        else:
            faixas.append(fim)
            n = len(faixas) - 1
        sons.append(
            f'      <audio id="{sid}" class="clip" src="assets/sfx/{arq}" data-start="{ini:.3f}" data-duration="{durs[arq]}" '
            f'data-volume="{vol}" data-track-index="{5 + n}"></audio>'
        )

    # abertura
    som("s-ab-pop", POP, 0.4, 0.3)  # logo
    som("s-ab-pop2", POP, 0.95, 0.25)  # título
    # passos
    for i, p in enumerate(cfg["passos"][1:], 1):
        som(f"s-passo{i}", POP, t_tela + p["t"], 0.22)
    # marcas: clique de mouse nos cliques, pop nas setas e confirmações
    for i, m in enumerate(cfg["marcas"], 1):
        if m["tipo"] == "clique":
            som(f"s-m{i}", CLIQUE, t_tela + m["t"], 0.45)
        else:
            som(f"s-m{i}", POP, t_tela + m["t"], 0.3)
    for i, a in enumerate(cfg["avisos"], 1):
        som(f"s-av{i}", POP, t_tela + a["t"], 0.3)
    # encerramento
    som("s-enc-pop", POP, t_out + 4.2, 0.3)

    sons_html = "\n".join(sons)
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #062A33; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Poppins", sans-serif; }}
      #fundo {{ position: absolute; inset: 0; {FUNDO_CSS} }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.2f}" data-width="1920" data-height="1080">
      <div id="fundo"></div>
      <div id="abertura" data-composition-id="abertura" data-composition-src="compositions/abertura.html"
        data-start="0" data-duration="{INTRO}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
      <div id="tela" data-composition-id="tela" data-composition-src="compositions/tela.html"
        data-start="{t_tela}" data-duration="{dur_tela}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
      <div id="encerramento" data-composition-id="encerramento" data-composition-src="compositions/encerramento.html"
        data-start="{t_out}" data-duration="{OUTRO}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{sons_html}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def gerar_abertura(cfg):
    itens = "".join(
        f'<div class="ab-item" id="ab-item{i}"><span class="ab-n">{i}</span>{esc(x)}</div>'
        for i, x in enumerate(cfg["aprender"], 1)
    )
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Poppins", sans-serif; color: #fff; }}
    #ab-wrap {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
    #ab-logo {{ width: 300px; height: auto; margin-bottom: 44px; }}
    #ab-kicker {{ font-size: 28px; font-weight: 700; letter-spacing: .32em; color: {TEAL}; margin-bottom: 10px; }}
    #ab-titulo {{ font-size: 118px; font-weight: 800; line-height: 1.02; letter-spacing: -.02em; text-align: center; }}
    #ab-titulo b {{ color: {TEAL}; font-weight: 800; }}
    #ab-sub {{ margin-top: 22px; font-size: 34px; font-weight: 500; color: rgba(255,255,255,.78); }}
    #ab-itens {{ margin-top: 46px; display: flex; gap: 22px; }}
    .ab-item {{ display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 600;
      padding: 14px 26px 14px 14px; border-radius: 999px; background: rgba(255,255,255,.08); border: 2px solid rgba(34,191,196,.45); }}
    .ab-n {{ width: 48px; height: 48px; border-radius: 50%; background: {CORAL_ESCURO}; display: flex; align-items: center; justify-content: center;
      font-size: 28px; font-weight: 800; }}
  </style>
  <div id="root" data-composition-id="abertura" data-width="1920" data-height="1080">
    <div id="ab-wrap">
      <img id="ab-logo" src="assets/logo-care-recortada.png" alt="CARE" />
      <div id="ab-kicker">TREINAMENTO INTERNO</div>
      <div id="ab-titulo">{esc(cfg["titulo_linha1"])} <b>{esc(cfg["titulo_destaque"])}</b></div>
      <div id="ab-sub">{esc(cfg["subtitulo"])}</div>
      <div id="ab-itens">{itens}</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#ab-logo", {{ opacity: 0, scale: 0.4, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "back.out(1.6)" }}, 0.15);
    tl.fromTo("#ab-kicker", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.75);
    tl.fromTo("#ab-titulo", {{ opacity: 0, scale: 0.85, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "back.out(1.4)" }}, 0.95);
    tl.fromTo("#ab-sub", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power4.out" }}, 1.5);
    tl.fromTo(".ab-item", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out", stagger: 0.12 }}, 1.9);
    tl.to("#ab-wrap", {{ opacity: 0, scale: 1.06, filter: "blur(12px)", duration: 0.45, ease: "power3.in" }}, {INTRO - 0.5});
    window.__timelines["abertura"] = tl;
  </script>
</template>
"""


def gerar_encerramento(cfg):
    passos = cfg["passos"][1:]
    itens = "".join(
        f'<div class="enc-item" id="enc-item{i}"><span class="enc-n">{i}</span>{esc(p["titulo"])}</div>'
        for i, p in enumerate(passos, 1)
    )
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Poppins", sans-serif; color: #fff; }}
    #enc-resumo {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
    #enc-chip {{ font-size: 28px; font-weight: 800; letter-spacing: .3em; color: {TEAL}; margin-bottom: 18px; }}
    #enc-tit {{ font-size: 76px; font-weight: 800; margin-bottom: 50px; }}
    #enc-tit b {{ color: {TEAL}; }}
    #enc-lista {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px 60px; }}
    .enc-item {{ display: flex; align-items: center; gap: 18px; font-size: 32px; font-weight: 600; width: 700px; }}
    .enc-n {{ flex: none; width: 54px; height: 54px; border-radius: 50%; background: {CORAL_ESCURO}; display: flex; align-items: center;
      justify-content: center; font-size: 28px; font-weight: 800; }}
    #enc-final {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
    #enc-logo {{ width: 380px; height: auto; margin-bottom: 50px; }}
    #enc-contato {{ font-size: 52px; font-weight: 800; }}
    #enc-bom {{ margin-top: 16px; font-size: 34px; font-weight: 500; color: rgba(255,255,255,.75); }}
  </style>
  <div id="root" data-composition-id="encerramento" data-width="1920" data-height="1080">
    <div id="enc-resumo">
      <div id="enc-chip">RESUMO</div>
      <div id="enc-tit">{esc(cfg["titulo_linha1"])} <b>{esc(cfg["titulo_destaque"])}</b></div>
      <div id="enc-lista">{itens}</div>
    </div>
    <div id="enc-final">
      <img id="enc-logo" src="assets/logo-care-recortada.png" alt="CARE" />
      <div id="enc-contato">{esc(cfg["contato_final"])}</div>
      <div id="enc-bom">Bom trabalho!</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#enc-chip", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.1);
    tl.fromTo("#enc-tit", {{ opacity: 0, scale: 0.9, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.4)" }}, 0.25);
    tl.fromTo(".enc-item", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out", stagger: 0.08 }}, 0.6);
    tl.to("#enc-resumo", {{ opacity: 0, filter: "blur(10px)", duration: 0.25, ease: "power3.in" }}, 3.95);
    tl.fromTo("#enc-final", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, 4.15);
    tl.fromTo("#enc-logo", {{ opacity: 0, scale: 0.4, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "back.out(1.6)" }}, 4.2);
    tl.fromTo("#enc-contato", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 4.6);
    tl.fromTo("#enc-bom", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 4.9);
    window.__timelines["encerramento"] = tl;
  </script>
</template>
"""


def gerar_tela(cfg):
    fw, fh = cfg["fonte_largura"], cfg["fonte_altura"]
    dur = cfg["duracao_tela"]
    k = min(CARD_W / fw, CARD_H_MAX / fh)  # escala da tela-fonte para o cartão (cabe em qualquer proporção)
    card_w = round(fw * k)
    card_h = round(fh * k)
    card_x = round((W - card_w) / 2)
    zooms = cfg["zooms"]
    passos = cfg["passos"]
    faixa = cfg.get("faixa_legenda", 0)  # altura (px da fonte) da legenda gravada no rodapé

    # ---- cabeçalhos dos passos (faixa superior)
    cab_html, cab_js = [], []
    for i, p in enumerate(passos):
        fim = passos[i + 1]["t"] if i + 1 < len(passos) else dur
        pid = f"cab{i}"
        cab_html.append(
            f'<div id="{pid}" class="clip cab" data-start="{p["t"]}" data-duration="{fim - p["t"]:.2f}" data-track-index="2">'
            f'<div class="cab-in" id="{pid}-in"><span class="cab-chip">{esc(p["chip"])}</span>'
            f'<span class="cab-tit">{esc(p["titulo"])}</span></div></div>'
        )
        cab_js.append(
            f'tl.fromTo("#{pid}-in", {{ opacity: 0, x: -40, filter: "blur(8px)" }}, '
            f'{{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }}, {p["t"] + 0.05:.2f});'
        )
        if i + 1 < len(passos):
            cab_js.append(
                f'tl.to("#{pid}-in", {{ opacity: 0, filter: "blur(6px)", duration: 0.18, ease: "power2.in" }}, {fim - 0.2:.2f});'
            )

    # ---- marcas (dentro da câmera, em pixels da tela-fonte)
    mk_html, mk_js = [], []
    for i, m in enumerate(cfg["marcas"], 1):
        z = zoom_em(zooms, m["t"])
        s = 1 / (k * z)  # 1 px final -> px da fonte
        cor = CORAL if m.get("cor") == "coral" else TEAL
        fs = 30 * s
        r = 34 * s  # raio do círculo
        bw = 4 * s
        gap = r + 12 * s
        lado = m["lado"]
        mid = f"mk{i}"
        t, d = m["t"], m["d"]
        if m["tipo"] == "seta":
            gap = 92 * s
        gap += m.get("afastar", 0)  # px da fonte: afasta o rótulo para não tampar o texto clicado
        if lado == "r":
            pos = f"left:{gap:.2f}px; top:{-fs:.2f}px; width:1000px; text-align:left;"
            dx, dy = -14 * s, 0
        elif lado == "l":
            pos = f"right:{gap:.2f}px; top:{-fs:.2f}px; width:1000px; text-align:right;"
            dx, dy = 14 * s, 0
        elif lado == "t":
            pos = f"left:-500px; bottom:{gap:.2f}px; width:1000px; text-align:center;"
            dx, dy = 0, 14 * s
        else:
            pos = f"left:-500px; top:{gap:.2f}px; width:1000px; text-align:center;"
            dx, dy = 0, -14 * s
        lbl = (
            f'<div class="lbl" id="{mid}-lbl" style="{pos}">'
            f'<span class="pill" style="font-size:{fs:.2f}px; padding:{8*s:.2f}px {18*s:.2f}px; '
            f'border-radius:{40*s:.2f}px; border:{3*s:.2f}px solid {cor}; box-shadow:0 {6*s:.2f}px {18*s:.2f}px rgba(0,0,0,.35);">'
            f"{esc(m['texto'])}</span></div>"
        )
        partes = []
        if m["tipo"] == "clique":
            partes.append(
                f'<div class="ring" id="{mid}-ring" style="left:{-r:.2f}px; top:{-r:.2f}px; width:{2*r:.2f}px; height:{2*r:.2f}px; '
                f'border:{bw:.2f}px solid {cor}; box-shadow:0 0 {14*s:.2f}px {cor}, inset 0 0 {10*s:.2f}px {cor}66;"></div>'
            )
            partes.append(
                f'<div class="ripple" id="{mid}-rip" style="left:{-r:.2f}px; top:{-r:.2f}px; width:{2*r:.2f}px; height:{2*r:.2f}px; '
                f'border:{bw*0.7:.2f}px solid {cor};"></div>'
            )
            mk_js.append(f'tl.fromTo("#{mid}-ring", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }}, {t:.2f});')
            pulsos = 1 if d < 1.7 else 2
            for pz in range(pulsos):
                tp = t + 0.3 + pz * 0.75
                mk_js.append(f'tl.fromTo("#{mid}-rip", {{ opacity: 0.9, scale: 1 }}, {{ opacity: 0, scale: 2.3, duration: 0.7, ease: "power2.out", immediateRender: false }}, {tp:.2f});')
            mk_js.append(f'tl.to("#{mid}-ring", {{ opacity: 0, scale: 0.85, duration: 0.18, ease: "power2.in" }}, {t + d - 0.2:.2f});')
        elif m["tipo"] == "seta":
            L = 70 * s
            rot = {"r": 180, "l": 0, "t": 90, "b": -90}[lado]
            if lado == "r":
                ap = f"left:{12*s:.2f}px; top:{-12*s:.2f}px;"
            elif lado == "l":
                ap = f"right:{12*s:.2f}px; top:{-12*s:.2f}px;"
            elif lado == "t":
                ap = f"left:{-L/2:.2f}px; bottom:{12*s + 35*s - 12*s:.2f}px;"
            else:
                ap = f"left:{-L/2:.2f}px; top:{12*s + 35*s - 12*s:.2f}px;"
            # seta desenhada apontando para a esquerda (rot 0 = ponta à direita do rótulo à esquerda)
            svg = (
                f'<svg width="{L:.2f}" height="{24*s:.2f}" viewBox="0 0 70 24" style="display:block; transform:rotate({rot}deg); overflow:visible">'
                f'<path d="M2 12 H56" stroke="{cor}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M48 2 L68 12 L48 22 Z" fill="{cor}"/></svg>'
            )
            partes.append(f'<div class="arrow" id="{mid}-arr" style="{ap}">{svg}</div>')
            partes.append(
                f'<div class="dot" id="{mid}-dot" style="left:{-9*s:.2f}px; top:{-9*s:.2f}px; width:{18*s:.2f}px; height:{18*s:.2f}px; '
                f'background:{cor}; box-shadow:0 0 {16*s:.2f}px {cor};"></div>'
            )
            ux, uy = {"r": (1, 0), "l": (-1, 0), "t": (0, -1), "b": (0, 1)}[lado]
            mk_js.append(f'tl.fromTo("#{mid}-dot", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {t:.2f});')
            mk_js.append(f'tl.fromTo("#{mid}-arr", {{ opacity: 0, x: {ux*30*s:.2f}, y: {uy*30*s:.2f} }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, {t:.2f});')
            nud = int((d - 0.8) // 0.9)
            for n in range(max(0, min(nud, 6))):
                tn = t + 0.6 + n * 0.9
                mk_js.append(f'tl.to("#{mid}-arr", {{ x: {ux*10*s:.2f}, y: {uy*10*s:.2f}, duration: 0.3, ease: "power2.out" }}, {tn:.2f});')
                mk_js.append(f'tl.to("#{mid}-arr", {{ x: 0, y: 0, duration: 0.35, ease: "power2.in" }}, {tn + 0.3:.2f});')
            mk_js.append(f'tl.to(["#{mid}-arr", "#{mid}-dot"], {{ opacity: 0, duration: 0.18, ease: "power2.in" }}, {t + d - 0.2:.2f});')
        else:  # ok
            R = 30 * s
            partes.append(
                f'<div class="ok" id="{mid}-ok" style="left:{-R:.2f}px; top:{-R:.2f}px; width:{2*R:.2f}px; height:{2*R:.2f}px; '
                f'background:{cor}; font-size:{36*s:.2f}px; box-shadow:0 0 {20*s:.2f}px {cor};">✓</div>'
            )
            gap = R + 12 * s
            lbl = lbl.replace(f"bottom:{r + 12*s:.2f}px", f"bottom:{gap:.2f}px").replace(f"top:{r + 12*s:.2f}px", f"top:{gap:.2f}px")
            mk_js.append(f'tl.fromTo("#{mid}-ok", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)" }}, {t:.2f});')
            mk_js.append(f'tl.to("#{mid}-ok", {{ opacity: 0, duration: 0.18, ease: "power2.in" }}, {t + d - 0.2:.2f});')
        mk_js.append(
            f'tl.fromTo("#{mid}-lbl", {{ opacity: 0, x: {dx:.2f}, y: {dy:.2f}, filter: "blur(6px)" }}, '
            f'{{ opacity: 1, x: 0, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power4.out" }}, {t + 0.1:.2f});'
        )
        mk_js.append(f'tl.to("#{mid}-lbl", {{ opacity: 0, filter: "blur(4px)", duration: 0.18, ease: "power2.in" }}, {t + d - 0.2:.2f});')
        mk_html.append(
            f'<div id="{mid}" class="clip mk" data-start="{t}" data-duration="{d}" data-track-index="3" '
            f'data-layout-allow-overlap style="left:{m["x"]}px; top:{m["y"]}px;">' + "".join(partes) + lbl + "</div>"
        )

    # ---- zoom da câmera
    cam_js = []
    for i, (t, cx, cy, z) in enumerate(zooms):
        x, y = cam_xy(cx, cy, z if z > 1 else 1, fw, fh, faixa if z > 1 else 0)
        if i == 0:
            cam_js.append(f'tl.set("#cam", {{ x: {x}, y: {y}, scale: {z}, transformOrigin: "0 0" }}, 0);')
        else:
            cam_js.append(f'tl.to("#cam", {{ x: {x}, y: {y}, scale: {z}, duration: 0.8, ease: "power2.inOut" }}, {t:.2f});')
        # faixa da legenda original (sem zoom) aparece enquanto há zoom
        if faixa:
            zant = zooms[i - 1][3] if i else 1.0
            if z > 1 and zant <= 1:
                cam_js.append(f'tl.to("#faixa", {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, {t:.2f});')
            elif z <= 1 and zant > 1:
                cam_js.append(f'tl.to("#faixa", {{ opacity: 0, duration: 0.35, ease: "power2.in" }}, {t + 0.45:.2f});')
    faixa_html = ""
    if faixa:
        faixa_html = (
            f'<div id="faixa">'
            f'<video id="faixa-video" class="clip" src="{cfg["video_legenda"]}" data-start="0" data-duration="{dur}" data-track-index="1" playsinline muted data-has-audio="false" data-volume="0"></video>'
            f'</div>'
        )

    # ---- avisos (cartões sobre a tela)
    av_html, av_js = [], []
    for i, a in enumerate(cfg["avisos"], 1):
        aid = f"av{i}"
        linhas = "".join(f'<div class="av-l">{l}</div>' for l in a["linhas"])
        av_html.append(
            f'<div id="{aid}" class="clip av" data-start="{a["t"]}" data-duration="{a["d"]}" data-track-index="4">'
            f'<div class="av-in" id="{aid}-in"><div class="av-chip">⚠ {esc(a["chip"])}</div>{linhas}</div></div>'
        )
        av_js.append(f'tl.fromTo("#{aid}-in", {{ opacity: 0, scale: 0.85, rotation: -3, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: 0.5, ease: "back.out(1.5)" }}, {a["t"]:.2f});')
        av_js.append(f'tl.fromTo("#{aid}-in .av-l", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "expo.out", stagger: 0.35 }}, {a["t"] + 0.35:.2f});')
        av_js.append(f'tl.to("#{aid}-in", {{ opacity: 0, x: -60, filter: "blur(8px)", duration: 0.3, ease: "power3.in" }}, {a["t"] + a["d"] - 0.32:.2f});')

    # marcas de progresso por passo
    ticks = "".join(
        f'<div class="tick" style="left:{p["t"] / dur * card_w:.1f}px"></div>' for p in passos[1:]
    )

    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Poppins", sans-serif; color: #fff; }}
    #card {{ position: absolute; left: {card_x}px; top: {CARD_Y}px; width: {card_w}px; height: {card_h}px; }}
    #card-in {{ position: absolute; inset: 0; border-radius: 22px; overflow: hidden; background: #fff;
      box-shadow: 0 30px 80px rgba(0,0,0,.55), 0 0 0 3px rgba(34,191,196,.55); }}
    #stage {{ position: absolute; left: 0; top: 0; width: {fw}px; height: {fh}px; transform-origin: 0 0; transform: scale({k:.6f}); }}
    #cam {{ position: absolute; left: 0; top: 0; width: {fw}px; height: {fh}px; }}
    #tela-video {{ position: absolute; left: 0; top: 0; width: {fw}px; height: {fh}px; object-fit: fill; }}
    #faixa {{ position: absolute; left: 0; bottom: 0; width: {card_w}px; height: {faixa * k:.2f}px; overflow: hidden; opacity: 0;
      border-top: 3px solid rgba(34,191,196,.85); box-shadow: 0 -10px 24px rgba(0,0,0,.25); }}
    #faixa-video {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: fill; }}
    .mk {{ position: absolute; width: 0; height: 0; }}
    .ring, .ripple, .dot, .ok {{ position: absolute; border-radius: 50%; }}
    .ring {{ background: rgba(34,191,196,.10); }}
    .ok {{ display: flex; align-items: center; justify-content: center; color: {NAVY}; font-weight: 800; }}
    .arrow {{ position: absolute; }}
    .lbl {{ position: absolute; white-space: nowrap; }}
    .pill {{ display: inline-block; background: rgba(6,42,51,.94); color: #fff; font-weight: 700; line-height: 1.25; }}
    .cab {{ position: absolute; left: {CARD_X}px; top: 44px; height: 80px; width: 1300px; }}
    .cab-in {{ display: flex; align-items: center; gap: 22px; height: 80px; }}
    .cab-chip {{ font-size: 28px; font-weight: 800; letter-spacing: .14em; background: {CORAL_ESCURO}; color: #fff; padding: 10px 22px; border-radius: 999px; }}
    .cab-tit {{ font-size: 46px; font-weight: 700; letter-spacing: -.01em; }}
    #logo {{ position: absolute; right: {CARD_X}px; top: 30px; height: 104px; width: auto; }}
    .av {{ position: absolute; left: 170px; top: 200px; width: 900px; }}
    .av-in {{ background: rgba(6,42,51,.95); border: 3px solid {CORAL}; border-radius: 26px; padding: 30px 38px;
      box-shadow: 0 24px 60px rgba(0,0,0,.5); }}
    .av-chip {{ display: inline-block; font-size: 28px; font-weight: 800; letter-spacing: .12em; background: {CORAL_ESCURO}; padding: 8px 18px; border-radius: 999px; margin-bottom: 16px; }}
    .av-l {{ font-size: 34px; font-weight: 500; line-height: 1.4; }}
    .av-l b {{ color: {TEAL}; font-weight: 800; }}
    #prog {{ position: absolute; left: {card_x}px; top: {CARD_Y + card_h + 14}px; width: {card_w}px; height: 6px; border-radius: 3px; background: rgba(255,255,255,.12); }}
    #prog-bar {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; border-radius: 3px; background: {TEAL}; transform-origin: 0 50%; }}
    .tick {{ position: absolute; top: -3px; width: 4px; height: 12px; border-radius: 2px; background: {CORAL}; }}
  </style>
  <div id="root" data-composition-id="tela" data-width="1920" data-height="1080">
    <img id="logo" src="assets/logo-care-recortada.png" alt="CARE" />
    {"".join(cab_html)}
    <div id="card"><div id="card-in"><div id="stage"><div id="cam">
      <video id="tela-video" class="clip" src="{cfg["video"]}" data-start="0" data-duration="{dur}" data-track-index="0" playsinline data-has-audio="true" data-volume="1"></video>
      {"".join(mk_html)}
    </div></div>{faixa_html}</div></div>
    <div id="prog"><div id="prog-bar"></div>{ticks}</div>
    {"".join(av_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#card", {{ opacity: 0, scale: 0.92, filter: "blur(12px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }}, 0);
    tl.fromTo("#logo", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)" }}, 0.2);
    tl.fromTo("#prog-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
    {chr(10).join("    " + l for l in cam_js).strip()}
    {chr(10).join("    " + l for l in cab_js).strip()}
    {chr(10).join("    " + l for l in mk_js).strip()}
    {chr(10).join("    " + l for l in av_js).strip()}
    tl.to(["#card", "#logo", "#prog"], {{ opacity: 0, filter: "blur(10px)", duration: 0.45, ease: "power3.in" }}, {dur - 0.5:.2f});
    window.__timelines["tela"] = tl;
  </script>
</template>
"""


def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    dur = cfg["duracao_tela"]
    arquivos = {
        "index.html": gerar_index(cfg, dur),
        "compositions/abertura.html": gerar_abertura(cfg),
        "compositions/tela.html": gerar_tela(cfg),
        "compositions/encerramento.html": gerar_encerramento(cfg),
    }
    for nome, txt in arquivos.items():
        with open(os.path.join(out, nome), "w", encoding="utf-8") as f:
            f.write(txt)
        print("gerado:", nome)
    print(f"duração total: {INTRO + dur + OUTRO:.1f} s")


if __name__ == "__main__":
    main()
