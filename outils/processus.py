#!/usr/bin/env python3
"""Produit livrables/processus-jml.md à partir de l'exercice 7 (make processus)."""
from __future__ import annotations

import sys

import yaml

from contexte import LIVRABLES, TRAVAIL
import verifier

TITRES = {"arrivee": "Arrivée", "mutation": "Mutation", "depart": "Départ", "fin_mission_prestataire": "Fin de mission d'un prestataire"}
CAS = {"saisonnier": "Saisonnier en caisse", "poste_partage": "Poste de caisse partagé", "adherent": "Adhérent (chef d'entreprise)"}


def cellule(v) -> str:
    if isinstance(v, list):
        return "<br>".join(f"{n}. {x}" for n, x in enumerate(v, 1))
    return "sans limite" if v is None else str(v).replace("|", "/").replace("\n", " ")


def main() -> int:
    r = verifier.executer(verifier.ex7)
    if not r.ok:
        print("Terminez d'abord l'exercice 7 :")
        for e in r.erreurs:
            print(f"  → {e}")
        return 1
    d = yaml.safe_load((TRAVAIL / "ex7_processus.yaml").read_text(encoding="utf-8"))
    t = ["# Processus de cycle de vie des identités du Groupement Alcyon", "",
         "Livrable fil rouge n° 2 · séance 2 · organisation fictive", "", "## Vue d'ensemble", "",
         "```mermaid", "flowchart LR", "  SIRH[SIRH<br>salariés] --> S[Scripts JML]", "  C[Contrat<br>prestataires] --> S",
         "  M[Adhérent<br>magasins] --> S", "  R[Matrice<br>d'habilitations] --> S", "  S --> A[(Annuaire)]",
         "  S --> J[Journal]", "  A -.réconciliation.-> SIRH", "```", "", "## Qui fait quoi, et quand", "",
         "| Événement | Source | Déclencheur | Responsable | Délai | Actions | Preuve |", "|---|---|---|---|---|---|---|"]
    for k, titre in TITRES.items():
        p = d["processus"][k]
        delai = "le jour même" if p["delai_heures"] == 0 else f"{p['delai_heures']} h"
        t.append(f"| **{titre}** | {cellule(p['source'])} | {cellule(p['declencheur'])} | {cellule(p['responsable'])} | "
                 f"{delai} | {cellule(p['actions'])} | {cellule(p['preuve'])} |")
    t += ["", "## Les identités en magasin", "", "| Cas | Compte | Source | Connexion | Durée max. | Au départ | Traçabilité |",
          "|---|---|---|---|---|---|---|"]
    for k, titre in CAS.items():
        c = d["magasins"][k]
        duree = "sans limite" if c.get("duree_max_jours") is None else f"{c['duree_max_jours']} j"
        t.append(f"| **{titre}** | {cellule(c['compte'])} | {cellule(c['source'])} | {cellule(c['connexion'])} | {duree} | "
                 f"{cellule(c['si_depart'])} | {cellule(c['tracabilite'])} |")
    LIVRABLES.mkdir(exist_ok=True)
    (LIVRABLES / "processus-jml.md").write_text("\n".join(t) + "\n", encoding="utf-8")
    print("Livrable produit : livrables/processus-jml.md (clic droit → Open Preview). Pensez à le pousser sur GitHub.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
