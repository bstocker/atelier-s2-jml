#!/usr/bin/env python3
"""Applique vos scripts validés à VOTRE annuaire, avec les vrais fichiers RH (make jouer)."""
from __future__ import annotations

import sys

from contexte import JOUR, LIVRABLES, charger, lire_csv, matrice
import verifier
from annuaire import Annuaire, ErreurAnnuaire

VERBES = {"creer": "créé dans", "modifier": "fiche mise à jour :", "ajouter_groupe": "+", "retirer_groupe": "-",
          "verrouiller": "verrouillé", "deplacer": "déplacé dans"}


def main() -> int:
    try:
        a = Annuaire()
    except ErreurAnnuaire as e:
        print(e)
        return 1
    m = matrice()
    prets = {n: verifier.executer(f).ok for n, f in (("3", verifier.ex3), ("4", verifier.ex4), ("5", verifier.ex5), ("6", verifier.ex6))}
    lignes: list[str] = []

    def dire(texte: str) -> None:
        print(texte)
        lignes.append(texte)

    def jouer(titre: str, fn) -> None:
        debut = len(a.journal)
        try:
            fn()
        except ValueError as e:
            dire(f"  ✘ {titre} : refusé, {e}")
            return
        faits = a.journal[debut:]
        dire(f"  {'✔' if faits else '='} {titre}{'' if faits else ' : déjà fait, rien à changer'}")
        for op, uid, detail in faits:
            dire(f"      {uid:<20} {VERBES[op]} {detail}".rstrip())

    dire(f"Mouvements du {JOUR}")
    fonctions = {"ARRIVEE": ("3", lambda rh: charger("ex3_arrivee").arrivee(a, rh, m)),
                 "MUTATION": ("4", lambda rh: charger("ex4_mutation").mutation(a, rh, m)),
                 "DEPART": ("5", lambda rh: charger("ex5_depart").depart(a, rh, JOUR))}
    for rh in lire_csv("mouvements-rh.csv"):
        titre = f"{rh['evenement']} {rh['prenom']} {rh['nom']} ({rh['matricule']}, effet {rh['date_effet']})"
        ex, fn = fonctions[rh["evenement"]]
        if rh["date_effet"] > JOUR:
            dire(f"  … {titre} : date d'effet future, à traiter plus tard")
        elif not prets[ex]:
            dire(f"  ○ {titre} : en attente de l'exercice {ex}")
        else:
            jouer(titre, lambda: fn(rh))
    if prets["6"]:
        mod = charger("ex6_prestataire")
        for d in lire_csv("demandes-prestataires.csv"):
            jouer(f"PRESTATAIRE {d['prenom']} {d['nom']} ({d['reference']})", lambda: mod.accueillir(a, d, m, JOUR))
        resultat = {}
        jouer("EXPIRATION des missions terminées", lambda: resultat.update(zip(("d", "s"), mod.expirer(a, JOUR))))
        if resultat.get("s"):
            dire(f"  ! Sans date de fin, à traiter avec le métier : {', '.join(resultat['s'])}")
    else:
        dire("  ○ Prestataires : en attente de l'exercice 6")
    if a.journal:
        LIVRABLES.mkdir(exist_ok=True)
        with open(LIVRABLES / "journal-jml.txt", "a", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n\n")
        print("\nPreuve ajoutée dans livrables/journal-jml.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
