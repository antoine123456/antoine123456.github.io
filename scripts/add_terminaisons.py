#!/usr/bin/env python3
"""
add_terminaisons.py — Grammaire : les terminaisons d'un temps d'abord, les verbes ensuite (#292).

Pour chaque temps (passé simple, présent, futur, conditionnel), une carte par groupe (-ar, -er / -ir) et par personne : « -ar ·
passé simple · nosotros » → amos. Les cartes de verbes de ce temps attendent que
ces terminaisons soient apprises (card.pre + card.preReview : en révision, pas
seulement vues) : un verbe régulier les terminaisons de son groupe, un verbe
irrégulier au passé simple toutes — une fois les terminaisons sues, le radical se reconnaît
(appris aux temps plus simples) et l'irrégulier se voit.

Idempotent : relancé, il remplace ses cartes et ses verrous. Les ids des cartes de
terminaisons commencent par 17915 (build_grammatica.py leur donne leurs propres ids
italiens, sans décaler les autres).

Usage :
    python3 scripts/add_terminaisons.py          → grammaire.json
    python3 scripts/build_grammatica.py          → grammatica.json (l'italien)
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the repo: this file is in scripts/
PATH = os.path.join(HERE, "grammaire.json")
PERSONS = ["yo", "tú", "él / ella / usted", "nosotros", "vosotros", "ellos / ellas / ustedes"]
# tense tag → (its name on the cards, its stage, {group: (example verbs, endings)}, a verb's groups)
# The order matters: ids are made from it (indefinido first, as in #292), and the endings
# of every tense sit in one block, in this order, before the first passé simple card —
# the tense being learnt comes first; the verbs wait for their endings wherever they are.
TENSES = {
    "indefinido": ("passé simple", "etape5", {
        "-ar": ("comme hablar", ["é", "aste", "ó", "amos", "asteis", "aron"]),
        "-er / -ir": ("comme comer, vivir", ["í", "iste", "ió", "imos", "isteis", "ieron"]),
    }, lambda verb: [{"hablar": "-ar", "comer": "-er / -ir", "vivir": "-er / -ir"}[verb]]
        if verb in ("hablar", "comer", "vivir") else ["-ar", "-er / -ir"]),  # irregular: all twelve
    "presente": ("présent", "etape1", {
        "-ar": ("comme hablar", ["o", "as", "a", "amos", "áis", "an"]),
        "-er": ("comme comer", ["o", "es", "e", "emos", "éis", "en"]),
        "-ir": ("comme vivir", ["o", "es", "e", "imos", "ís", "en"]),
    }, lambda verb: ["-" + verb[-2:]]),  # its group's six, irregular or stem-changing too
    "futuro": ("futur", "etape4", {
        "-ar / -er / -ir": ("sur l'infinitif, comme hablar, comer, vivir", ["é", "ás", "á", "emos", "éis", "án"]),
    }, lambda verb: ["-ar / -er / -ir"]),  # the same six for every verb, on the infinitive or its short stem
    "condicional": ("conditionnel", "etape3", {
        "-ar / -er / -ir": ("sur l'infinitif, comme hablar, comer, vivir", ["ía", "ías", "ía", "íamos", "íais", "ían"]),
    }, lambda verb: ["-ar / -er / -ir"]),  # as the futur: the same six, on the infinitive or the futur's stem (tendr-)
}
PREFIX = "17915"


def main():
    data = json.load(open(PATH, encoding="utf-8"))
    conj = next(d for d in data["decks"] if d["name"].endswith("::Conjugaison"))
    conj["cards"] = [c for c in conj["cards"] if not str(c["id"]).startswith(PREFIX)]  # ours, made again
    added = locked = 0
    block = []
    for t, (name, stage, groups, groups_of) in TENSES.items():
        ids = {}
        for g, (group, (hint, endings)) in enumerate(groups.items()):
            for p, (person, ending) in enumerate(zip(PERSONS, endings)):
                cid = "%s%s%d%d" % (PREFIX, "%05d" % (list(TENSES).index(t)), g, p)
                cid = cid.ljust(13, "0")
                ids.setdefault(group, []).append(cid)
                block.append({"id": cid,
                              "question": "<b>%s</b> <span style='opacity:.6'>(%s)</span><br>%s · <i>%s</i>" % (group, hint, name, person),
                              "answer": ending, "words": [ending],
                              "tags": ["conjugaison", stage, t, "terminaison"], "style": 0})
        for c in conj["cards"]:
            tags = c.get("tags") or []
            if t not in tags or "terminaison" in tags:
                continue
            verb = next((x for x in tags if x not in ("conjugaison", t) and not x.startswith("etape")), None)
            c["pre"] = [x for g in groups_of(verb) for x in ids[g]]
            c["preReview"] = True
            locked += 1
    # one block before the first passé simple card: picked first among the new cards of its stage
    at = next(i for i, c in enumerate(conj["cards"]) if list(TENSES)[0] in (c.get("tags") or []))
    conj["cards"][at:at] = block
    added = len(block)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{added} cartes de terminaisons, {locked} cartes de verbes qui les attendent → grammaire.json")


if __name__ == "__main__":
    main()
