# Les identités en magasin

> Alcyon est une organisation fictive. Ce document sert à l'exercice 7.

## 1. Pourquoi c'est difficile

Chaque magasin est une **entreprise distincte**, propriété de son adhérent. Ses salariés signent leur contrat avec
l'adhérent, pas avec le groupement. Conséquences :

- le **SIRH du groupement ne les connaît pas** : ni leur arrivée, ni leur départ ;
- la maturité varie d'un magasin à l'autre : il y a rarement un informaticien, et le planning change chaque semaine ;
- en caisse, une connexion doit prendre **quelques secondes**, sinon l'équipe contourne la règle ;
- beaucoup de contrats courts : saisonniers, étudiants le week-end, renforts des fêtes.

Le magasin 0417 d'Alcyon Frais emploie 45 personnes, dont 12 saisonniers en juillet et août. Ses caisses utilisent un
compte unique, `mag0417-caisse`, dont le mot de passe n'a pas changé depuis l'ouverture. Il est affiché dans le bureau.

## 2. Trois cas à traiter

| Cas | Ce que le métier demande | Ce qui inquiète la sécurité |
|---|---|---|
| **Saisonnier** : étudiante en caisse, 6 semaines, revient chaque été | Travailler dès la première heure, sans attendre un ticket | Le compte reste actif après l'été |
| **Poste partagé** : la caisse n° 3, 5 personnes par jour | Aucune déconnexion entre deux clients | Impossible de savoir qui a fait une remise ou une annulation |
| **Adhérent** : chef d'entreprise, commandes, prix, paie du magasin | Accéder à tout, depuis partout | Compte très exposé, aucune hiérarchie côté groupement |

## 3. Ce que demande l'ANSSI

Le référentiel **ReCyF** (NIS 2) consacre son **objectif de sécurité 10** aux identités et aux accès. En résumé :

- la règle est le **compte individuel** (10.A.1, 10.A.2) ;
- le **compte partagé** est toléré si un compte individuel est impossible pour des raisons techniques ou opérationnelles,
  à condition de réduire le risque et de garder la **trace de qui l'utilise**, par exemple avec un registre ou un badge (10.A.3) ;
- le secret d'un compte partagé est **renouvelé à chaque départ** d'un de ses utilisateurs (10.B.3) ;
- un compte devenu inutile est désactivé dans le délai fixé par la politique interne, 7 jours étant cité en exemple (10.A.5) ;
- les comptes et les droits sont revus au moins **une fois par an** (10.A.6, 10.C.4).

## 4. Des pistes

- **Déléguer** à l'adhérent la création des comptes de son magasin, avec une **date de fin obligatoire**.
- **Badge** ou code PIN personnel pour « prendre » une caisse déjà ouverte.
- **Fédération** : l'adhérent gère ses identités, le groupement lui fait confiance dans un cadre défini (séance 3).
- Un identifiant **stable d'une année sur l'autre** pour le saisonnier qui revient : on réactive, on ne recrée pas.
