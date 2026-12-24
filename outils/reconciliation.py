#!/usr/bin/env python3
"""Lance votre réconciliation sur VOTRE annuaire (make reconciliation)."""
from __future__ import annotations

import sys

from contexte import charger, effectif, matrice
from annuaire import ACompleter, Annuaire, ErreurAnnuaire

TITRES = {"partis_encore_actifs": "Partis selon le SIRH, compte encore actif",
          "presents_sans_compte": "Présents selon le SIRH, sans compte actif",
          "droits_en_trop": "Droits non prévus par la matrice",
          "sans_proprietaire": "Comptes hors SIRH sans responsable"}


def main() -> int:
    try:
        a = Annuaire()
        e = charger("ex8_reconciliation").reconcilier(a, effectif(), matrice())
    except (ErreurAnnuaire, ACompleter) as err:
        print(f"→ {err}")
        return 1
    total = 0
    print("\nRéconciliation SIRH / annuaire\n")
    for cle, titre in TITRES.items():
        v = e[cle]
        total += len(v)
        print(f"  {titre} : {len(v)}")
        for x in v:
            print(f"      {x}" + (f" : {', '.join(v[x])}" if isinstance(v, dict) else ""))
    actifs = sum(1 for c in a.comptes() if c.actif)
    print(f"\n  {total} écart(s) pour {actifs} comptes actifs.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
