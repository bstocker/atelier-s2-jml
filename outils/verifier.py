#!/usr/bin/env python3
"""Vérification automatique de l'atelier S2 (cycle de vie des identités).

    python outils/verifier.py        # tous les exercices
    python outils/verifier.py 3      # seulement l'exercice 3
    python outils/verifier.py --ci   # code retour 1 si un exercice du socle échoue

Vos scripts sont essayés sur un annuaire NEUF et temporaire, jamais sur le vôtre :
vous pouvez donc vous tromper et relancer autant de fois que vous voulez.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import traceback
from contextlib import contextmanager
from pathlib import Path

import yaml

from contexte import JOUR, TRAVAIL, charger, effectif, lire_csv, matrice
import serveur
from annuaire import ACompleter, Annuaire, ErreurAnnuaire, droits_attendus

VERT, ROUGE, JAUNE, GRIS, GRAS, FIN = "\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[1m", "\033[0m"
MDP_DEMO = "Demo-2027!"
CI = False


class Resultat:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.infos: list[str] = []

    def err(self, m: str) -> None:
        self.erreurs.append(m)

    def info(self, m: str) -> None:
        self.infos.append(m)

    def verifie(self, condition: bool, message: str) -> bool:
        if not condition:
            self.err(message)
        return bool(condition)

    @property
    def ok(self) -> bool:
        return not self.erreurs


@contextmanager
def annuaire_neuf():
    dossier = Path(tempfile.mkdtemp(prefix="annuaire-"))
    port = serveur.port_libre()
    try:
        serveur.lancer(dossier, port)
        a = Annuaire(port)
        try:
            yield a
        finally:
            a.cnx.unbind()
    finally:
        serveur.stopper(dossier)
        shutil.rmtree(dossier, ignore_errors=True)


def charger_yaml(nom: str, r: Resultat) -> dict | None:
    try:
        d = yaml.safe_load((TRAVAIL / nom).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        ou = f" (vers la ligne {m.line + 1})" if m else ""
        r.err(f"travail/{nom} n'est pas un YAML valide{ou}. Vérifiez l'indentation (2 espaces) et les « : ».")
        return None


def vide(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


def ensemble(v) -> set[str]:
    return {str(x).strip() for x in v} if isinstance(v, list) else ({str(v).strip()} if v else set())


def ecart(r: Resultat, titre: str, obtenu: set, attendu: set) -> bool:
    """Compare deux ensembles de groupes et explique la différence."""
    manque, trop = attendu - obtenu, obtenu - attendu
    if manque:
        r.err(f"{titre} : il manque {', '.join(sorted(manque))}.")
    if trop:
        r.err(f"{titre} : en trop {', '.join(sorted(trop))}.")
    return not (manque or trop)


def mouvement(evenement: str, matricule: str) -> dict:
    return next(m for m in lire_csv("mouvements-rh.csv")
                if m["evenement"] == evenement and m["matricule"] == matricule)


# --------------------------------------------------------------------------- exercices

def ex1() -> Resultat:
    r = Resultat()
    d = charger_yaml("ex1_exploration.yaml", r)
    if d is None:
        return r
    with annuaire_neuf() as a:
        nb = len(a.comptes("Personnes"))
        metier = a.par_uid("ncherif")["title"]
        k = a.par_uid("kbenali")
        trop = k.groupes - droits_attendus("acheteur", "SIEGE", matrice())
        sans_fin = {c.uid for c in a.comptes("Prestataires") if not c["alcyonDateFin"]}
        svc = {c.uid for c in a.comptes("Services") if "GRP-ADMIN-SERVEURS" in c.groupes}
    r.verifie(d.get("nb_personnes") == nb, "Q1 : ce n'est pas le bon nombre. Comptez les lignes « dn: uid= » de la branche ou=Personnes.")
    r.verifie(str(d.get("metier_ncherif") or "").strip() == metier, "Q2 : recopiez la valeur exacte de l'attribut title de ncherif.")
    r.verifie(str(d.get("attribut_lien_rh") or "").strip().lower() == "employeenumber",
              "Q3 : cherchez l'attribut qui contient le matricule (A00...). L'uid et le nom peuvent changer, pas lui.")
    rep = ensemble(d.get("groupes_en_trop_kbenali"))
    if rep != trop:
        r.err("Q4 : la liste n'est pas exacte. Groupes de kbenali, moins socle salarié, moins ligne « acheteur », moins site SIEGE.")
    if ensemble(d.get("prestataires_sans_date_fin")) != sans_fin:
        r.err("Q5 : la liste n'est pas exacte. Sur ou=Prestataires, réunissez les deux conditions dans un seul filtre : \"(&(condition 1)(condition 2))\".")
    if ensemble(d.get("services_administrateurs")) != svc:
        r.err("Q6 : la liste n'est pas exacte. Lisez l'attribut member de cn=GRP-ADMIN-SERVEURS.")
    acc = d.get("lecture_anonyme_acceptable")  # « non » sans guillemets devient False en YAML
    r.verifie(acc is False or str(acc).strip().lower() == "non", "Q7 : que peut faire un attaquant avec la liste des comptes et des administrateurs ?")
    r.verifie(not vide(d.get("pourquoi")), "Q7 : expliquez votre réponse en une phrase (champ « pourquoi »).")
    if r.ok:
        r.info("kbenali peut commander, saisir la facture ET payer : c'est un cumul de droits à risque (séance 4).")
        r.info("svc-sauvegarde2 et adm-orbis-jlemaire : les comptes de l'incident. Coupés dans l'AD, oubliés ici.")
    return r


def ex2() -> Resultat:
    r = Resultat()
    texte = (TRAVAIL / "ex2_arrivee_manuelle.ldif").read_text(encoding="utf-8")
    actif = "\n".join(l for l in texte.splitlines() if not l.startswith("#"))
    if "..." in actif:
        r.err("Il reste des « ... » à remplacer dans travail/ex2_arrivee_manuelle.ldif.")
        return r
    with annuaire_neuf() as a:
        p = subprocess.run(["ldapmodify", "-x", "-H", f"ldap://127.0.0.1:{a.port}", "-D", serveur.ADMIN,
                            "-w", serveur.MDP, "-f", str(TRAVAIL / "ex2_arrivee_manuelle.ldif")],
                           capture_output=True, text=True)
        if p.returncode:
            r.err("L'annuaire refuse le fichier : " + " ".join(p.stderr.split()))
            return r
        c = a.par_matricule("A00400")
        if not r.verifie(c is not None, "Aucun compte avec le matricule (employeeNumber) A00400."):
            return r
        r.verifie(c.uid == "evernier", f"uid « {c.uid} » : la règle est initiale du prénom + nom, en minuscules.")
        r.verifie(c["title"] == "preparateur", f"Métier (title) : « {c['title']} » au lieu de « preparateur ».")
        r.verifie(c["departmentNumber"] == "ENT-05", "Site (departmentNumber) : ENT-05 attendu.")
        r.verifie(c["manager"].startswith("uid=fdiallo,"), "Responsable (manager) : le dn de fdiallo est attendu.")
        ecart(r, "Droits", c.groupes, droits_attendus("preparateur", "ENT-05", matrice()))
    if not CI:
        try:
            if Annuaire().par_matricule("A00400") is None:
                r.err("Le fichier est correct, mais le compte n'est pas encore dans VOTRE annuaire : lancez la commande ldapmodify du README.")
        except ErreurAnnuaire as e:
            r.err(str(e))
    if r.ok:
        r.info("Combien de temps pour UNE arrivée ? Alcyon en compte plusieurs centaines par mois.")
    return r


def ex3() -> Resultat:
    r = Resultat()
    m = matrice()
    with annuaire_neuf() as a:
        arrivee = charger("ex3_arrivee").arrivee
        for matricule, uid, pourquoi in (
                ("A00401", "cmoreau2", "cmoreau existe déjà (Claire Moreau)"),
                ("A00402", "enguyenpetit", "accents, apostrophe et tiret disparaissent"),
                ("A00404", "cmoreau3", "cmoreau et cmoreau2 existent déjà")):
            rh = mouvement("ARRIVEE", matricule)
            arrivee(a, rh, m)
            c = a.par_matricule(matricule)
            qui = f"{rh['prenom']} {rh['nom']}"
            if not r.verifie(c is not None, f"{qui} : aucun compte avec le matricule {matricule} (attribut employeeNumber)."):
                return r
            r.verifie(c.uid == uid, f"{qui} : uid « {c.uid} » au lieu de « {uid} » ({pourquoi}).")
            r.verifie(c["title"] == rh["metier"], f"{qui} : title vaut « {c['title']} » au lieu de « {rh['metier']} ».")
            r.verifie(c["departmentNumber"] == rh["site"], f"{qui} : departmentNumber vaut « {c['departmentNumber']} » au lieu de « {rh['site']} ».")
            ecart(r, f"{qui}, droits", c.groupes, droits_attendus(rh["metier"], rh["site"], m))
        avant = len(a.comptes())
        arrivee(a, mouvement("ARRIVEE", "A00401"), m)
        r.verifie(len(a.comptes()) == avant, "Relancer le script crée un doublon : gardez l'étape 0 (recherche par matricule).")
    if r.ok:
        r.info("Lancez maintenant les arrivées sur votre annuaire : make jouer")
    return r


def ex4() -> Resultat:
    r = Resultat()
    m = matrice()
    with annuaire_neuf() as a:
        mutation = charger("ex4_mutation").mutation
        try:
            mutation(a, {**mouvement("MUTATION", "A00103"), "matricule": "A99999"}, m)
            r.err("Étape 1 : un matricule inconnu doit lever ValueError. Un script qui se tait cache les erreurs.")
        except ValueError:
            pass
        except (AttributeError, TypeError):
            r.err("Étape 1 : testez « if compte is None » avant d'utiliser le compte.")
            return r
        for matricule in ("A00103", "A00203"):
            rh = mouvement("MUTATION", matricule)
            c = a.par_matricule(matricule)
            uid, debut = c.uid, len(a.journal)
            mutation(a, rh, m)
            c = a.par_matricule(matricule)
            if not r.verifie(c is not None and c.uid == uid, f"{uid} : la personne doit garder son compte et son uid."):
                return r
            ecart(r, f"{uid}, droits", c.groupes, droits_attendus(rh["metier"], rh["site"], m))
            r.verifie(c["title"] == rh["metier"], f"{uid} : title n'est pas à jour ({c['title']}).")
            r.verifie(c["departmentNumber"] == rh["site"], f"{uid} : departmentNumber n'est pas à jour ({c['departmentNumber']}).")
            chef = a.par_matricule(rh["manager"])
            r.verifie(c["manager"] == chef.dn, f"{uid} : manager doit contenir le dn de {chef.uid}.")
            ops = [o for o, _, _ in a.journal[debut:]]
            if "ajouter_groupe" in ops and "retirer_groupe" in ops[ops.index("ajouter_groupe"):]:
                r.err(f"{uid} : retirez les anciens droits AVANT d'ajouter les nouveaux. Sinon, la personne cumule les deux un instant.")
    if r.ok:
        r.info("ilefort ne peut plus saisir les factures qu'elle va payer. Sans le retrait, elle aurait cumulé les deux.")
    return r


def ex5() -> Resultat:
    r = Resultat()
    with annuaire_neuf() as a:
        mod = charger("ex5_depart")
        rh = mouvement("DEPART", "A00110")
        c = a.par_matricule("A00110")
        mod.depart(a, rh, JOUR)
        ops = [o for o, _, _ in a.journal]
        c = a.par_matricule("A00110")
        if not r.verifie(c is not None, "Le compte a disparu : on désactive, on ne supprime pas."):
            return r
        r.verifie(not c.actif, "Le compte n'est pas verrouillé.")
        r.verifie(not a.peut_se_connecter(c, MDP_DEMO), "tcolin peut encore se connecter avec son mot de passe !")
        r.verifie(not c.groupes, f"Il reste des groupes : {', '.join(sorted(c.groupes))}.")
        r.verifie(c["alcyonDateDesactivation"] == JOUR, "alcyonDateDesactivation doit contenir la date du jour (paramètre jour).")
        r.verifie(c.branche == "Desactives", f"Le compte est encore dans ou={c.branche} au lieu de ou=Desactives.")
        r.verifie(not ops or ops[0] == "verrouiller", "Verrouillez le compte en PREMIER : si le script s'arrête en route, l'accès est déjà coupé.")
        avant = len(a.journal)
        mod.depart(a, rh, "2027-01-15")
        r.verifie(len(a.journal) == avant, "Relancer le départ modifie de nouveau le compte (la date d'origine serait perdue).")
    if r.ok:
        r.info("tcolin était administrateur des serveurs. Son compte resterait-il actif ailleurs (AD, SAP, coffre) ?")
    return r


def ex6() -> Resultat:
    r = Resultat()
    m = matrice()
    with annuaire_neuf() as a:
        charger("ex5_depart").depart(a, mouvement("DEPART", "A00110"), JOUR)
        mod = charger("ex6_prestataire")
        attendus = {"P-0021": None, "P-0022": "date de fin absente", "P-0023": "aucun sponsor",
                    "P-0024": "date de fin à plus d'un an", "P-0025": "sponsor A00110 (Thierry Colin) déjà parti"}
        for d in lire_csv("demandes-prestataires.csv"):
            motif = attendus[d["reference"]]
            try:
                mod.accueillir(a, d, m, JOUR)
                r.verifie(motif is None, f"{d['reference']} ({d['prenom']} {d['nom']}) acceptée à tort : {motif}.")
            except ValueError as e:
                r.verifie(motif is not None, f"{d['reference']} refusée à tort : {e}")
        c = a.par_matricule("P-0021")
        if c is not None:
            r.verifie(c.uid == "ext-asorel", f"P-0021 : uid « {c.uid} » au lieu de « ext-asorel ».")
        if not r.ok:
            return r  # l'étape 2 se vérifie quand l'étape 1 est bonne
        desactives, sans_date = mod.expirer(a, JOUR)
        r.verifie(set(desactives) == {"ext-srenard"}, f"expirer : désactivés {sorted(desactives)} au lieu de ['ext-srenard'] "
                  "(sa mission s'est terminée le 31/12 ; celle de ext-dmasson finit aujourd'hui, il travaille encore).")
        r.verifie(set(sans_date) == {"adm-orbis-jlemaire", "ext-caissio"},
                  f"expirer : sans date {sorted(sans_date)} au lieu de ['adm-orbis-jlemaire', 'ext-caissio'].")
        s = a.par_uid("ext-srenard")
        r.verifie(s.branche == "Desactives" and not s.actif, "ext-srenard doit être désactivée avec la fonction de l'exercice 5.")
        r.verifie(a.par_uid("ext-dmasson").actif, "ext-dmasson a été désactivé un jour trop tôt.")
        r.verifie(a.par_uid("adm-orbis-jlemaire").actif, "Un compte sans date de fin se signale, il ne se coupe pas en aveugle.")
    if r.ok:
        r.info("adm-orbis-jlemaire sort enfin du lot : avec un sponsor et une date de fin, l'incident n'aurait pas eu lieu.")
    return r


SOURCES = {"sirh", "contrat", "adherent"}


def ex7() -> Resultat:
    r = Resultat()
    d = charger_yaml("ex7_processus.yaml", r)
    if d is None:
        return r
    proc = d.get("processus") or {}
    for nom in ("arrivee", "mutation", "depart", "fin_mission_prestataire"):
        p = proc.get(nom) or {}
        vides = [k for k in ("source", "declencheur", "responsable", "actions", "preuve") if vide(p.get(k))]
        if vides:
            r.err(f"{nom} : à remplir → {', '.join(vides)}.")
            continue
        src = str(p["source"]).strip().lower()
        r.verifie(src in SOURCES, f"{nom} : source à choisir parmi SIRH, contrat, adherent.")
        r.verifie(isinstance(p["actions"], list) and len(p["actions"]) >= 2, f"{nom} : au moins 2 actions, entre crochets.")
        h = p.get("delai_heures")
        if not r.verifie(isinstance(h, (int, float)) and not isinstance(h, bool) and h >= 0, f"{nom} : delai_heures est un nombre d'heures."):
            continue
        if nom == "depart" and h > 168:
            r.err("depart : plus de 7 jours (168 h) avec un compte actif après un départ, c'est trop. L'ANSSI cite 7 jours en exemple.")
        elif nom == "depart" and h > 24:
            r.info("Départ en plus de 24 h : prévoyez une voie rapide pour les comptes à privilèges et les départs conflictuels.")
        if nom == "fin_mission_prestataire" and src == "sirh":
            r.err("fin_mission_prestataire : le SIRH ne connaît pas les prestataires. Où figure la date de fin ?")
    mag = d.get("magasins") or {}
    for nom in ("saisonnier", "poste_partage", "adherent"):
        c = mag.get(nom) or {}
        vides = [k for k in ("compte", "source", "connexion", "si_depart", "tracabilite") if vide(c.get(k))]
        if vides:
            r.err(f"{nom} : à remplir → {', '.join(vides)}.")
            continue
        compte, src = str(c["compte"]).strip().lower(), str(c["source"]).strip().lower()
        r.verifie(compte in {"nominatif", "partage", "federe"}, f"{nom} : compte vaut nominatif, partage ou federe.")
        r.verifie(src in SOURCES, f"{nom} : source à choisir parmi SIRH, contrat, adherent.")
        if src == "sirh":
            r.err(f"{nom} : le SIRH du groupement ne connaît pas les magasins (docs/magasins.md, section 1).")
        if nom == "saisonnier":
            j = c.get("duree_max_jours")
            r.verifie(isinstance(j, int) and 0 < j <= 183, "saisonnier : fixez une durée maximale (en jours, 6 mois au plus). C'est elle qui protège si personne ne signale le départ.")
        if nom == "adherent":
            r.verifie(compte != "partage", "adherent : un chef d'entreprise a accès à des fonctions sensibles, jamais avec un compte partagé.")
    if r.ok:
        r.info("Lancez maintenant : make processus. C'est votre livrable fil rouge n° 2.")
    return r


def bonus() -> Resultat:
    r = Resultat()
    m, eff = matrice(), effectif()
    with annuaire_neuf() as a:
        obtenu = charger("ex8_reconciliation").reconcilier(a, eff, m)
        attendu = {"partis_encore_actifs": [], "presents_sans_compte": [], "sans_proprietaire": []}
        trop = {}
        for mat, rh in eff.items():
            c = a.par_matricule(mat)
            if rh["statut"] == "parti":
                if c and c.actif:
                    attendu["partis_encore_actifs"].append(c.uid)
            elif not (c and c.actif):
                attendu["presents_sans_compte"].append(mat)
            else:
                t = c.groupes - droits_attendus(rh["metier"], rh["site"], m)
                if t:
                    trop[c.uid] = t
        for b in ("Services", "Prestataires", "Magasins"):
            attendu["sans_proprietaire"] += [c.uid for c in a.comptes(b) if c.actif and not c["manager"]]
    for cle, v in attendu.items():
        o = ensemble(obtenu.get(cle))
        manque, extra = set(v) - o, o - set(v)
        r.verifie(not manque, f"{cle} : il manque {len(manque)} élément(s).")
        r.verifie(not extra, f"{cle} : en trop {', '.join(sorted(extra))}.")
    o = {k: set(v) for k, v in (obtenu.get("droits_en_trop") or {}).items()}
    r.verifie(o == trop, f"droits_en_trop : {len(trop)} comptes attendus, avec la liste exacte des groupes en trop.")
    if r.ok:
        r.info("Lancez maintenant : make reconciliation")
    return r


EXERCICES = [
    ("1", "Explorer l'annuaire", ex1, True),
    ("2", "Créer un compte à la main", ex2, True),
    ("3", "Automatiser l'arrivée (Joiner)", ex3, True),
    ("4", "Automatiser la mutation (Mover)", ex4, True),
    ("5", "Automatiser le départ (Leaver)", ex5, True),
    ("6", "Le cas du prestataire", ex6, True),
    ("7", "Processus JML et magasins", ex7, True),
    ("+", "Pour aller plus loin : la réconciliation", bonus, False),
]


def executer(fn) -> Resultat:
    """Lance une vérification et traduit les erreurs Python en messages lisibles."""
    r = Resultat()
    try:
        return fn()
    except ACompleter as e:
        r.err(f"À compléter → {e}")
    except FileNotFoundError as e:
        r.err(f"Fichier introuvable : {e.filename}")
    except SyntaxError as e:
        r.err(f"Erreur de syntaxe dans {Path(e.filename or '?').name}, ligne {e.lineno} : {e.msg}. "
              "Vérifiez les « : », les parenthèses et l'indentation (4 espaces).")
    except KeyError as e:
        ligne = next((f"{Path(t.filename).name}, ligne {t.lineno} : " for t in reversed(traceback.extract_tb(e.__traceback__))
                      if Path(t.filename).parent == TRAVAIL), "")
        r.err(f"{ligne}le nom {e} n'existe pas dans les données reçues. "
              "Utilisez les noms de colonnes de l'exemple, en haut du fichier.")
    except Exception as e:  # une erreur dans le code de l'auditeur ne doit pas planter la vérification
        ligne = next((f"{Path(t.filename).name}, ligne {t.lineno} : " for t in reversed(traceback.extract_tb(e.__traceback__))
                      if Path(t.filename).parent == TRAVAIL), "")
        r.err(f"{ligne}{type(e).__name__} : {e}")
    return r


def main(argv: list[str]) -> int:
    global CI
    CI = "--ci" in argv
    choix = [a for a in argv if not a.startswith("--")]
    if choix and choix[0] not in {e[0] for e in EXERCICES}:
        print("Usage : make check EX=<1 à 7, ou +>")
        return 1
    print(f"\n{GRAS}Atelier S2 : le cycle de vie des identités du Groupement Alcyon{FIN}\n")
    reussis, premier = 0, None
    for num, titre, fn, socle in EXERCICES:
        if choix and num not in choix:
            continue
        res = executer(fn)
        if res.ok:
            reussis += socle
            print(f" {VERT}✔{FIN} Exercice {num} : {titre}")
        else:
            couleur = ROUGE if socle else JAUNE
            print(f" {couleur}✘{FIN} Exercice {num} : {titre}")
            if premier and not choix:
                print(f"   {GRIS}(terminez d'abord l'exercice {premier}){FIN}")
                continue
            premier = premier or (num if socle else None)
            for e in res.erreurs[:6]:
                print(f"   {couleur}→{FIN} {e}")
            if len(res.erreurs) > 6:
                print(f"   {GRIS}... et {len(res.erreurs) - 6} autre(s) point(s){FIN}")
        for i in res.infos:
            print(f"   {GRIS}{i}{FIN}")
    if not choix:
        total = sum(1 for e in EXERCICES if e[3])
        print(f"\n Progression : {'█' * reussis}{'░' * (total - reussis)} {reussis}/{total}")
        if premier:
            print(f" Bloqué ? {GRIS}make rattrapage EX={premier}{FIN} charge une solution pour continuer.\n")
        else:
            print(f" {VERT}Socle terminé, bravo !{FIN} Lancez make processus, puis essayez le « Pour aller plus loin ».\n")
    return 1 if (CI and premier) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
