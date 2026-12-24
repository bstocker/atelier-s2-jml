#!/usr/bin/env python3
"""Démarre, arrête ou remet à zéro l'annuaire OpenLDAP de l'atelier.

    python outils/serveur.py demarrer    # garde les données si elles existent
    python outils/serveur.py reinitialiser  # repart de annuaire/initial.ldif
    python outils/serveur.py arreter
"""
from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / ".annuaire"
PORT = 1389
ADMIN, MDP = "cn=admin,dc=alcyon,dc=example", "alcyon-demo"
SLAPD = shutil.which("slapd") or "/usr/sbin/slapd"


def ouvert(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def port_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def lancer(dossier: Path, port: int) -> None:
    """Lance slapd dans `dossier` et charge les données initiales si la base est vide."""
    if not Path(SLAPD).exists():
        sys.exit("OpenLDAP (slapd) n'est pas installé ici. Ouvrez l'atelier dans son Codespace.")
    donnees = dossier / "donnees"
    neuf = not (donnees / "data.mdb").exists()
    donnees.mkdir(parents=True, exist_ok=True)
    modele = (RACINE / "annuaire" / "slapd.conf.modele").read_text(encoding="utf-8")
    conf = dossier / "slapd.conf"
    conf.write_text(modele.replace("@RACINE@", str(RACINE)).replace("@DOSSIER@", str(dossier)), encoding="utf-8")
    r = subprocess.run([SLAPD, "-f", str(conf), "-h", f"ldap://127.0.0.1:{port}"], capture_output=True, text=True)
    for _ in range(100):
        if ouvert(port):
            break
        time.sleep(0.05)
    else:
        sys.exit(f"L'annuaire ne démarre pas.\n{r.stderr.strip()}")
    if neuf:
        r = subprocess.run(["ldapadd", "-x", "-H", f"ldap://127.0.0.1:{port}", "-D", ADMIN, "-w", MDP,
                            "-f", str(RACINE / "annuaire" / "initial.ldif")], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"Chargement des données impossible.\n{r.stderr.strip()}")


def vivant(pid: int) -> bool:
    """Faux si le processus est terminé, même si le conteneur ne l'a pas encore nettoyé (état Z)."""
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except (FileNotFoundError, ProcessLookupError):
        return False


def stopper(dossier: Path) -> None:
    pid = dossier / "slapd.pid"
    if not pid.exists():
        return
    try:
        n = int(pid.read_text())
        os.kill(n, signal.SIGTERM)
        for _ in range(200):
            if not vivant(n):
                break
            time.sleep(0.025)
    except (ProcessLookupError, ValueError):
        pass
    pid.unlink(missing_ok=True)


def main() -> int:
    action = sys.argv[1] if len(sys.argv) > 1 else "demarrer"
    if action == "arreter":
        stopper(DOSSIER)
        print("Annuaire arrêté.")
        return 0
    if action == "reinitialiser":
        stopper(DOSSIER)
        shutil.rmtree(DOSSIER, ignore_errors=True)
    if not ouvert(PORT):
        lancer(DOSSIER, PORT)
    print(f"Annuaire prêt sur ldap://localhost:{PORT} (base dc=alcyon,dc=example)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
