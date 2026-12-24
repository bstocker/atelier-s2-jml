"""Chemins, date du jour simulée et lecture des données de l'atelier."""
from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
TRAVAIL, DONNEES, LIVRABLES = RACINE / "travail", RACINE / "donnees", RACINE / "livrables"
JOUR = "2027-01-14"  # la date est figée pour que tout le monde obtienne les mêmes résultats

sys.dont_write_bytecode = True
for d in (RACINE / "outils", TRAVAIL):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))


def lire_csv(nom: str) -> list[dict]:
    with open(DONNEES / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def matrice() -> dict:
    return yaml.safe_load((DONNEES / "matrice-roles.yaml").read_text(encoding="utf-8"))


def effectif() -> dict[str, dict]:
    return {ligne["matricule"]: ligne for ligne in lire_csv("effectif-rh.csv")}


def charger(nom: str):
    """Importe travail/<nom>.py."""
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, TRAVAIL / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module
