"""Exercice 3 : automatiser l'arrivée (Joiner), ≈ 30 min.

La fonction reçoit une ligne de l'export RH, par exemple :
    rh = {"matricule": "A00401", "prenom": "Camille", "nom": "Moreau", "site": "SIEGE",
          "metier": "acheteur", "manager": "A00106", "date_fin": ""}

Remplacez chaque ligne a_completer(...) par votre code. Vérifiez avec : make check EX=3
Les fonctions disponibles sont décrites en haut de outils/annuaire.py.
"""
from annuaire import droits_attendus, normaliser


def choisir_uid(annuaire, prenom, nom, prefixe=""):
    """Initiale du prénom + nom, puis 2, 3... si l'identifiant est déjà pris."""
    base = prefixe + normaliser(prenom)[0] + normaliser(nom)
    # Étape 1. Tant que l'uid existe déjà (annuaire.par_uid), essayer base + "2", base + "3"...
    uid = base
    numero = 2
    while annuaire.par_uid(uid):
        uid = f"{base}{numero}"
        numero += 1
    return uid


def arrivee(annuaire, rh, matrice):
    # Étape 0 (donnée en exemple). Le matricule identifie la personne : si elle a déjà
    # un compte, on ne le crée pas une deuxième fois. Le script peut être relancé sans risque.
    existant = annuaire.par_matricule(rh["matricule"])
    if existant:
        return existant

    uid = choisir_uid(annuaire, rh["prenom"], rh["nom"])
    responsable = annuaire.par_matricule(rh["manager"])

    # Étape 2. Compléter la fiche : matricule, métier, site.
    #          À gauche : le nom de l'attribut dans l'ANNUAIRE (title, departmentNumber...).
    #          À droite : le nom de la colonne dans l'EXPORT RH, entre rh[" et "].
    #          Les colonnes RH : matricule, prenom, nom, site, metier, manager, date_fin.
    fiche = {
        "cn": f"{rh['prenom']} {rh['nom']}",
        "givenName": rh["prenom"],
        "sn": rh["nom"],
        "mail": f"{uid}@alcyon.example",
        "employeeType": "salarie",
        "manager": responsable.dn if responsable else "",
        "alcyonDateFin": rh["date_fin"],
        "employeeNumber": rh["matricule"],
        "title": rh["metier"],
        "departmentNumber": rh["site"],
    }
    compte = annuaire.creer("Personnes", uid, fiche)

    # Étape 3. Donner les droits prévus par la matrice, et rien de plus.
    #          droits_attendus(metier, site, matrice) renvoie l'ensemble des groupes.
    for groupe in droits_attendus(rh["metier"], rh["site"], matrice):
        annuaire.ajouter_groupe(compte, groupe)
    return compte
