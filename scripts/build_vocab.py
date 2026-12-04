#!/usr/bin/env python3
"""
build_vocab.py — Paquet « Vocabulaire espagnol » façon Refold Mandarin (#71).

Une note par mot / expression du paquet espagnol (default.json), sans les
cartes-phrases, classées par fréquence d'usage (liste es_50k, comme le
« Refold 1k ») :
  - mot espagnol, sens français, nature / genre (enrich_es.py) ;
  - phrase d'exemple tirée des cartes-phrases du paquet + traduction ;
  - audio du mot et de la phrase : les enregistrements du paquet espagnol ;
  - image (noms communs) : l'image principale de l'objet sur Wikidata
    (propriété P18), en lien vers Wikimedia — rien à héberger ; sinon,
    comme Refold qui illustre la phrase, l'image d'un autre nom de la
    phrase d'exemple (« el cliente siempre tiene razón » → cliente).

Sorties :
  vocabulaire.json            paquet inclus dans l'appli (cartes compactes,
                              rendues à l'affichage)
  Vocabulaire espagnol.apkg   à importer dans Anki (mêmes ids de cartes que
                              l'appli, pour ankisync)
  .cache/images_review.html   planche des images pour les vérifier

Usage :
    trainervenv/bin/python scripts/build_vocab.py           (le paquet 'anki' sert à l'apkg)
Caches (.cache/, ignoré par git) : liste de fréquences, recherches Wikidata.
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(SCRIPTS)  # the repo: this file is in scripts/
CACHE = os.path.join(HERE, ".cache")
FREQ_URL = "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/es/es_50k.txt"
# Wikimedia demande un User-Agent qui permet de contacter l'auteur.
UA = {"User-Agent": "anki-trainer-vocab/1.0 (https://github.com/antoine123456/antoine123456.github.io)"}
DECK_NAME = "🇪🇸 Vocabulaire espagnol"
# Frequency levels (#93): sub-decks « Niveau N », chained like Espagnol 1…7
# (a level opens when 80 % of the previous one is learnt; « Je connais déjà
# ce niveau » in the app marks it learnt). Upper bound of each level's rank.
LEVELS = [100, 250, 500, 1000, None]


def level_of(rank):
    for n, top in enumerate(LEVELS, 1):
        if top is None or rank <= top:
            return n


def level_deck(n, lang="fr"):
    lo = 1 if n == 1 else LEVELS[n - 2] + 1
    L = LANGS[lang]
    return f"{L['deck']}::{L['level']} {n}", lo, LEVELS[n - 1]


# Same deck in other languages (#109): the Spanish words, sounds, images and
# levels stay; meaning, sentence translation and word class come from
# vocab_<lang>.tsv (key, meaning, sentence translation).
LANGS = {
    "fr": {"deck": DECK_NAME, "level": "Niveau", "source": "Vocabulaire espagnol", "json": "vocabulaire.json",
           "apkg": "Vocabulaire espagnol.apkg", "model": "Vocabulaire espagnol (Refold)", "id_base": 1_100_000_000_000,
           "deck_id": "vocab-es"},
    "it": {"deck": "🇪🇸 Vocabolario spagnolo", "level": "Livello", "source": "Vocabolario spagnolo (italiano)",
           "json": "vocabolario.json", "apkg": "Vocabolario spagnolo.apkg", "model": "Vocabolario spagnolo (Refold)",
           "id_base": 1_101_000_000_000, "deck_id": "vocab-es-it", "tsv": "vocab_it.tsv",
           "pos": {"nom masculin": "sostantivo maschile", "nom féminin": "sostantivo femminile",
                   "nom masculin pluriel": "sostantivo maschile plurale", "nom féminin pluriel": "sostantivo femminile plurale",
                   "verbe": "verbo"}},
}


# Cards fixed by hand (flagged 🚩 in the app, #155), by Spanish word:
# fr = meaning (« ; » between meanings), n / nit = a note on the back (fr / it).
OVERRIDES = {
    "bien": {"fr": "bien; super !"},
    # 🚩 cards reviewed after ankisync (#200): « ne… plus » first, a simpler sentence
    "ya no": {"fr": "ne… plus; plus maintenant",
              "n": "ya no = ce qui était vrai ne l'est plus.",
              "nit": "ya no = ciò che era vero non lo è più.",
              "s": "<b>ya no</b> vivo aquí", "sf": "je n'habite plus ici", "sit": "non abito più qui"},
    "aquí está": {"fr": "voici"},  # « c'est ici » was too literal (#200)
    # Pending (#231): alguna vez = une fois / déjà, never « jamais »; tanto = tant too
    "alguna vez": {"fr": "une fois; déjà"},
    "tanto": {"fr": "tellement; tant"},
    # « manera » made even (P9, #275): « dans quel sens ? » was wrong for de qué manera
    "de qué manera": {"fr": "de quelle manière ?; comment ?"},
    "de alguna manera": {"fr": "d'une certaine façon; d'une manière ou d'une autre"},
    "más": {"img": "https://commons.wikimedia.org/wiki/Special:FilePath/%22wow%22_price_tag.jpg?width=500"},  # a price tag, for « más barato » (#200)
    "algún (alguna)": {"fr": "quelque",
                       "n": "algún devant un nom masculin (algún día = un jour), alguna au féminin ; au pluriel algunos / algunas = quelques. Dans une question : un (¿tienes algún libro? = tu as un livre ?).",
                       "nit": "algún davanti a un nome maschile (algún día = un giorno), alguna al femminile; al plurale algunos / algunas = alcuni / alcune. In una domanda: un (¿tienes algún libro? = hai un libro?)."},
}
# Labels to study them apart from the home page (« Idées vocabulaire », #161).
FAUX_AMIS = {"presumir", "proporcionar", "gracioso", "embarazada", "éxito", "largo", "contestar"}
# « mon petit carnet » (#274): the expressions Antoine picked up himself (idee.md @monpetitcarnet),
# a tag to study them apart — French deck only
CARNET = {"lo que sea", "me pongo a ello"}
LIAISON = {"entonces", "sin embargo", "además", "así que", "aunque", "pues", "al final", "mientras"}

# Grammar, not vocabulary: already in the Grammaire deck (#155). Left out
# without shifting the other cards' ids (each keeps its rank).
EXCLUDE = {"debería", "estos (estas)", "este (esto; esta)"}
EXCLUDE_TOKS = None  # filled in main(), once toks is imported


def typed(meaning, comma=False):
    """(words, sep, notes) to type for a meaning (senses.py): every meaning, a
    « / » between them (#154), when they are short (4 words in all); else only
    the first (#88) — split at « ; » (and « , » when comma). A note in brackets
    is shown in grey after the boxes, not typed (#173)."""
    from senses import split_answer
    w, sep, notes = split_answer(meaning)
    if sep and len(w) <= 4:
        return w, sep, notes
    first = re.split(r"\s*[;,]\s*" if comma else r"\s*;\s*", meaning)[0].strip()
    note = re.search(r"\([^)]*\)\s*$", meaning)
    if note and note.group(0).strip() not in first:
        first += " " + note.group(0).strip()
    w, _, notes = split_answer(first, senses=False)
    return w, [], notes


def typed_meanings(meaning):  # kept for older callers
    w, sep, _ = typed(meaning)
    return (w, sep) if sep else (None, None)


def words_to_type(meaning):  # kept for older callers
    return typed(meaning, comma=True)[0]


# Generated example sentences (#68) for the words the Spanish deck gives none:
# vocab_phrases.tsv (key, sentence es, fr, it). The word is put in bold —
# the whole expression if it appears as is, else the first word of the
# sentence sharing its stem (lista for listo, matan for matar).
def generated_sentences():
    rows = {}
    path = os.path.join(SCRIPTS, "vocab_phrases.tsv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                p = line.rstrip("\n").split("\t")
                rows[int(p[0])] = p[1:4]
    return rows


def _fold(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def bold_word(sentence, es):
    # Folding keeps one character per letter, so positions match the original.
    fs = _fold(sentence)
    core = _fold(re.sub(r"^(el|la|los|las|un|una|lo)\s+", "", es.strip(), flags=re.I))
    forms = [f for f in re.split(r"[;,/]\s*|\s{2,}", core) if f.strip()] or [core]
    for f in forms:
        m = re.search(r"(?<!\w)" + re.escape(f.strip()) + r"(?!\w)", fs)
        if m:
            break
    else:
        m = None
        variants = [v for v in re.split(r"[\s;,/]+", core) if len(v) >= 2]
        for t in re.finditer(r"\w+", fs):
            if any(t.group() == v or (len(v) >= 4 and t.group().startswith(v[:max(3, len(v) - 2)])) for v in variants):
                m = t
                break
    if not m:
        return html.escape(sentence)
    a, b = m.span()
    return html.escape(sentence[:a]) + "<b>" + html.escape(sentence[a:b]) + "</b>" + html.escape(sentence[b:])


def translated(cards, lang):
    """A copy of the deck's cards in another language (#109)."""
    L = LANGS[lang]
    rows = {}
    with open(os.path.join(SCRIPTS, L["tsv"]), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            p = line.rstrip("\n").split("\t")
            rows[int(p[0])] = p[1:]
    out = []
    for c in cards:
        r = rows.get(c["key"])
        if not r:
            continue
        t = dict(c, id=str(L["id_base"] + int(c["id"]) - ID_BASE), fr=r[0], answer=html.escape(r[0]), words=typed(r[0], comma=True)[0])
        if c.get("pos"):
            t["pos"] = L["pos"].get(c["pos"], c["pos"])
        if c.get("sg") or c.get("sit"):  # generated, or an OVERRIDES sentence (#200)
            t["sf"] = c.get("sit", "")
        elif c.get("s"):
            t["sf"] = r[1] if len(r) > 1 else ""
        t.pop("sit", None)
        t.pop("sep", None)  # the Italian meaning: its own words
        t.pop("notes", None)
        _, it_sep, it_notes = typed(r[0], comma=True)
        if it_sep: t["sep"] = it_sep
        if it_notes: t["notes"] = it_notes
        if c.get("n"):
            t["n"] = c.get("nit") or ""
        t.pop("nit", None)
        out.append(t)
    return out


def deck_json(cards, lang):
    """Levels by « lvl » (frequency), each sorted by frequency rank; « range » =
    the words' positions in the whole deck (the frequent words of #161 included)."""
    L = LANGS[lang]
    decks, pos = [], 0
    for n in range(1, len(LEVELS) + 1):
        cs = sorted((c for c in cards if c["lvl"] == n), key=lambda c: c["_r"])
        decks.append({"id": f"{L['deck_id']}-{n}", "name": level_deck(n, lang)[0], "skippable": True,
                      "range": [pos + 1, pos + len(cs)],
                      "cards": [{k: v for k, v in c.items() if k not in ("lvl", "_r")} for c in cs]})
        pos += len(cs)
    return {"version": 1, "source": L["source"], "decks": decks}
ID_BASE = 1_100_000_000_000  # ids déterministes, dans le passé (2004, avant Anki : ni futur refusé, ni collision)

sys.path.insert(0, SCRIPTS)
from enrich_es import ARTICLE, is_sentence, plain, pos_of, sides, toks  # noqa: E402


def get_json(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                time.sleep(0.25)  # rester poli avec l'API
                return json.load(r)
        except urllib.error.HTTPError as e:
            wait = float(e.headers.get("Retry-After") or 5 * (i + 1)) if e.code == 429 else 2 * (i + 1)
            time.sleep(min(wait, 60))
        except Exception:
            time.sleep(2 * (i + 1))
    return None


def frequency_ranks():
    path = os.path.join(CACHE, "es_50k.txt")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        urllib.request.urlretrieve(FREQ_URL, path)
    ranks = {}
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            w = line.split(" ")[0]
            ranks.setdefault(w, i + 1)
    return ranks


# Pas d'image si la description montre que ce n'est pas l'objet (es / fr).
BAD_DESC = re.compile(r"desambigua|homonymie|apellido|nom de famille|nombre (propio|de pila)|prénom|"
                      r"película|film|álbum|album|canción|chanson|sencillo|single|localidad|municipio|"
                      r"commune|ciudad|ville|pueblo|village|río|rivière|periódico|journal|revista|"
                      r"banda|groupe|empresa|entreprise|marca|marque|serie|série|programa|émission|"
                      r"personaje|personnage|novela|roman|libro|livre|videojuego|jeu vidéo|equipo|"
                      r"équipe|club|relief|accidente geográfico|forme de relief", re.I)
FR_ARTICLE = re.compile(r"^(le|la|les|l'|un|une|des)\s*", re.I)


def wikidata_image(noun, fr):
    """Image P18 de l'objet désigné : cherché par son sens français, gardé
    seulement si son libellé espagnol est exactement `noun` (ex. « table » →
    mesa, pas le relief « mesa »). Nom commun uniquement. None sinon."""
    fr_noun = FR_ARTICLE.sub("", fr.split(",")[0].split(";")[0].strip())
    if not fr_noun:
        return None
    q = urllib.parse.urlencode({"action": "wbsearchentities", "search": fr_noun, "language": "fr",
                                "uselang": "fr", "type": "item", "limit": 7, "format": "json"})
    res = get_json("https://www.wikidata.org/w/api.php?" + q) or {}
    ids = [r["id"] for r in res.get("search", [])
           if (r.get("label") or "")[:1].islower() and not BAD_DESC.search(r.get("description") or "")]
    if not ids:
        return None
    q = urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids), "props": "labels|claims",
                                "languages": "es", "format": "json"})
    ents = (get_json("https://www.wikidata.org/w/api.php?" + q) or {}).get("entities", {})
    for i in ids:
        ent = ents.get(i, {})
        label_es = ent.get("labels", {}).get("es", {}).get("value", "")
        if label_es.lower() != noun.lower():
            continue
        p18 = ent.get("claims", {}).get("P18")
        if p18:
            fn = p18[0]["mainsnak"].get("datavalue", {}).get("value")
            if fn:
                return {"qid": i, "file": fn,
                        "url": "https://commons.wikimedia.org/wiki/Special:FilePath/"
                               + urllib.parse.quote(fn.replace(" ", "_")) + "?width=500"}
    return None


def images_for(nouns):
    """nouns : {nom espagnol: sens français}."""
    path = os.path.join(CACHE, "images.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    todo = [n for n in nouns if n not in cache]
    if todo:
        print(f"  Wikidata : {len(todo)} nom(s) à chercher…")
        for k, n in enumerate(todo, 1):  # une requête à la fois (limite de débit Wikidata)
            cache[n] = wikidata_image(n, nouns[n])
            if k % 50 == 0 or k == len(todo):
                with open(path, "w", encoding="utf-8") as f:  # reprise possible
                    json.dump(cache, f, ensure_ascii=False, indent=0)
                print(f"    {k}/{len(todo)}", flush=True)
    return cache


def main():
    with open(os.path.join(HERE, "default.json"), encoding="utf-8") as f:
        decks = json.load(f)["decks"]
    enrich = json.load(open(os.path.join(HERE, "enrich_es.json"), encoding="utf-8"))
    ranks = frequency_ranks()

    # Une entrée par texte espagnol : le sens, l'audio du mot, l'enrichissement.
    words = {}
    for deck in decks:
        for c in deck["cards"]:
            es, fr, audio = sides(c)
            if not es or not fr or is_sentence(es) or es.strip().lower() == fr.strip().lower():
                continue
            k = es.strip().lower()
            w = words.setdefault(k, {"es": es.strip(), "fr": fr.strip(), "audio": "", "e": {}})
            if audio and not w["audio"]:
                w["audio"] = audio[0]
            e = enrich.get(c["id"])
            if e and len(e) > len(w["e"]):
                w["e"] = e

    def rank(w):
        core = toks(ARTICLE.sub("", w["es"]))
        return max((ranks.get(t, 60000) for t in core), default=60000)

    items = sorted(words.values(), key=lambda w: (rank(w), w["es"].lower()))
    nouns = {}
    for w in items:
        core = toks(ARTICLE.sub("", w["es"]))
        if w["e"].get("pos", "").startswith("nom") and len(core) == 1:
            nouns.setdefault(core[0], w["fr"])
    imgs = images_for(nouns)

    def context_image(w, core):
        """Comme Refold, qui illustre la phrase : un mot sans image propre
        (abstrait, verbe…) prend l'image d'un autre nom illustré de sa phrase
        d'exemple — « el cliente siempre tiene razón » → l'image de cliente."""
        sentence = re.sub(r"<[^>]+>", "", w["e"].get("s", "") or (gen.get(w["i"]) or [""])[0])
        for t in toks(sentence):
            if t not in core and imgs.get(t):
                return imgs[t], t
        return None, None

    global EXCLUDE_TOKS
    EXCLUDE_TOKS = {" ".join(toks(x)).lower() for x in EXCLUDE}
    # « su (sus) » and « su sus » (#277): the same word twice, the second from the FR → ES
    # side that lost its brackets — it asked « son, sa, ses » to be typed « su sus »
    bracketed = {" ".join(toks(x["es"])).lower() for x in items if "(" in x["es"]}
    gen = generated_sentences()
    cards, review = [], []  # review : (carte, nom de la phrase qui fournit l'image ou None)
    for i, w in enumerate(items, 1):
        w["i"] = i
        # compared word by word (#268): the FR→ES side gives « este esto esta »
        # for « este (esto; esta) », which slipped through as a card to type whole
        if " ".join(toks(w["es"])).lower() in EXCLUDE_TOKS:
            continue
        if "(" not in w["es"] and " ".join(toks(w["es"])).lower() in bracketed:
            continue  # its id stays unused, the other cards keep theirs
        fix = OVERRIDES.get(w["es"], {})
        if fix.get("fr"):
            w["fr"] = fix["fr"]
        e = w["e"]
        core = toks(ARTICLE.sub("", w["es"]))
        img = imgs.get(core[0]) if e.get("pos", "").startswith("nom") and len(core) == 1 else None
        via = None
        if not img:
            img, via = context_image(w, core)
        # « il est; elle est; c'est (permanent) » : shown with commas, and only
        # the first meaning (+ its note in brackets) is to type (#88).
        fr = re.sub(r"\s*;\s*", ", ", w["fr"])
        words, sep, notes = typed(w["fr"])
        card = {"id": str(ID_BASE + i * 10 + 1), "key": i, "es": w["es"], "fr": fr,
                "question": html.escape(w["es"]), "answer": html.escape(fr),
                # No punctuation to type (#90); « (permanent) » shown in grey, not typed (#173).
                "words": words, "tags": ["vocabulaire"]}
        if sep:
            card["sep"] = sep
        if notes:
            card["notes"] = notes
        if fix.get("n"):
            card["n"], card["nit"] = fix["n"], fix.get("nit", "")
        if e.get("pos"): card["pos"] = e["pos"]
        if e.get("s"): card["s"], card["sf"] = e["s"], e.get("sf", "")
        elif i in gen:
            card["s"], card["sf"], card["sg"] = bold_word(gen[i][0], w["es"]), gen[i][1], True
            card["sit"] = gen[i][2] if len(gen[i]) > 2 else ""
        if fix.get("s"):  # a sentence of our own: no recording of it, the browser's voice reads it
            card["s"], card["sf"], card["sit"] = fix["s"], fix["sf"], fix.get("sit", "")
            card.pop("sg", None)
        if w["audio"]: card["audioQuestion"] = [w["audio"]]
        if e.get("sa") and not fix.get("s"): card["sa"] = e["sa"]
        if fix.get("img"): img = {"url": fix["img"]}
        if img: card["img"] = img["url"]
        if w["es"] in FAUX_AMIS: card["tags"].append("faux ami")
        if w["es"] in LIAISON: card["tags"].append("mot de liaison")
        card["lvl"], card["_r"] = level_of(i), rank(w)
        cards.append(card)
        if img: review.append((card, via))

    # The frequent words heard in films and series (#161, vocab_pro.tsv) are part of
    # this deck: each joins the level whose words are as frequent, keeping its own id.
    import build_vocab_pro as bvp
    top = {n: max(c["_r"] for c in cards if c["lvl"] == n) for n in range(1, len(LEVELS) + 1)}
    lvl_of_rank = lambda r: next((n for n in range(1, len(LEVELS)) if r <= top[n]), len(LEVELS))
    pro_rows, same = sorted(bvp.rows(), key=lambda r: int(r["rank"])), {}
    pro_fr, pro_it = [], []
    for r in pro_rows:
        k = same.get(r["rank"], 0)
        same[r["rank"]] = k + 1
        for lang, out in (("fr", pro_fr), ("it", pro_it)):
            c = bvp.card(r, lang, k)
            c["lvl"], c["_r"] = lvl_of_rank(int(r["rank"])), int(r["rank"])
            out.append(c)
    print(f"{len(pro_fr)} mots fréquents ajoutés aux niveaux : "
          + ", ".join(f"{n}: {sum(1 for c in pro_fr if c['lvl'] == n)}" for n in range(1, len(LEVELS) + 1)))

    cards_it = translated(cards, "it") + pro_it
    cards = cards + pro_fr
    for c in cards:
        if c["es"] in CARNET and "mon petit carnet" not in c["tags"]:
            c["tags"].append("mon petit carnet")
    # Words that get mixed up (#256, confusables.py): the difference in the blue
    # note on the back, and the group's other words for 🔍.
    import confusables
    conf, n_conf = confusables.by_word(), 0
    for lst, k in ((cards, 0), (cards_it, 1)):
        for c in lst:
            g = conf.get(c["es"].strip())
            if not g:
                continue
            c["n"] = (c["n"] + " " if c.get("n") else "") + g[k]
            c["cf"] = g[2]
            n_conf += k == 0
    print(f"{n_conf} mots avec une note « ne pas confondre » (confusables.py)")
    for c in cards:
        c.pop("sit", None)
        c.pop("nit", None)
    with open(os.path.join(HERE, "vocabulaire.json"), "w", encoding="utf-8") as f:
        json.dump(deck_json(cards, "fr"), f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(HERE, LANGS["it"]["json"]), "w", encoding="utf-8") as f:
        json.dump(deck_json(cards_it, "it"), f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(cards_it)} mots en italien → {LANGS['it']['json']}")
    import tag_vocab  # nature and theme tags, both languages (#189)
    tag_vocab.main()
    import img_themes  # pictures for the animals and the body parts (#199)
    img_themes.main()
    rev = add_reverse()  # FR → ES cards (#221)

    write_review(review)

    n_s = sum(1 for c in cards if c.get("s"))
    n_i = sum(1 for c in cards if c.get("img"))
    n_a = sum(1 for c in cards if c.get("audioQuestion"))
    print(f"{len(cards)} mots · {n_a} avec audio · {n_s} avec phrase · {n_i} avec image → vocabulaire.json")
    build_apkg(cards, rev=rev["fr"])
    build_apkg(cards_it, "it", rev=rev["it"])


# ── Planche de relecture des images ─────────────────────────────────────────
REVIEW_HEAD = """<!doctype html><meta charset=utf-8><title>Relecture des images</title>
<style>
body{font:13px -apple-system,sans-serif;margin:0;background:#f6f6f4;color:#222}
header{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #ddd;padding:10px 16px;
  display:flex;flex-wrap:wrap;gap:10px;align-items:center}
header b{font-size:15px}#count{opacity:.7}#status{font-size:12px;color:#16a34a}
button,label.btn{font:inherit;border:1px solid #ccc;background:#fff;border-radius:16px;padding:5px 12px;cursor:pointer}
button.main{background:#2563eb;color:#fff;border-color:#2563eb}
main{display:flex;flex-wrap:wrap;gap:12px;padding:16px}
figure{margin:0;width:220px;background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:8px}
figure.done{border-color:#16a34a;background:#f3fbf5}
img{width:220px;height:150px;object-fit:cover;border-radius:6px;display:block}
.w{font-weight:600;margin-top:6px}.via{font-size:11px;color:#b45309}.s{font-size:11px;opacity:.7;margin:2px 0}
textarea{width:100%;box-sizing:border-box;margin-top:6px;font:12px sans-serif;min-height:38px;resize:vertical;
  border:1px solid #ddd;border-radius:6px;padding:4px}
body.hide-done figure.done{display:none}
</style>
<header><b>Relecture des images</b><span id=count></span>
<button class=main onclick="saveFile()">💾 Enregistrer</button>
<label class=btn>📂 Reprendre un fichier<input type=file accept=.json hidden onchange="loadFile(this.files[0])"></label>
<label><input type=checkbox onchange="document.body.classList.toggle('hide-done',this.checked)"> masquer les commentées</label>
<span id=status></span></header>
<main>"""
REVIEW_TAIL = """</main>
<script>
// Chaque commentaire est gardé dans le navigateur dès la frappe ; « Enregistrer »
// (ou ⌘S / Ctrl+S) télécharge images_review_comments.json pour Claude.
const KEY = "vocab_images_review_v1";
let notes = {};
try { notes = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
const figs = [...document.querySelectorAll("figure")];
function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(notes)); } catch (e) {}
  const n = figs.filter(f => notes[f.dataset.key]).length;
  document.getElementById("count").textContent = n + " / " + figs.length + " commentées";
}
function show(f) {
  const t = f.querySelector("textarea");
  t.value = notes[f.dataset.key] || "";
  f.classList.toggle("done", !!t.value.trim());
}
figs.forEach(f => {
  show(f);
  f.querySelector("textarea").addEventListener("input", e => {
    const v = e.target.value;
    if (v.trim()) notes[f.dataset.key] = v; else delete notes[f.dataset.key];
    f.classList.toggle("done", !!v.trim()); persist();
    document.getElementById("status").textContent = "gardé dans le navigateur";
  });
});
persist();
function saveFile() {
  const out = {};
  figs.forEach(f => { if (notes[f.dataset.key]) out[f.dataset.key] = {
    es: f.dataset.es, fr: f.dataset.fr, via: f.dataset.via || null,
    img: f.querySelector("img").src, comment: notes[f.dataset.key] }; });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify({ saved: new Date().toISOString(), comments: out }, null, 1)],
    { type: "application/json" }));
  a.download = "images_review_comments.json"; a.click();
  document.getElementById("status").textContent = "enregistré à " + new Date().toLocaleTimeString().slice(0, 5)
    + " (Téléchargements)";
}
function loadFile(file) {
  if (!file) return;
  file.text().then(t => {
    const c = JSON.parse(t).comments || {};
    for (const k in c) notes[k] = c[k].comment;
    figs.forEach(show); persist();
    document.getElementById("status").textContent = Object.keys(c).length + " commentaire(s) repris";
  });
}
addEventListener("keydown", e => {
  if ((e.metaKey || e.ctrlKey) && e.key === "s") { e.preventDefault(); saveFile(); }
});
</script>"""


def write_review(review):
    figs = []
    for c, via in review:
        a = lambda v: html.escape(v, quote=True)
        sent = re.sub(r"<[^>]+>", "", c.get("s", ""))
        figs.append(
            f'<figure data-key="{c["key"]}" data-es="{a(c["es"])}" data-fr="{a(c["fr"])}" data-via="{a(via or "")}">'
            f'<img src="{a(c["img"])}" loading="lazy">'
            f'<div class="w">#{c["key"]} {a(c["es"])} — {a(c["fr"])}</div>'
            + (f'<div class="via">image de la phrase : {a(via)}</div><div class="s">{a(sent)}</div>' if via else "")
            + '<textarea placeholder="ton avis…"></textarea></figure>')
    with open(os.path.join(CACHE, "images_review.html"), "w", encoding="utf-8") as f:
        f.write(REVIEW_HEAD + "".join(figs) + REVIEW_TAIL)


# ── FR → ES (#221) ──────────────────────────────────────────────────────────
# Each word also asked the other way round: the meaning on the front, the
# Spanish to type. Not for the transparent words (#195: la universidad →
# l'université, nothing to learn that way). The reverse card has the id of its
# twin + 1 (they all end in 1) and comes right after it in the level; it
# waits until its twin has been seen (card.pre, #213), then takes its turn
# among the new cards — the easy way first, the hard way once the word is known.
REV_TAG = {"fr": ("transparent", "fr→es"), "it": ("trasparente", "it→es")}
FWD_TAG = {"fr": "es→fr", "it": "es→it"}  # the usual way, to filter it too (#238)


def es_typed(es):
    """(words, sep, notes) to type for the Spanish side: the part in brackets
    is shown, not typed (su (sus) → su); « ; » between alternatives (se; os)."""
    note = re.search(r"\s*\(([^)]*)\)", es)
    base = (es[:note.start()] + es[note.end():]).strip() if note else es
    words, sep = [], []
    for k, alt in enumerate(a for a in re.split(r"\s*;\s*", base) if a.strip()):
        if k:
            sep.append(len(words))
        words += [w for w in re.split(r"[\s,]+", alt.strip(" ,.!?¡¿")) if w]
    return words, sep, ({str(len(words) - 1): "(" + note.group(1) + ")"} if note else {})


def add_reverse():
    """Adds the FR → ES cards to vocabulaire.json and vocabolario.json;
    returns {lang: ids of the cards that have one}."""
    out = {}
    for lang in ("fr", "it"):
        path = os.path.join(HERE, LANGS[lang]["json"])
        if not os.path.exists(path):
            out[lang] = set()
            continue
        data = json.load(open(path, encoding="utf-8"))
        skip, tag = REV_TAG[lang]
        have = set()
        for d in data["decks"]:
            cards = []
            for c in d["cards"]:
                if c.get("rev"):
                    continue  # rebuilt below
                base = [t for t in c.get("tags", []) if t != FWD_TAG[lang]]
                c["tags"] = base + [FWD_TAG[lang]]
                cards.append(c)
                if skip in base:
                    continue
                words, sep, notes = es_typed(c["es"])
                r = {k: v for k, v in c.items() if k not in ("sep", "notes", "audioQuestion", "words", "question", "answer")}
                r.update(id=str(int(c["id"]) + 1), rev=True, pre=[c["id"]], words=words,
                         question=html.escape(c["fr"]), answer=html.escape(c["es"]),
                         tags=base + [tag])
                if sep: r["sep"] = sep
                if notes: r["notes"] = notes
                # the other forms in brackets are right too (#277): su (sus) → « sus », ese (eso; esa) → « eso »
                other = re.search(r"\(([^)]*)\)", c["es"])
                if other:
                    r["alt"] = (c.get("alt") or []) + [a for a in re.split(r"\s*;\s*", other.group(1).strip()) if a]
                if c.get("audioQuestion"): r["audioAnswer"] = c["audioQuestion"]  # the word is heard after, not before
                cards.append(r)
                have.add(c["id"])
            d["cards"] = cards
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        n = sum(len(d["cards"]) for d in data["decks"])
        print(f"{len(have)} cartes {tag} ajoutées ({n} cartes en tout) → {LANGS[lang]['json']}")
        out[lang] = have
    return out


# ── .apkg (Anki) ────────────────────────────────────────────────────────────
FRONT = """<div class="rf-word">{{Mot}}</div>
{{#Phrase}}<div class="rf-sent">{{Phrase}}</div>{{/Phrase}}
{{Audio}}"""
BACK = """{{FrontSide}}
<hr id=answer>
<div class="rf-mean">{{Sens}}</div>
{{#Nature}}<div class="rf-pos">{{Nature}}</div>{{/Nature}}
{{#Traduction}}<div class="rf-tr">{{Traduction}}</div>{{/Traduction}}
{{AudioPhrase}}
{{#Image}}<div class="rf-img">{{Image}}</div>{{/Image}}"""
# FR → ES (#221): only for the notes whose « Inverse » is filled (not the transparent words)
FRONT_REV = """{{#Inverse}}<div class="rf-word">{{Sens}}</div>
{{#Nature}}<div class="rf-pos">{{Nature}}</div>{{/Nature}}
{{#Traduction}}<div class="rf-sent">{{Traduction}}</div>{{/Traduction}}{{/Inverse}}"""
BACK_REV = """{{FrontSide}}
<hr id=answer>
<div class="rf-mean">{{Mot}}</div>
{{Audio}}
{{#Phrase}}<div class="rf-tr">{{Phrase}}</div>{{/Phrase}}
{{AudioPhrase}}
{{#Image}}<div class="rf-img">{{Image}}</div>{{/Image}}"""
CSS = """.card { font-family: -apple-system, "Segoe UI", sans-serif; text-align: center; font-size: 18px; }
.rf-word { font-size: 40px; font-weight: 600; margin: 4px 0 8px; }
.rf-sent { font-size: 19px; line-height: 1.5; }
.rf-sent b { color: #2563eb; }
.rf-mean { font-size: 24px; font-weight: 600; }
.rf-pos { font-size: 11px; opacity: .55; text-transform: uppercase; letter-spacing: .8px; margin: 4px 0 10px; }
.rf-tr { font-size: 15px; opacity: .7; font-style: italic; }
.rf-img img { max-height: 220px; border-radius: 10px; margin-top: 12px; }"""
FIELDS = ["Clé", "Mot", "Sens", "Nature", "Phrase", "Traduction", "Audio", "AudioPhrase", "Image", "Inverse"]


def build_apkg(cards, lang="fr", rev=()):
    L = LANGS[lang]
    try:
        from anki.collection import Collection
        from anki.collection import ExportAnkiPackageOptions
    except ImportError:
        print("  (paquet 'anki' absent : pas de .apkg — lancer avec trainervenv/bin/python)")
        return
    import shutil
    import tempfile
    out_path = os.path.join(HERE, L["apkg"])
    with tempfile.TemporaryDirectory() as tmp:
        col = Collection(os.path.join(tmp, "collection.anki2"))
        try:
            mm = col.models
            m = mm.new(L["model"])
            for name in FIELDS:
                mm.add_field(m, mm.new_field(name))
            t = mm.new_template("Mot → sens")
            t["qfmt"], t["afmt"] = FRONT, BACK
            mm.add_template(m, t)
            t = mm.new_template("Sens → mot")
            t["qfmt"], t["afmt"] = FRONT_REV, BACK_REV
            mm.add_template(m, t)
            m["css"] = CSS
            m["sortf"] = 0
            mm.add(m)
            m = mm.by_name(L["model"])
            did = col.decks.id(L["deck"])
            level_dids = {n: col.decks.id(level_deck(n, lang)[0]) for n in range(1, len(LEVELS) + 1)}
            media = col.media.dir()
            for c in cards:
                n = col.new_note(m)
                n["Clé"] = str(c["key"])
                n["Mot"] = html.escape(c["es"])
                n["Sens"] = html.escape(c["fr"])
                n["Nature"] = c.get("pos", "")
                n["Phrase"] = c.get("s", "")
                n["Traduction"] = html.escape(c.get("sf", ""))
                for field, src in (("Audio", (c.get("audioQuestion") or [""])[0]), ("AudioPhrase", c.get("sa", ""))):
                    if src and os.path.exists(os.path.join(HERE, src)):
                        fn = os.path.basename(src)
                        shutil.copy(os.path.join(HERE, src), os.path.join(media, fn))
                        n[field] = f"[sound:{fn}]"
                if c.get("img"):
                    n["Image"] = f'<img src="{c["img"]}">'
                if c["id"] in rev:
                    n["Inverse"] = "1"
                n.tags = ["vocabulaire"] + ([c["pos"].split()[0]] if c.get("pos") else [])
                col.add_note(n, level_dids[c.get("lvl") or level_of(c["key"])])
                # Mêmes ids que dans l'appli (ankisync fait le lien après import) :
                # la carte FR → ES (ord 1) = id + 1.
                for ord_, cid in col.db.all("select ord, id from cards where nid = ?", n.id):
                    col.db.execute("update cards set id = ? where id = ?", int(c["id"]) + ord_, cid)
                col.db.execute("update notes set id = ? where id = ?", int(c["id"]) - 1, n.id)
                col.db.execute("update cards set nid = ? where nid = ?", int(c["id"]) - 1, n.id)
            opts = ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=False,
                                            with_media=True, legacy=False)
            from anki.collection import DeckIdLimit
            col.export_anki_package(out_path=out_path, options=opts, limit=DeckIdLimit(did))
        finally:
            col.close()
    print(f"  → {out_path} ({os.path.getsize(out_path) // 1024} Ko)")


if __name__ == "__main__":
    main()
