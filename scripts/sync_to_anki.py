#!/usr/bin/env python3
"""
sync_to_anki.py — Pousse en une commande la progression faite dans Anki
Trainer (les fichiers téléchargés par "📤 Exporter les stats") directement
dans la collection Anki locale. Pas besoin du .apkg d'origine ni d'import
manuel : au prochain lancement d'Anki, une synchro normale envoie le tout
sur AnkiWeb.

Usage (Anki doit être FERMÉ) :
    python scripts/sync_to_anki.py                  # tous les *_stats*.json de ~/Downloads
    python scripts/sync_to_anki.py stats.json ...   # fichiers précis
    python scripts/sync_to_anki.py --dry-run        # montre ce qui changerait, n'écrit rien

Règles :
- Seules les cartes réellement étudiées dans Anki Trainer (champ
  "lastReview") sont poussées ; si plusieurs fichiers parlent de la même
  carte, le plus récent gagne — on peut donc relancer sans risque sur tous
  les téléchargements accumulés.
- Une carte révisée dans Anki APRÈS sa dernière révision dans Anki Trainer
  n'est pas touchée (Anki a la version la plus récente).
- Chaque carte mise à jour reçoit une entrée d'historique "Manuel" datée de
  sa révision dans Anki Trainer : c'est ce qui rend la commande idempotente
  (une 2e exécution ne réécrit rien) et laisse une trace dans les stats Anki.
- Comme reimport_stats.py, les cartes en (ré)apprentissage sont réinjectées
  comme cartes de révision à 1 jour plutôt que de deviner l'état interne
  d'Anki ; ease, lapses et répétitions sont conservés.
- Les mots du deck "perso" de default.json (add_card.py / cuatroloop) absents
  d'Anki y sont créés d'abord (une note "Basic (and reversed card)" par
  paire, avec les ids de cartes de l'appli), sauf doublon ou traduction
  identique au mot d'origine.
- Cartes jalonnées (tag « etapeN ») et paquets frères numérotés
  (« Espagnol 1 » … « Espagnol 7 ») : l'étape N s'ouvre quand 80 % des
  cartes de chaque étape précédente sont en révision ; en attendant, ses
  cartes nouvelles sont suspendues dans Anki (tag « etape_verrou »).
- Une sauvegarde Anki est créée avant toute écriture (dossier backups/ du
  profil, restaurable via Fichier → Changer de profil → Ouvrir une sauvegarde).
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

ANKI_BASE = os.path.expanduser("~/Library/Application Support/Anki2")
REVLOG_MANUAL = 4
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the repo: this file is in scripts/
DEFAULT_JSON = os.path.join(REPO, "default.json")


def find_collection(profile):
    if not os.path.isdir(ANKI_BASE):
        sys.exit(f"Dossier Anki introuvable : {ANKI_BASE} (utilise --collection)")
    profiles = sorted(p for p in os.listdir(ANKI_BASE)
                      if os.path.isfile(os.path.join(ANKI_BASE, p, "collection.anki2")))
    if profile:
        if profile not in profiles:
            sys.exit(f"Profil '{profile}' introuvable. Profils : {', '.join(profiles)}")
        return os.path.join(ANKI_BASE, profile, "collection.anki2")
    if len(profiles) != 1:
        sys.exit(f"Plusieurs profils Anki ({', '.join(profiles)}) : précise --profile")
    return os.path.join(ANKI_BASE, profiles[0], "collection.anki2")


def anki_is_running():
    try:
        # Anki.app's own binary, or the newer launcher's Python running aqt
        out = subprocess.run(["pgrep", "-if", r"Anki.app/Contents/MacOS|aqt\.run"],
                             capture_output=True, text=True)
        return out.returncode == 0
    except FileNotFoundError:
        return False


def load_latest_entries(paths):
    """card id -> entrée SRS la plus récemment révisée parmi tous les fichiers."""
    latest = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            cards = json.load(f).get("cards", {})
        for cid, srs in cards.items():
            if not srs.get("lastReview"):
                continue  # jamais étudiée dans Anki Trainer (état repris d'Anki)
            if cid not in latest or srs["lastReview"] > latest[cid]["lastReview"]:
                latest[cid] = srs
    return latest


def strip_style(question):
    return re.sub(r"(?s)<style>.*?</style>", "", question).strip()


def add_perso_notes(col, dry_run):
    """Crée dans Anki les mots du deck "perso" de default.json (ajoutés par
    add_card.py / cuatroloop) qui n'y sont pas encore : une note "Basic (and
    reversed card)" par paire, dont les 2 cartes reçoivent les ids de
    l'appli — leur progression se synchronise ensuite comme les autres."""
    with open(DEFAULT_JSON, encoding="utf-8") as f:
        deck = next((d for d in json.load(f)["decks"]
                     if d["name"].split("::")[-1] == "perso"), None)
    if deck is None:
        return
    cards = {int(c["id"]): c for c in deck["cards"]}
    exists = lambda cid: col.db.scalar("select 1 from cards where id = ?", cid)

    pairs, done = [], set()
    for cid in sorted(cards):
        if cid in done or exists(cid):
            continue
        front, back = strip_style(cards[cid]["question"]), " ".join(cards[cid]["words"])
        partner = cards.get(cid + 1)
        if partner and not exists(cid + 1) and strip_style(partner["question"]) == back:
            done.add(cid + 1)
            pairs.append((cid, front, back, cards[cid].get("tags", []), True))
        else:
            pairs.append((cid, front, back, cards[cid].get("tags", []), False))
    if not pairs:
        return

    reversed_nt = col.models.by_name("Basic (and reversed card)")
    basic_nt = col.models.by_name("Basic")
    deck_id = None if dry_run else col.decks.id(deck["name"])
    created, skipped, seen = [], [], set()
    for cid, front, back, tags, is_pair in pairs:
        # Même mot déjà présent dans Anki (n'importe quelle note) → pas de doublon.
        if (front.lower() in seen or front.lower() == back.lower()
                or col.find_notes(col.build_search_string(f'"front:{front}"'))):
            skipped.append(front)
            continue
        seen.add(front.lower())
        created.append(f"{front} ↔ {back}" if is_pair else f"{front} → {back}")
        if dry_run:
            continue
        note = col.new_note(reversed_nt if is_pair else basic_nt)
        note["Front"], note["Back"] = front, back
        note.tags = tags
        col.add_note(note, deck_id)
        # Ids de l'appli (jamais synchronisées encore, usn -1 : renommage sans risque).
        for card in sorted(note.cards(), key=lambda c: c.ord):
            col.db.execute("update cards set id = ? where id = ?", cid + card.ord, card.id)
        if not col.db.scalar("select 1 from notes where id = ?", cid):
            col.db.execute("update notes set id = ? where id = ?", cid, note.id)
            col.db.execute("update cards set nid = ? where nid = ?", cid, note.id)

    verb = "seraient créées" if dry_run else "créée(s)"
    if created:
        print(f"  ✓ perso : {len(created)} note(s) {verb} dans « {deck['name']} »")
        for c in created:
            print(f"      {c}")
    if skipped:
        print(f"  = perso : {len(skipped)} ignorée(s) (déjà dans Anki, ou traduction identique) : "
              + ", ".join(skipped))


def count_new_studied_today(col, dry_run):
    """Les cartes découvertes aujourd'hui dans Anki Trainer arrivent ici comme
    cartes de révision (entrée « Manuel »), donc Anki ne les décompte pas de
    sa limite de nouvelles cartes du jour et en propose encore 20. On remet
    son compteur « nouvelles vues aujourd'hui » (par deck, parents compris) au
    nombre de cartes dont la toute première révision date d'aujourd'hui —
    dans l'appli ou dans Anki. Jamais à la baisse, donc relançable sans risque."""
    today = col.sched.today
    start_ms = (col.sched.day_cutoff - 86400) * 1000
    rows = col.db.all(
        "select c.did, count(*) from cards c"
        " join (select cid, min(id) first from revlog group by cid) r on r.cid = c.id"
        " where r.first >= ? group by c.did", start_ms)
    per_deck = {}
    for did, n in rows:
        name = col.decks.name(did)
        parts = name.split("::")
        for i in range(1, len(parts) + 1):  # le deck et tous ses parents
            key = "::".join(parts[:i])
            per_deck[key] = per_deck.get(key, 0) + n

    changed = []
    for name, n in sorted(per_deck.items()):
        deck = col.decks.by_name(name)
        if not deck or deck.get("dyn"):
            continue
        day, done = deck.get("newToday", [today, 0])
        current = done if day == today else 0
        if n > current:
            changed.append((name, n))
            if not dry_run:
                deck["newToday"] = [today, n]
                col.decks.save(deck)
    return changed


def load_edits(paths):
    """card id -> {"f": {champ: valeur}, "at": ms} des cartes modifiées dans
    📝 Relecture (#187), d'après l'export le plus récent de chaque source."""
    latest = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        src, at = d.get("source", path), d.get("exportedAt", "")
        if src not in latest or at >= latest[src][0]:
            latest[src] = (at, d.get("edits") or {})
    out = {}
    for _, ed in latest.values():
        out.update(ed)
    return out


def load_flagged(paths):
    """card id -> texte du recto des cartes marquées 🚩 (F6) dans l'appli
    (ou {"q": recto, "c": commentaire} si un commentaire a été écrit),
    d'après l'export le plus récent de chaque source : une marque retirée
    dans l'appli disparaît donc au prochain export."""
    latest = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        src, at = d.get("source", path), d.get("exportedAt", "")
        if src not in latest or at >= latest[src][0]:
            latest[src] = (at, d.get("flagged") or {})
    out = {}
    for _, fl in latest.values():
        out.update(fl)
    # fixed.json (#200): cards fixed since they were marked — the mark is
    # dropped if it is older than the fix (an export made before it still
    # lists them); marked again afterwards ({"at": ms} later), it stays.
    fixed_path = os.path.join(REPO, "fixed.json")
    if os.path.exists(fixed_path):
        from datetime import datetime
        with open(fixed_path, encoding="utf-8") as f:
            fixed = json.load(f).get("cards", {})
        for cid, when in fixed.items():
            v = out.get(cid)
            if v is None or (isinstance(v, dict) and v.get("drop")):
                continue
            at = (v.get("at") or 0) / 1000 if isinstance(v, dict) else 0
            if at < datetime.fromisoformat(when.replace("Z", "+00:00")).timestamp():
                del out[cid]
    return out


def plain(html):
    return " ".join(re.sub(r"<[^>]+>|\[sound:[^\]]+\]", " ", strip_style(html)).split())


def mark_flagged(col, flagged, dry_run):
    """Cartes marquées : drapeau rouge, tag « a_corriger » et suspendues dans
    Anki (plus proposées nulle part tant qu'elles ne sont pas corrigées).
    Renvoie (cid, deck, recto, verso) pour la relecture."""
    from anki.errors import NotFoundError
    rows, cids = [], []
    for cid_str in flagged:
        try:
            card = col.get_card(int(cid_str))
        except (NotFoundError, ValueError):
            continue  # pas dans Anki (ex. cartes de chansons)
        fields = card.note().fields
        rows.append((card.id, col.decks.name(card.did), plain(fields[0]), plain(fields[1]) if len(fields) > 1 else ""))
        cids.append(card.id)
    if cids and not dry_run:
        col.set_user_flag_for_cards(1, cids)
        col.sched.suspend_cards(cids)
        col.tags.bulk_add(list({col.get_card(c).nid for c in cids}), "a_corriger")
    return rows


def place_vocab_levels(col, dry_run):
    """Le paquet « Vocabulaire espagnol » est en niveaux de fréquence (#93) :
    chaque carte va dans le sous-paquet de son niveau, d'après
    vocabulaire.json (les cartes importées avant les niveaux étaient toutes
    dans le paquet parent). Renvoie le nombre de cartes déplacées."""
    path = os.path.join(REPO, "vocabulaire.json")
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as f:
        decks = json.load(f)["decks"]
    moved = 0
    for d in decks:
        cids = [int(c["id"]) for c in d["cards"]]
        found = col.db.list(f"select id from cards where id in ({','.join(map(str, cids))})") if cids else []
        if not found:
            continue
        did = col.decks.id(d["name"], create=not dry_run) if not dry_run else col.decks.id_for_name(d["name"])
        todo = [cid for cid in found if col.db.scalar("select did from cards where id = ?", cid) != did]
        moved += len(todo)
        if todo and not dry_run:
            col.set_deck(todo, did)
    return moved


STAGE_TAG = re.compile(r"^etape(\d+)$", re.I)
STAGE_LOCK_TAG = "etape_verrou"
STAGE_UNLOCK_RATIO = 0.8  # même seuil que STAGE_UNLOCK_RATIO dans index.html


DECK_STAGE = re.compile(r"^(.*?)\s*(\d+)$")


def stage_chains(col):
    """Les « chaînes » d'étapes : {nom: {card id: étape}}.
    - cartes jalonnées par tag « etapeN » (ex. le paquet Grammaire) ;
    - paquets frères numérotés, ex. « Espagnol 1 » … « Espagnol 7 » sous le
      même parent : le paquet N est l'étape N (comme l'ordre des paquets
      dans Anki)."""
    chains = {}
    nid_stage = {}
    for nid, tags in col.db.all("select id, tags from notes where tags like '%etape%'"):
        for t in tags.split():
            m = STAGE_TAG.match(t)
            if m:
                nid_stage[nid] = int(m.group(1))
    if nid_stage:
        rows = col.db.all(f"select id, nid from cards where nid in ({','.join(map(str, nid_stage))})")
        chains["étapes (tag etapeN)"] = {cid: nid_stage[nid] for cid, nid in rows}
    groups = {}
    for d in col.decks.all_names_and_ids():
        parent, _, leaf = d.name.rpartition("::")
        m = DECK_STAGE.match(leaf)
        if parent and m and m.group(1):
            groups.setdefault((parent, m.group(1)), {})[d.id] = int(m.group(2))
    for (parent, prefix), dids in sorted(groups.items()):
        if len(dids) < 2:
            continue
        rows = col.db.all(f"select id, did from cards where did in ({','.join(map(str, dids))})")
        chains[f"{prefix} {min(dids.values())}–{max(dids.values())}"] = {cid: dids[did] for cid, did in rows}
    return chains


def apply_stages(col, dry_run):
    """Pour chaque chaîne : l'étape N n'est ouverte que si, dans chaque étape
    précédente, au moins 80 % des cartes sont passées en révision. Les cartes
    nouvelles des étapes encore fermées sont suspendues (tag
    « etape_verrou ») ; celles des étapes ouvertes sont réactivées —
    seulement si c'est ce verrou qui les avait suspendues (jamais une carte
    « a_corriger »). Les cartes déjà commencées ne sont jamais touchées.
    Renvoie [(chaîne, étape ouverte la plus haute, {étape: (révision, total)},
    réactivées, suspendues)]."""
    chains = stage_chains(col)
    if not chains:
        return []
    flagged = set(col.find_notes("tag:a_corriger"))
    results, to_lock, to_unlock = [], [], []
    for name, stage_of in chains.items():
        rows = col.db.all(f"select id, nid, type, queue from cards where id in ({','.join(map(str, stage_of))})")
        counts = {}
        for cid, nid, ctype, _ in rows:
            if nid in flagged:
                continue
            done, total = counts.get(stage_of[cid], (0, 0))
            counts[stage_of[cid]] = (done + (ctype == 2), total + 1)
        if not counts:
            continue
        first = min(counts)
        open_upto = first
        for st in sorted(counts):
            if st > open_upto:
                break
            done, total = counts[st]
            if st == open_upto and total and done / total >= STAGE_UNLOCK_RATIO:
                open_upto = st + 1
        open_upto = min(open_upto, max(counts))
        nids = {nid for _, nid, _, _ in rows}
        locked_nids = {nid for nid, tags in col.db.all(
            f"select id, tags from notes where id in ({','.join(map(str, nids))})")
            if STAGE_LOCK_TAG in tags.split()}
        lock = [cid for cid, nid, ctype, queue in rows
                if stage_of[cid] > open_upto and ctype == 0 and queue != -1 and nid not in flagged]
        unlock = [cid for cid, nid, _, queue in rows
                  if stage_of[cid] <= open_upto and queue == -1 and nid in locked_nids and nid not in flagged]
        to_lock += lock
        to_unlock += unlock
        results.append((name, open_upto, counts, len(unlock), len(lock)))
    if not dry_run:
        if to_lock:
            col.sched.suspend_cards(to_lock)
            col.tags.bulk_add(list({col.get_card(c).nid for c in to_lock}), STAGE_LOCK_TAG)
        if to_unlock:
            col.sched.unsuspend_cards(to_unlock)
            col.tags.bulk_remove(list({col.get_card(c).nid for c in to_unlock}), STAGE_LOCK_TAG)
    return results


def main():
    ap = argparse.ArgumentParser(
        description="Pousse la progression d'Anki Trainer dans la collection Anki locale"
    )
    ap.add_argument("stats", nargs="*",
                    help="Fichiers JSON exportés (défaut : ~/Downloads/*_stats*.json)")
    ap.add_argument("--profile", help="Profil Anki (si plusieurs)")
    ap.add_argument("--collection", help="Chemin explicite vers un collection.anki2")
    ap.add_argument("--dry-run", action="store_true", help="N'écrit rien")
    args = ap.parse_args()

    try:
        from anki.collection import Collection
        from anki.consts import CARD_TYPE_REV, QUEUE_TYPE_REV
        from anki.errors import NotFoundError
    except ImportError:
        sys.exit("Le paquet 'anki' est requis : pip install anki")

    paths = args.stats or sorted(glob.glob(os.path.expanduser("~/Downloads/*_stats*.json")))
    entries = load_latest_entries(paths)
    flagged = load_flagged(paths)
    edits = load_edits(paths)
    print(f"{len(paths)} fichier(s) de stats, {len(entries)} carte(s) étudiée(s) dans Anki Trainer.")

    col_path = os.path.abspath(args.collection) if args.collection else find_collection(args.profile)
    if not args.collection and anki_is_running():
        sys.exit("Anki est ouvert : ferme-le d'abord (sinon la collection est verrouillée).")

    print(f"Collection : {col_path}")
    col = Collection(col_path)
    try:
        if not args.dry_run:
            backups = os.path.join(os.path.dirname(col_path), "backups")
            os.makedirs(backups, exist_ok=True)
            col.create_backup(backup_folder=backups, force=True, wait_for_completion=True)
            print(f"  sauvegarde créée dans {backups}")

        add_perso_notes(col, args.dry_run)

        today = col.sched.today
        today_stamp = int(time.time() // 86400)  # même jour "UTC" que dayStamp() côté app
        updated = newer_in_anki = missing = regraduated = 0

        for cid_str, srs in entries.items():
            try:
                cid = int(cid_str)
            except ValueError:
                continue  # pas dans Anki (ex. cartes de chansons)
            try:
                card = col.get_card(cid)
            except NotFoundError:
                missing += 1
                continue

            last_anki = col.db.scalar("select max(id) from revlog where cid = ?", cid) or 0
            if last_anki >= srs["lastReview"]:
                newer_in_anki += 1
                continue

            interval = int(srs.get("interval") or 0)
            if srs.get("state") in ("learning", "relearning") or interval < 1:
                interval = 1
                due_in = 1
                regraduated += 1
            else:
                due_in = int(srs.get("due", today_stamp + interval)) - today_stamp

            last_ivl = card.ivl
            card.type = CARD_TYPE_REV
            card.queue = QUEUE_TYPE_REV
            card.ivl = interval
            card.factor = max(1300, round(float(srs.get("ease", 2.5)) * 1000))
            card.reps = int(srs.get("reps", card.reps))
            card.lapses = int(srs.get("lapses", card.lapses))
            card.due = today + due_in
            updated += 1
            if args.dry_run:
                continue
            col.update_card(card)

            # Entrée d'historique "Manuel" à l'heure de la révision dans l'app
            # (id de revlog = timestamp ms, doit être unique).
            rid = int(srs["lastReview"])
            while col.db.scalar("select 1 from revlog where id = ?", rid):
                rid += 1
            col.db.execute(
                "insert into revlog (id, cid, usn, ease, ivl, lastIvl, factor, time, type)"
                " values (?, ?, ?, 0, ?, ?, ?, 0, ?)",
                rid, cid, -1, interval, last_ivl, card.factor, REVLOG_MANUAL,
            )
        new_today = count_new_studied_today(col, args.dry_run)
        flagged_rows = mark_flagged(col, flagged, args.dry_run)
        vocab_moved = place_vocab_levels(col, args.dry_run)
        stages = apply_stages(col, args.dry_run)
    finally:
        col.close()

    verb = "seraient mises à jour" if args.dry_run else "mise(s) à jour"
    print(f"  ✓ {updated} carte(s) {verb}"
          + (f" ({regraduated} en apprentissage → révision à 1 jour)" if regraduated else ""))
    if newer_in_anki:
        print(f"  = {newer_in_anki} déjà à jour (révisées plus récemment dans Anki, ou déjà synchronisées)")
    if missing:
        print(f"  ⚠ {missing} id(s) de carte absents de cette collection", file=sys.stderr)
    if vocab_moved:
        print(f"  ✓ Vocabulaire : {vocab_moved} carte(s) {'seraient rangées' if args.dry_run else 'rangée(s)'} dans leur niveau")
    for name, n in new_today:
        print(f"  ✓ {name} : {n} nouvelle(s) carte(s) comptée(s) comme déjà vue(s) aujourd'hui")
    if flagged_rows:
        verb = "seraient marquées" if args.dry_run else "drapeau rouge, tag « a_corriger », suspendue(s)"
        print(f"\n🚩 {len(flagged_rows)} carte(s) marquée(s) dans l'appli à relire ({verb}) :")
        for cid, deck, front, back in flagged_rows:
            print(f"   cid:{cid}  [{deck.split('::')[-1]}]  {front}  →  {back}")
            v = flagged.get(str(cid))
            if isinstance(v, dict) and v.get("c"):
                print(f"      💬 {v['c']}")
    if edits:
        print(f"\n✏️ {len(edits)} carte(s) modifiée(s) dans l'appli (📝 Relecture) — à reporter dans Anki si besoin :")
        for cid, e in edits.items():
            print(f"   cid:{cid}  " + "  ·  ".join(f"{k}: {plain(' '.join(v) if isinstance(v, list) else str(v or ''))}" for k, v in (e.get("f") or {}).items() if k != "notes"))
    for name, open_upto, counts, unlocked, locked in stages:
        detail = " · ".join(f"{s}: {d}/{t}" for s, (d, t) in sorted(counts.items()))
        print(f"  🔓 {name} : ouvert jusqu'à {open_upto} sur {max(counts)}  (cartes en révision — {detail})")
        if unlocked:
            print(f"     ✓ {unlocked} carte(s) {'seraient réactivées' if args.dry_run else 'réactivée(s)'} (étape débloquée)")
        if locked:
            print(f"     ✓ {locked} carte(s) nouvelle(s) {'seraient suspendues' if args.dry_run else 'suspendue(s)'} en attendant leur étape")
    if updated and not args.dry_run:
        print("\n→ Ouvre Anki et synchronise : la progression part sur AnkiWeb.")


if __name__ == "__main__":
    main()
