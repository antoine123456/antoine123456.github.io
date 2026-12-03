"""Replays a recording of record.py into a pyte screen and writes an animated GIF (Menlo, dark theme, macOS fonts) — usage in record.py."""
import json, sys
import pyte
from PIL import Image, ImageDraw, ImageFont

rec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
COLS, ROWS = rec["cols"], rec["rows"]
CMD = "ankiterm Grammaire --tag terminaison --dry"
FS, PAD = 15, 14
mono = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FS, index=0)
bold = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FS, index=1)
sym = ImageFont.truetype("/System/Library/Fonts/Apple Symbols.ttf", FS)
CW = round(mono.getlength("M")); LH = round(FS * 1.45)
TOP = 30  # window bar
W, H = PAD * 2 + CW * COLS, TOP + PAD * 2 + LH * ROWS
BG, FG = (24, 24, 27), (212, 212, 216)
PAL = {"default": FG, "brightblack": (130, 133, 140), "red": (230, 96, 100), "green": (152, 195, 121),
       "yellow": (229, 192, 123), "blue": (97, 175, 239), "cyan": (86, 182, 194), "white": FG, "black": BG,
       "magenta": (198, 120, 221)}
NO_MENLO = set()

def frame(screen):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, TOP - 6], fill=(38, 38, 42))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([PAD + i * 20, 8, PAD + i * 20 + 12, 20], fill=c)
    d.text((W / 2, 14), "ankiterm", fill=(150, 150, 155), font=mono, anchor="mm")
    for y in range(ROWS):
        row = screen.buffer[y]
        for x in range(COLS):
            ch = row[x]
            if ch.data in (" ", ""):
                continue
            col = PAL.get(ch.fg, FG) if not ch.fg.startswith(("#",)) else FG
            f = sym if ch.data in NO_MENLO else (bold if ch.bold else mono)
            d.text((PAD + x * CW, TOP + PAD + y * LH), ch.data, fill=col, font=f)
    c = screen.cursor
    if not c.hidden:
        d.rectangle([PAD + c.x * CW, TOP + PAD + c.y * LH + 2, PAD + c.x * CW + CW - 1, TOP + PAD + (c.y + 1) * LH - 2], fill=(160, 160, 165))
    return im

screen = pyte.Screen(COLS, ROWS); st = pyte.Stream(screen)
frames, durs = [], []
def snap(ms):
    frames.append(frame(screen)); durs.append(int(ms))

# the shell prompt, typed
st.feed("\x1b[32m~\x1b[0m $ "); snap(700)
for ch in CMD:
    st.feed(ch); snap(55)
snap(400); st.feed("\r\n")
ev = rec["events"]
for i, (t, _, data) in enumerate(ev):
    st.feed(data.replace("\x1b[2m", "\x1b[90m"))
    nxt = ev[i + 1][0] if i + 1 < len(ev) else t + 3
    gap = (nxt - t) * 1000
    long_ = "tableau" in data or "yo " in data
    gap = min(gap, 2600 if long_ else 1300)
    if gap < 25 and i + 1 < len(ev):
        continue  # merged into the next frame
    snap(max(gap, 40))
durs[-1] = 3500
# drop identical consecutive frames
F, D = [frames[0]], [durs[0]]
for f, dd in zip(frames[1:], durs[1:]):
    if f.tobytes() == F[-1].tobytes():
        D[-1] += dd
    else:
        F.append(f); D.append(dd)
cols = [BG, (38, 38, 42), (150, 150, 155), (160, 160, 165), (255, 95, 86), (255, 189, 46), (39, 201, 63)] + list(dict.fromkeys(PAL.values()))
pl = []
for c in cols:
    for k in range(1, 11):
        a = k / 10; pl.append(tuple(round(BG[n] * (1 - a) + c[n] * a) for n in range(3)))
pl = list(dict.fromkeys([BG] + pl))[:256]
ref = Image.new("P", (1, 1)); ref.putpalette([v for c in pl for v in c] + [0] * (768 - 3 * len(pl)))
pal = [f.quantize(palette=ref, dither=Image.Dither.NONE) for f in F]
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=D, loop=0, optimize=True, disposal=1)
print(len(F), "frames,", round(sum(D) / 1000, 1), "s")
