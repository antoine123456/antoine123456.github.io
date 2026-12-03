"""Drives a real ankiterm --dry session in a pseudo-terminal and records its output with timings (#297).

The answers are looked up in grammaire.json / vocabulaire.json from the card on screen;
PLAN says what to do on each card: ok, miss (a wrong ending, then the right one), tab, stats, q.

    pip install pyte pillow
    COLS=112 ROWS=24 python3 docs/demo/record.py /tmp/rec.json Grammaire --tag terminaison --dry
    python3 docs/demo/render.py /tmp/rec.json docs/ankiterm-demo.gif
"""
import os, pty, sys, time, select, json, re, fcntl, termios, struct, html
import pyte

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLS, ROWS = int(os.environ.get("COLS", 78)), int(os.environ.get("ROWS", 22))
ARGS = sys.argv[2:]
OUT = sys.argv[1]
PLAN = json.loads(os.environ.get("PLAN", '["ok","miss","ok","tab","stats","ok","ok","q"]'))

def plain(h):
    h = re.sub(r"<br\s*/?>", "\n", h); h = re.sub(r"<[^>]+>", "", h)
    return [l.strip() for l in html.unescape(h).split("\n") if l.strip()]

cards = []
for f in ("grammaire.json", "vocabulaire.json"):
    for d in json.load(open(os.path.join(REPO, f)))["decks"]:
        for c in d["cards"]:
            cards.append((plain(c["question"]), c.get("words") or [c.get("answer")]))

def answer_for(lines):
    best = None
    for q, w in cards:
        if len(q) <= len(lines) and all(a in b for a, b in zip(q, lines[-len(q):])):
            if best is None or len(q) > len(best[0]):
                best = (q, w)
    return " ".join(best[1]) if best else None

pid, fd = pty.fork()
if pid == 0:
    os.chdir(REPO)
    os.environ.update(TERM="xterm-256color", COLUMNS=str(COLS), LINES=str(ROWS))
    os.execvp("python3", ["python3", "trainer.py"] + ARGS)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
screen = pyte.Screen(COLS, 400); stream = pyte.ByteStream(screen)
events, t0, last_out = [], time.time(), time.time()
def now(): return round(time.time() - t0, 3)
def pump(timeout):
    global last_out
    r, _, _ = select.select([fd], [], [], timeout)
    if r:
        try: b = os.read(fd, 65536)
        except OSError: return False
        if not b: return False
        events.append([now(), "o", b.decode("utf-8", "replace")]); stream.feed(b); last_out = time.time()
    return True
def lines():
    ls = [screen.display[i].rstrip() for i in range(screen.cursor.y + 1)]
    return [l for l in ls if l.strip()]
def wait_idle(idle=0.6, limit=40):
    end = time.time() + limit
    while time.time() < end:
        if not pump(0.05): return False
        if time.time() - last_out > idle: return True
    return True
def type_(s, per=0.11, enter=True):
    time.sleep(0.5)
    for ch in s:
        os.write(fd, ch.encode()); t1 = time.time(); pump(per)
        while time.time() - t1 < per: pump(per - (time.time() - t1))
    if enter:
        time.sleep(0.35); os.write(fd, b"\r")
step = 0
alive = wait_idle(1.5)
while alive and step < len(PLAN):
    ls = lines(); cur = ls[-1] if ls else ""
    if "Entrée = suivante" in cur or cur.strip().endswith("Entrée = suivante ·") :
        type_(""); alive = wait_idle(); continue
    if "›" not in cur:
        alive = wait_idle(); 
        if "›" not in (lines() or [""])[-1] and "Entrée" not in (lines() or [""])[-1]:
            break
        continue
    q = [l for l in ls[:-1]][-3:]
    ans = answer_for([re.sub(r"\s+·\s+(vue il y a.*|nouvelle)$", "", l).strip() for l in q])
    act = PLAN[step]; step += 1
    if act == "ok":
        type_(ans or "?")
    elif act == "miss":
        m = {"é": "á", "á": "é", "e": "a", "a": "e", "i": "e"}
        k = next((i for i, ch in enumerate(ans or "") if ch in m), None)
        wrong = ans[:k] + m[ans[k]] + ans[k + 1:] if k is not None else (ans or "") + "s"
        type_(wrong); wait_idle(); type_(ans or "?")
    elif act == "tab":
        type_("tab"); wait_idle(1.2); time.sleep(1.5); type_(ans or "?")
    elif act == "stats":
        type_(":s"); wait_idle(); type_(ans or "?")
    elif act == "q":
        type_("q")
    alive = wait_idle()
time.sleep(0.3); pump(1)
json.dump({"cols": COLS, "rows": ROWS, "events": events}, open(OUT, "w"), ensure_ascii=False)
print("\n".join(lines()[-60:]))
