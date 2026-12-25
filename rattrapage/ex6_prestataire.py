"""Exercice 6 : le cas du prestataire, ≈ 20 min.

Un prestataire n'est pas dans le SIRH : personne ne préviendra de son départ. La demande vient
du contrat, avec deux garde-fous obligatoires : un SPONSOR interne et une DATE DE FIN.
Le code des deux étapes est donné dans les indices du README : l'important ici est le processus.

    demande = {"reference": "P-0021", "prenom": "Amina", "nom": "Sorel", "societe": "Orbis Infogérance",
               "mission": "infogerance-serveurs", "sponsor": "A00109", "date_fin": "2027-06-30"}

Les dates au format AAAA-MM-JJ se comparent comme du texte : "2027-01-14" < "2027-02-01".
Vérifiez avec : make check EX=6
"""
from datetime import date, timedelta

from annuaire import droits_attendus
from ex3_arrivee import choisir_uid
from ex5_depart import desactiver

DUREE_MAX = 365  # jours ; au-delà, la mission doit être renouvelée


def controler_demande(annuaire, demande, jour):
    """Lève ValueError si la demande n'est pas recevable. Renvoie le compte du sponsor."""
    date_max = (date.fromisoformat(jour) + timedelta(days=DUREE_MAX)).isoformat()
    sponsor = annuaire.par_matricule(demande["sponsor"])

    # Étape 1. Trois refus : sponsor absent ou parti, date de fin absente, date de fin trop lointaine.
    #          Modèle :  if condition: raise ValueError("motif du refus")
    #          Un sponsor parti existe encore dans l'annuaire, mais son compte n'est plus actif.
    if sponsor is None or not sponsor.actif:
        raise ValueError("sponsor interne absent ou parti")
    if not demande["date_fin"]:
        raise ValueError("date de fin obligatoire")
    if demande["date_fin"] > date_max:
        raise ValueError(f"date de fin au-delà de {DUREE_MAX} jours")
    return sponsor


def accueillir(annuaire, demande, matrice, jour):
    existant = annuaire.par_matricule(demande["reference"])
    if existant:
        return existant
    sponsor = controler_demande(annuaire, demande, jour)
    uid = choisir_uid(annuaire, demande["prenom"], demande["nom"], prefixe="ext-")
    compte = annuaire.creer("Prestataires", uid, {
        "cn": f"{demande['prenom']} {demande['nom']}",
        "givenName": demande["prenom"],
        "sn": demande["nom"],
        "mail": f"{uid}@alcyon.example",
        "employeeNumber": demande["reference"],
        "employeeType": "prestataire",
        "title": demande["mission"],
        "o": demande["societe"],
        "manager": sponsor.dn,
        "alcyonDateFin": demande["date_fin"],
    })
    for groupe in droits_attendus(demande["mission"], "", matrice, "prestataire"):
        annuaire.ajouter_groupe(compte, groupe)
    return compte


def expirer(annuaire, jour):
    """Lancée chaque nuit. Renvoie deux listes d'uid : (désactivés, sans date de fin)."""
    desactives, sans_date = [], []
    for compte in annuaire.comptes("Prestataires"):
        fin = compte["alcyonDateFin"]
        # Étape 2. - pas de date de fin : ajouter compte.uid à la liste sans_date (à traiter par un humain) ;
        #          - date de fin dépassée : appeler desactiver(...) et ajouter l'uid à desactives.
        #          Le dernier jour de mission est encore travaillé.
        if not fin:
            sans_date.append(compte.uid)
        elif fin < jour:
            desactiver(annuaire, compte, jour)
            desactives.append(compte.uid)
    return desactives, sans_date
