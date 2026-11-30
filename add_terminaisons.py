#!/usr/bin/env python3
"""
add_terminaisons.py — Grammaire : les terminaisons d'un temps d'abord, les verbes ensuite (#292).

Pour un temps, une carte par groupe (-ar, -er / -ir) et par personne : « -ar ·
passé simple · nosotros » → amos. Les cartes de verbes de ce temps attendent que
ces terminaisons soient apprises (card.pre + card.preReview : en révision, pas
seulement vues) : un verbe régulier les terminaisons de son groupe, un verbe
irrégulier toutes — une fois les terminaisons sues, le radical se reconnaît
(appris aux temps plus simples) et l'irrégulier se voit.

Idempotent : relancé, il remplace ses cartes et ses verrous. Les ids des cartes de
terminaisons commencent par 17915 (build_grammatica.py leur donne leurs propres ids
italiens, sans décaler les autres).

Usage :
    python3 add_terminaisons.py          → grammaire.json
    python3 build_grammatica.py          → grammatica.json (l'italien)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "grammaire.json")
PERSONS = ["yo", "tú", "él / ella / usted", "nosotros", "vosotros", "ellos / ellas / ustedes"]
# tense tag → (its name on the cards, its stage, {group: (example verbs, endings)})
TENSES = {
    "indefinido": ("passé simple", "etape5", {
        "-ar": ("comme hablar", ["é", "aste", "ó", "amos", "asteis", "aron"]),
        "-er / -ir": ("comme comer, vivir", ["í", "iste", "ió", "imos", "isteis", "ieron"]),
    }),
}
REGULAR = {"hablar": "-ar", "comer": "-er / -ir", "vivir": "-er / -ir"}
PREFIX = "17915"


def main():
    data = json.load(open(PATH, encoding="utf-8"))
    conj = next(d for d in data["decks"] if d["name"].endswith("::Conjugaison"))
    conj["cards"] = [c for c in conj["cards"] if not str(c["id"]).startswith(PREFIX)]  # ours, made again
    added = locked = 0
    for t, (name, stage, groups) in TENSES.items():
        ends, ids = [], {}
        for g, (group, (hint, endings)) in enumerate(groups.items()):
            for p, (person, ending) in enumerate(zip(PERSONS, endings)):
                cid = "%s%s%d%d" % (PREFIX, "%05d" % (list(TENSES).index(t)), g, p)
                cid = cid.ljust(13, "0")
                ids.setdefault(group, []).append(cid)
                ends.append({"id": cid,
                             "question": "<b>%s</b> <span style='opacity:.6'>(%s)</span><br>%s · <i>%s</i>" % (group, hint, name, person),
                             "answer": ending, "words": [ending],
                             "tags": ["conjugaison", stage, t, "terminaison"], "style": 0})
        # the endings go right before the tense's first verb card: picked first among the new cards
        at = next(i for i, c in enumerate(conj["cards"]) if t in (c.get("tags") or []))
        conj["cards"][at:at] = ends
        added += len(ends)
        every = [x for g in ids.values() for x in g]
        for c in conj["cards"]:
            tags = c.get("tags") or []
            if t not in tags or "terminaison" in tags:
                continue
            verb = next((x for x in tags if x not in ("conjugaison", stage, t)), None)
            c["pre"] = ids[REGULAR[verb]] if verb in REGULAR else every
            c["preReview"] = True
            locked += 1
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{added} cartes de terminaisons, {locked} cartes de verbes qui les attendent → grammaire.json")


if __name__ == "__main__":
    main()
