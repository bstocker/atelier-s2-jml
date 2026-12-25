"""Exercice 5 : automatiser le départ (Leaver), ≈ 15 min.

On coupe l'accès, on retire les droits, on garde la trace. On ne SUPPRIME PAS le compte :
sans lui, impossible de savoir plus tard à qui correspond une ligne de journal.

`jour` est la date du jour au format "2027-01-14".
Vérifiez avec : make check EX=5
"""


def desactiver(annuaire, compte, jour):
    """Désactive un compte. Cette fonction sera réutilisée à l'exercice 6."""
    if compte.branche == "Desactives":
        return compte  # déjà fait : on peut relancer le script sans risque

    # Étape 1. Dans quel ordre ? Couper l'accès passe avant tout le reste.
    #          Utilisez la variable compte, pas "tcolin" : le script sert pour tous les départs.
    annuaire.verrouiller(compte)

    # Étape 2. Retirer TOUS les groupes du compte (compte.groupes).
    #          retirer_groupe n'en retire qu'un seul à la fois : il faut une boucle for.
    for groupe in compte.groupes:
        annuaire.retirer_groupe(compte, groupe)

    # Étape 3. Noter la date (attribut alcyonDateDesactivation), puis déplacer le compte
    #          dans la branche "Desactives".
    annuaire.modifier(compte, {"alcyonDateDesactivation": jour})
    annuaire.deplacer(compte, "Desactives")
    return compte


def depart(annuaire, rh, jour):
    compte = annuaire.par_matricule(rh["matricule"])
    if compte is None:
        raise ValueError(f"Départ impossible : matricule {rh['matricule']} inconnu de l'annuaire")
    return desactiver(annuaire, compte, jour)
