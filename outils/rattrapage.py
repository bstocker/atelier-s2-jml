#!/usr/bin/env python3
"""Charge la solution des exercices 1 à N pour pouvoir continuer (make rattrapage EX=N).

Vos fichiers sont d'abord sauvegardés dans travail/.sauvegarde/<horodatage>/.
Les exercices déjà réussis ne sont pas remplacés.
"""
import shutil
import sys
from datetime import datetime

from contexte import RACINE, TRAVAIL
import verifier

SOL = RACINE / "rattrapage"


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or not 1 <= int(sys.argv[1]) <= 7:
        print("Usage : make rattrapage EX=<1 à 7>")
        return 1
    n = int(sys.argv[1])
    sauvegarde = TRAVAIL / ".sauvegarde" / datetime.now().strftime("%Y%m%d-%H%M%S")
    for num, _, fn, _ in verifier.EXERCICES[:n]:
        if verifier.executer(fn).ok:
            print(f"  ✔ exercice {num} déjà réussi, votre version est gardée")
            continue
        sauvegarde.mkdir(parents=True, exist_ok=True)
        f = next(SOL.glob(f"ex{num}_*"))
        if (TRAVAIL / f.name).exists():
            shutil.copy2(TRAVAIL / f.name, sauvegarde / f.name)
        shutil.copy2(f, TRAVAIL / f.name)
        sys.modules.pop(f.stem, None)
        print(f"  ↺ {f.name} chargé (votre version : {sauvegarde.relative_to(RACINE)}/{f.name})")
    print(f"\nLisez la solution, puis passez à l'exercice {n + 1 if n < 7 else '+'}.")
    if n >= 2:
        print("L'exercice 2 demande aussi la commande ldapmodify du README, dans votre annuaire.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
