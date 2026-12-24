"""Pour aller plus loin : la réconciliation (temps libre).

Les scripts JML ne voient que les événements qu'on leur transmet. La réconciliation compare
l'ÉTAT de l'annuaire à l'ÉTAT des sources, et révèle ce qui a été oublié ou contourné.

    effectif = {"A00101": {"matricule": "A00101", "statut": "present", "metier": ..., "site": ...}, ...}

Vérifiez avec : make check EX=+        Lancez sur votre annuaire avec : make reconciliation
"""
from annuaire import a_completer, droits_attendus


def reconcilier(annuaire, effectif, matrice):
    ecarts = {
        "partis_encore_actifs": [],    # statut « parti » au SIRH, compte encore actif
        "presents_sans_compte": [],    # matricules présents au SIRH, sans compte actif
        "droits_en_trop": {},          # uid → liste triée des groupes non prévus par la matrice
        "sans_proprietaire": [],       # Services, Prestataires et Magasins : comptes actifs sans manager
    }
    # À vous : parcourez l'effectif, puis les branches Services, Prestataires et Magasins.
    a_completer("Remplir les quatre rubriques")
    return ecarts
