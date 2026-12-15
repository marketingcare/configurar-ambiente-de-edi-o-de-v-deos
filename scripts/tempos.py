"""Lista cada palavra com o tempo no vídeo editado: python3 -I tempos.py audio.json segs.json"""
import json, sys

cfg = json.load(open(sys.argv[2]))
segs = [(s[0], s[1]) for s in cfg["segs"]]
words = [w for s in json.load(open(sys.argv[1]))["segments"] for w in s["words"]]
pos = 0.0
for n, (a, b) in enumerate(segs, 1):
    linha = []
    for w in words:
        if a <= w["start"] < b - 0.05:
            linha.append(f'{w["start"] - a + pos:.2f}-{min(w["end"], b) - a + pos:.2f} {w["word"].strip()}')
    print(f"--- seg {n} ({pos:.2f}-{pos + b - a:.2f})")
    print("\n".join(linha))
    pos += b - a
