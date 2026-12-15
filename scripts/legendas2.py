"""Legenda palavra a palavra: python3 -I legendas2.py audio.json segs.json saida.html"""
import html, json, sys

TRANSCRIPT, CFG, OUT = sys.argv[1:4]
cfg = json.load(open(CFG))
segs = [(s[0], s[1]) for s in cfg["segs"]]
fix = {round(float(k), 2): v for k, v in cfg.get("fix_at", {}).items()}
hide = cfg.get("hide", [])
color = cfg.get("caption_color", "#ffffff")
DUR = round(sum(b - a for a, b in segs) - 0.05, 2)

words = [w for s in json.load(open(TRANSCRIPT))["segments"] for w in s["words"]]
items, pos = [], 0.0
for a, b in segs:
    for w in words:
        if a <= w["start"] < b - 0.05:
            t = fix.get(round(w["start"], 2), w["word"].strip())
            items.append([t, w["start"] - a + pos, min(w["end"], b) - a + pos])
    pos += b - a

spans = []
for i, (t, s, e) in enumerate(items):
    s = max(s, 0.1)
    if any(h0 <= s < h1 for h0, h1 in hide):
        continue
    nxt = items[i + 1][1] if i + 1 < len(items) else DUR
    end = min(max(e + 0.12, s + 0.18), nxt, e + 0.35, DUR)
    for h0, h1 in hide:
        if s < h0 < end:
            end = h0
    if end - s < 0.08:
        continue
    spans.append((f"w{i}", t, round(s, 3), round(end - s, 3)))

el = "\n".join(
    f'    <div id="{i}" class="clip cap" data-start="{s}" data-duration="{d}"><span>{html.escape(t)}</span></div>'
    for i, t, s, d in spans)
anim = "\n".join(
    f'    tl.fromTo("#{i} span", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.1, ease: "back.out(3)" }}, {s});'
    for i, t, s, d in spans)

open(OUT, "w").write(f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .cap {{ position: absolute; left: 0; top: 1110px; width: 1080px; height: 130px; text-align: center; overflow: visible; }}
    .cap span {{
      display: inline-block; font-family: "Poppins", sans-serif; font-weight: 800; font-size: 68px;
      color: {color}; line-height: 130px;
      -webkit-text-stroke: 5px rgba(0,0,0,.7); paint-order: stroke fill;
      text-shadow: 0 4px 18px rgba(0,0,0,.6);
    }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="1080" data-height="1920">
{el}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{anim}
    window.__timelines["legendas"] = tl;
  </script>
</template>
""")
print(f"{len(spans)} palavras em {OUT} (duração {DUR}s)")
