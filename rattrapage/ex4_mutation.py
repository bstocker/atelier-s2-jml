"""Exercice 4 : automatiser la mutation (Mover), ≈ 25 min.

La personne garde son compte et son uid. Son métier, son site ou son responsable changent.
Le piège : ajouter les nouveaux droits en oubliant de retirer les anciens.

    rh = {"matricule": "A00103", "metier": "tresorier", "site": "SIEGE", "manager": "A00101", ...}

Vérifiez avec : make check EX=4
"""
from annuaire import droits_attendus


def mutation(annuaire, rh, matrice):
    compte = annuaire.par_matricule(rh["matricule"])

    # Étape 1. Si le matricule est inconnu, arrêter avec une erreur claire :
    #          raise ValueError("message")
    if compte is None:
        raise ValueError(f"Mutation impossible : matricule {rh['matricule']} inconnu de l'annuaire")

    actuels = compte.groupes
    attendus = droits_attendus(rh["metier"], rh["site"], matrice)

    # Étape 2. RETIRER d'abord les droits que le nouveau poste ne justifie plus.
    #          actuels - attendus = les groupes présents dans actuels mais pas dans attendus.
    #          Exemple : {FACTURES, INTRANET} - {PAIEMENTS, INTRANET} = {FACTURES}
    #          Parcourez ces groupes un par un avec une boucle for, et retirez chacun d'eux.
    for groupe in actuels - attendus:
        annuaire.retirer_groupe(compte, groupe)

    # Étape 3. AJOUTER ensuite les droits qui manquent : la même boucle, dans l'autre sens.
    for groupe in attendus - actuels:
        annuaire.ajouter_groupe(compte, groupe)

    # Étape 4. Mettre la fiche à jour : title, departmentNumber et manager.
    #          a) Retrouver le compte du responsable à partir de son matricule, rh["manager"].
    #          b) Appeler annuaire.modifier(compte, {"attribut": valeur, ...}) avec les trois attributs.
    #             manager attend le dn du responsable (responsable.dn), pas son matricule.
    responsable = annuaire.par_matricule(rh["manager"])
    annuaire.modifier(compte, {
        "title": rh["metier"],
        "departmentNumber": rh["site"],
        "manager": responsable.dn if responsable else "",
    })
    return compte
