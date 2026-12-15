"""Vídeo-base genérico: python3 -I base2.py bruto.mov segs.json base.mp4 still.jpg pasta_trechos"""
import json, os, subprocess, sys

SRC, CFG, OUT, STILL, WORK = sys.argv[1:6]
cfg = json.load(open(CFG))
os.makedirs(WORK, exist_ok=True)

def run(args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-threads", "2"] + args, check=True)

tr = json.loads(subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
     "-of", "json", SRC], capture_output=True, text=True, check=True).stdout)["streams"][0]
hdr = tr.get("color_transfer") in ("arib-std-b67", "smpte2084")
tonemap = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,") if hdr else ""
grade = cfg["grade"]
print("HDR" if hdr else "SDR")

lista = []
for i, (a, b, z, yf, _nota) in enumerate(cfg["segs"]):
    crop = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{yf}," if z != 1 else ""
    d = b - a
    seg = os.path.join(WORK, f"seg{i:02d}.mp4")
    run(["-ss", f"{a}", "-t", f"{d}", "-i", SRC,
         "-vf", f"{tonemap}{crop}scale=1080:1920,setsar=1,fps=30,{grade},format=yuv420p",
         "-af", f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.3f}:d=0.03",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-g", "15",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", seg])
    lista.append(f"file '{seg}'")
    print(f"trecho {i + 1}/{len(cfg['segs'])} ok")

with open(os.path.join(WORK, "lista.txt"), "w") as f:
    f.write("\n".join(lista) + "\n")
run(["-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "lista.txt"),
     "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-g", "15",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
run(["-ss", str(cfg["still_at"]), "-i", SRC, "-vf", f"{tonemap}scale=720:-2,{grade}",
     "-frames:v", "1", "-q:v", "3", STILL])
print(f"base pronta: {OUT} ({sum(s[1] - s[0] for s in cfg['segs']):.2f}s)")
