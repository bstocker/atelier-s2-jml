"""Pour aller plus loin : la réconciliation (temps libre).

Les scripts JML ne voient que les événements qu'on leur transmet. La réconciliation compare
l'ÉTAT de l'annuaire à l'ÉTAT des sources, et révèle ce qui a été oublié ou contourné.

    effectif = {"A00101": {"matricule": "A00101", "statut": "present", "metier": ..., "site": ...}, ...}

Vérifiez avec : make check EX=+        Lancez sur votre annuaire avec : make reconciliation
"""
from annuaire import droits_attendus


def reconcilier(annuaire, effectif, matrice):
    ecarts = {
        "partis_encore_actifs": [],    # statut « parti » au SIRH, compte encore actif
        "presents_sans_compte": [],    # matricules présents au SIRH, sans compte actif
        "droits_en_trop": {},          # uid → liste triée des groupes non prévus par la matrice
        "sans_proprietaire": [],       # Services, Prestataires et Magasins : comptes actifs sans manager
    }
    for matricule, rh in effectif.items():
        compte = annuaire.par_matricule(matricule)
        actif = compte is not None and compte.actif
        if rh["statut"] == "parti":
            if actif:
                ecarts["partis_encore_actifs"].append(compte.uid)
            continue
        if not actif:
            ecarts["presents_sans_compte"].append(matricule)
            continue
        en_trop = compte.groupes - droits_attendus(rh["metier"], rh["site"], matrice)
        if en_trop:
            ecarts["droits_en_trop"][compte.uid] = sorted(en_trop)
    for branche in ("Services", "Prestataires", "Magasins"):
        for compte in annuaire.comptes(branche):
            if compte.actif and not compte["manager"]:
                ecarts["sans_proprietaire"].append(compte.uid)
    return ecarts
