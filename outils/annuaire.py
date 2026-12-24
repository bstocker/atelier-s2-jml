"""Petite bibliothèque pour parler à l'annuaire en français.

Vous n'avez pas à modifier ce fichier. Voici ce que vos scripts peuvent utiliser :

    annuaire.par_matricule("A00103")      → le compte, ou None s'il n'existe pas
    annuaire.par_uid("ilefort")           → le compte, ou None
    annuaire.comptes("Prestataires")      → la liste des comptes d'une branche (toutes si vide)
    annuaire.creer("Personnes", uid, {...})   → crée le compte et le renvoie
    annuaire.modifier(compte, {...})          → remplace des attributs
    annuaire.ajouter_groupe(compte, "GRP-WMS")
    annuaire.retirer_groupe(compte, "GRP-WMS")
    annuaire.verrouiller(compte)              → plus aucune connexion possible
    annuaire.deplacer(compte, "Desactives")   → change de branche

    compte.uid, compte.matricule, compte.branche, compte.dn
    compte.actif                → False si le compte est verrouillé
    compte.groupes              → l'ensemble de ses groupes, ex. {"GRP-WMS", "GRP-M365"}
    compte["title"]             → la valeur d'un attribut ("" s'il est vide)
"""
from __future__ import annotations

import secrets
import unicodedata

import warnings  # noqa: E402

warnings.filterwarnings("ignore")

from ldap3 import ALL_ATTRIBUTES, BASE, MODIFY_ADD, MODIFY_DELETE, MODIFY_REPLACE, SUBTREE, Connection, Server  # noqa: E402
from ldap3.core.exceptions import LDAPException  # noqa: E402
from ldap3.utils.conv import escape_filter_chars  # noqa: E402

BASE_DN = "dc=alcyon,dc=example"
ADMIN, MDP = f"cn=admin,{BASE_DN}", "alcyon-demo"
BRANCHES = ("Personnes", "Prestataires", "Magasins", "Services", "Desactives")
VERROU = "000001010000Z"  # valeur prévue par la politique de mots de passe : verrouillé sans limite de durée


class ErreurAnnuaire(Exception):
    """L'annuaire a refusé l'opération."""


class ACompleter(Exception):
    """Une étape de l'exercice reste à écrire."""


def a_completer(etape: str):
    raise ACompleter(etape)


def normaliser(texte: str) -> str:
    """« N'Guyen-Petit » → « nguyenpetit » : minuscules, sans accent, ni espace, ni ponctuation."""
    sans_accent = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in sans_accent if c.isascii() and c.isalnum())


def droits_attendus(metier: str, site: str, matrice: dict, type_identite: str = "salarie") -> set[str]:
    """Les groupes prévus par la matrice : socle + métier (RBAC) + site (ABAC)."""
    if metier not in matrice["metiers"]:
        raise ValueError(f"Métier inconnu dans la matrice : {metier!r}")
    droits = set(matrice["socle"][type_identite]) | set(matrice["metiers"][metier])
    if site in matrice["sites"]:
        droits.add(matrice["sites"][site])
    return droits


class Compte:
    def __init__(self, annuaire: "Annuaire", dn: str) -> None:
        self._annuaire, self.dn = annuaire, dn

    def _lire(self) -> dict:
        c = self._annuaire.cnx
        c.search(self.dn, "(objectClass=*)", BASE, attributes=[ALL_ATTRIBUTES, "memberOf", "pwdAccountLockedTime"])
        return c.response[0]["attributes"] if c.response else {}

    def __getitem__(self, attribut: str) -> str:
        v = self._lire().get(attribut, "")
        if isinstance(v, list):
            v = v[0] if v else ""
        return str(v or "")

    @property
    def uid(self) -> str:
        return self.dn.split(",")[0].split("=", 1)[1]

    @property
    def branche(self) -> str:
        return self.dn.split(",")[1].split("=", 1)[1]

    @property
    def matricule(self) -> str:
        return self["employeeNumber"]

    @property
    def groupes(self) -> set[str]:
        v = self._lire().get("memberOf") or []
        v = [v] if isinstance(v, str) else v
        return {g.split(",")[0].split("=", 1)[1] for g in v}

    @property
    def actif(self) -> bool:
        return not self._lire().get("pwdAccountLockedTime")

    def __repr__(self) -> str:
        return f"<{self.uid} ({self.branche}, {'actif' if self.actif else 'verrouillé'})>"


class Annuaire:
    def __init__(self, port: int = 1389) -> None:
        self.port = port
        self.journal: list[tuple[str, str, str]] = []  # (opération, uid, détail) : la preuve de ce qui a été fait
        try:
            self.cnx = Connection(Server("127.0.0.1", port=port), ADMIN, MDP, auto_bind=True)
        except LDAPException as e:
            raise ErreurAnnuaire("Annuaire injoignable. Lancez d'abord : make annuaire") from e

    # ------------------------------------------------------------------ lecture
    def _chercher(self, filtre: str, base: str = BASE_DN) -> list[Compte]:
        self.cnx.search(base, f"(&(objectClass=inetOrgPerson){filtre})", SUBTREE, attributes=["uid"])
        return [Compte(self, e["dn"]) for e in self.cnx.response if e.get("type") == "searchResEntry"]

    def par_matricule(self, matricule: str) -> Compte | None:
        if not matricule:
            return None
        r = self._chercher(f"(employeeNumber={escape_filter_chars(matricule)})")
        return r[0] if r else None

    def par_uid(self, uid: str) -> Compte | None:
        r = self._chercher(f"(uid={escape_filter_chars(uid)})") if uid else []
        return r[0] if r else None

    def comptes(self, branche: str = "") -> list[Compte]:
        base = f"ou={branche},{BASE_DN}" if branche else BASE_DN
        return sorted(self._chercher("(uid=*)", base), key=lambda c: c.uid)

    def peut_se_connecter(self, compte: Compte, mot_de_passe: str) -> bool:
        c = Connection(Server("127.0.0.1", port=self.port), compte.dn, mot_de_passe)
        ok = c.bind()
        c.unbind()
        return ok

    # ----------------------------------------------------------------- écriture
    def _fait(self, operation: str, compte: Compte, detail: str = "") -> None:
        if self.cnx.result["result"] != 0:
            r = self.cnx.result
            raise ErreurAnnuaire(f"{operation} {compte.uid} : refus de l'annuaire ({r['description']} {r['message']})".strip())
        self.journal.append((operation, compte.uid, detail))

    def creer(self, branche: str, uid: str, attributs: dict) -> Compte:
        if branche not in BRANCHES:
            raise ErreurAnnuaire(f"Branche inconnue : {branche!r}. Choix : {', '.join(BRANCHES)}")
        if not isinstance(uid, str) or not uid:
            raise ErreurAnnuaire("L'identifiant (uid) est vide.")
        c = Compte(self, f"uid={uid},ou={branche},{BASE_DN}")
        propres = {k: v for k, v in attributs.items() if v not in (None, "")}
        # Mot de passe aléatoire, à remettre à la personne par un autre canal, à changer à la 1re connexion.
        propres.setdefault("userPassword", secrets.token_urlsafe(12))
        self.cnx.add(c.dn, ["inetOrgPerson", "alcyonIdentite"], {"uid": uid, **propres})
        self._fait("creer", c, branche)
        return c

    def modifier(self, compte: Compte, attributs: dict) -> None:
        attributs = {k: v for k, v in attributs.items() if compte[k] != str(v or "")}
        if not attributs:
            return  # rien ne change : on n'écrit pas
        self.cnx.modify(compte.dn, {k: [(MODIFY_REPLACE, [v] if v not in (None, "") else [])]
                                    for k, v in attributs.items()})
        self._fait("modifier", compte, ", ".join(attributs))

    def ajouter_groupe(self, compte: Compte, groupe: str) -> None:
        if groupe in compte.groupes:
            return
        self.cnx.modify(f"cn={groupe},ou=Groupes,{BASE_DN}", {"member": [(MODIFY_ADD, [compte.dn])]})
        self._fait("ajouter_groupe", compte, groupe)

    def retirer_groupe(self, compte: Compte, groupe: str) -> None:
        if groupe not in compte.groupes:
            return
        self.cnx.modify(f"cn={groupe},ou=Groupes,{BASE_DN}", {"member": [(MODIFY_DELETE, [compte.dn])]})
        self._fait("retirer_groupe", compte, groupe)

    def verrouiller(self, compte: Compte) -> None:
        if not compte.actif:
            return
        self.cnx.modify(compte.dn, {"pwdAccountLockedTime": [(MODIFY_REPLACE, [VERROU])]})
        self._fait("verrouiller", compte)

    def deplacer(self, compte: Compte, branche: str) -> None:
        if compte.branche == branche:
            return
        self.cnx.modify_dn(compte.dn, f"uid={compte.uid}", new_superior=f"ou={branche},{BASE_DN}")
        self._fait("deplacer", compte, branche)
        compte.dn = f"uid={compte.uid},ou={branche},{BASE_DN}"
