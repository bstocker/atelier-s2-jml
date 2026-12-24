# Le Groupement Alcyon : l'organisation fictive du fil rouge

> Ce document sert de décor à **tous les ateliers** de la formation. Les noms, chiffres et
> incidents sont **fictifs**. Toute ressemblance avec une organisation réelle tient au secteur
> (grande distribution en groupement d'indépendants), pas à ses données.

## 1. Qui est Alcyon ?

Le **Groupement Alcyon** réunit des commerçants indépendants (les *adhérents*). Chaque magasin
est une entreprise distincte, propriété de son adhérent. Le groupement mutualise les achats,
la logistique, la marque et le système d'information.

| Élément | Valeur |
|---|---|
| Enseignes | **Alcyon Frais** (alimentaire, 1 900 magasins), **Alcyon Brico** (600), **Alcyon Mobilité** (entretien auto, 350) |
| Points de vente | ≈ 2 850, dont 300 en outre-mer et en Europe |
| Bases logistiques | 14 entrepôts, dont 3 sous-traités au transporteur **Logivia** |
| Salariés | ≈ 120 000 (siège, entrepôts, magasins) |
| DSI | **Alcyon Systèmes** : 1 100 collaborateurs internes + ≈ 600 prestataires |
| Chiffre d'affaires | ≈ 38 Md€ (consolidé enseignes) |

## 2. Le système d'information

| Brique | Description | Hébergement |
|---|---|---|
| **AD-GROUPE** | Active Directory unique (siège, entrepôts, magasins), 145 000 comptes, dont 2 300 comptes d'administration | Datacenter interne |
| **IDP-ALCYON** | Fournisseur d'identité du groupe (SSO SAML/OIDC, annuaire LDAP), MFA activé pour 60 % des collaborateurs du siège | Datacenter interne |
| **SAP-S4** | ERP : achats, référencement, comptabilité fournisseurs, paiements | Cloud privé |
| **PASSERELLE-BANQUE** | Serveur d'interface qui dépose les fichiers de virement fournisseurs vers la banque (EBICS) | Datacenter interne |
| **WMS** | Gestion des entrepôts (préparation, expéditions) | Datacenter interne |
| **CAISSES** | 34 000 terminaux de caisse ; télémaintenance par l'éditeur **Caissio** | Magasins |
| **FIDELITE** | Programme de fidélité : 11 millions de porteurs de carte (données personnelles, historique d'achat) | Google Cloud (BigQuery) |
| **DRIVE** | Sites e-commerce « Drive » et application mobile | Google Cloud (GKE) |
| **M365** | Messagerie et bureautique | SaaS |
| **SIRH** | Paie et gestion RH, source faisant autorité pour les salariés du siège et des entrepôts | SaaS |
| **COFFRE-PAM** | Coffre-fort de comptes à privilèges et bastion (déployé en 2025) : **40 %** des comptes d'administration y sont enrôlés | Datacenter interne |
| **VPN-PRESTA** | Accès distant des prestataires : identifiant + mot de passe, **sans MFA** | Datacenter interne |
| **ASSISTANT-IA** | Assistant d'IA générative pour 300 collaborateurs et 500 magasins pilotes, ouverture prévue en janvier | Cloud public |
| **SOC** | Supervision externalisée 8 h–20 h en semaine ; reçoit les journaux AD et pare-feu, **pas** ceux du VPN prestataires | Prestataire SOC |

## 3. Les parties prenantes (écosystème)

| ID | Partie prenante | Catégorie | Ce qu'elle fait | Faits utiles |
|---|---|---|---|---|
| PP-ORBIS | **Orbis Infogérance** | prestataire | Administration N2/N3 des serveurs Windows et Linux | 45 intervenants, comptes d'administration de domaine nominatifs, accès par VPN-PRESTA, comptes **hors coffre**, pas de certification ISO 27001 |
| PP-KAPPA | **Kappa TMA** | prestataire | Maintenance applicative SAP | Comptes SAP à profil large (`SAP_ALL` sur 3 comptes), accès via bastion, ISO 27001 |
| PP-CAISSIO | **Caissio** | prestataire | Éditeur et télémaintenance des caisses | Outil de prise en main à distance sur toutes les caisses, compte générique partagé |
| PP-LOGIVIA | **Logivia** | partenaire | Transport et 3 entrepôts sous-traités | Accès à un portail web du WMS, comptes créés à la demande, jamais revus |
| PP-BANQUE | **Banque Ponant** | partenaire | Reçoit les fichiers de virement | Contrôle de cohérence des montants, mais pas des IBAN |
| PP-ADHERENTS | **Magasins adhérents** | client interne | 2 850 entreprises indépendantes | Gèrent eux-mêmes les arrivées et départs de leurs salariés en magasin, maturité très variable |
| PP-CLOUD | **Fournisseur cloud public** | fournisseur | Héberge FIDELITE et DRIVE | Certifié, mais la configuration IAM est à la charge d'Alcyon |

## 4. Les grands processus (valeurs métier candidates)

- **Approvisionner les magasins** : commandes, préparation en entrepôt, transport.
- **Encaisser en magasin** : passage en caisse, paiement, remises fidélité.
- **Payer les fournisseurs** : de la facture SAP au virement bancaire (≈ 1,2 Md€ par mois).
- **Vendre en ligne** : Drive et application mobile.
- **Fidéliser les clients** : programme de fidélité, offres personnalisées.
- **Gérer le personnel** : paie, arrivées, mutations, départs.

Informations sensibles : **données des porteurs de carte fidélité**, **référentiel fournisseurs (IBAN)**,
**tarifs et conditions d'achat**, **données de paie**.

## 5. Constats de l'audit interne (septembre)

L'audit interne a relevé 13 constats, numérotés C01 à C13. Ils servent à l'exercice 4.

| ID | Constat |
|---|---|
| C01 | Aucune politique formalisée ne cadre les accès des prestataires au SI. |
| C02 | L'inventaire des applications est incomplet : plusieurs outils sont achetés directement par des magasins. |
| C03 | Le VPN des prestataires n'impose pas d'authentification multifacteur. |
| C04 | Seuls 40 % des comptes d'administration sont enrôlés dans le coffre PAM. |
| C05 | Les journaux du VPN prestataires sont conservés 7 jours et ne sont pas envoyés au SOC. |
| C06 | Il n'existe pas de procédure de départ pour les intervenants des prestataires. |
| C07 | Les droits SAP n'ont pas été revus depuis deux ans. |
| C08 | Le plan de réponse à incident n'a jamais été testé. |
| C09 | Le plan de reprise d'activité du WMS n'a jamais été exercé. |
| C10 | Les équipes magasin n'ont reçu aucune sensibilisation au hameçonnage. |
| C11 | Les contrats des prestataires n'ont ni clause de sécurité ni droit d'audit. |
| C12 | Les serveurs d'interface (dont PASSERELLE-BANQUE) ne font l'objet d'aucun scan de vulnérabilités. |
| C13 | Les badges d'accès aux salles serveurs des entrepôts ne sont pas désactivés au départ des salariés. |

## 6. L'incident de départ (fil rouge)

**Mardi 1er décembre, 03 h 12.** Le compte `adm-orbis-jlemaire`, un compte d'administration de domaine
appartenant à un intervenant d'**Orbis Infogérance**, se connecte au VPN-PRESTA depuis une adresse IP
située hors de France. L'intervenant a quitté Orbis il y a trois semaines ; personne n'a prévenu Alcyon.

Dans l'heure qui suit, le compte :

1. crée un compte de service `svc-sauvegarde2` et l'ajoute au groupe *Admins du domaine* ;
2. se connecte au serveur **PASSERELLE-BANQUE** ;
3. consulte le répertoire des fichiers de virement en attente.

Le SOC, fermé la nuit, ne voit rien. C'est **Banque Ponant** qui appelle le jeudi : un fichier de virement
contient 14 IBAN fournisseurs modifiés, pour un total de 2,4 M€. Les virements ont été bloqués de justesse.

Questions que pose la direction : *comment est-ce possible ? que fallait-il protéger en priorité ?
qu'est-ce qui aurait pu être bien pire ?* C'est l'objet de l'analyse de risque de la séance 1, et le
point de départ de toutes les séances suivantes (identités, habilitations, PAM, Zero Trust, détection).

## 7. Six semaines plus tard : l'annuaire de l'IDP (séance 2)

Après l'incident, les deux comptes de l'attaque ont été coupés en urgence dans **AD-GROUPE**. Mais Alcyon a
**plusieurs annuaires**. Celui de l'**IDP-ALCYON** (LDAP), qui ouvre l'accès aux applications web, n'a été vérifié
par personne. La direction vous le confie, avec une question : *un départ oublié peut-il se reproduire ?*

- Les arrivées sont créées à la main, à partir d'un e-mail des RH.
- Les mutations ne sont traitées que si le nouveau manager se plaint qu'il manque un accès.
- Les départs sont transmis « quand on y pense ».
- Le SIRH produit désormais chaque jour un fichier de mouvements (`donnees/mouvements-rh.csv`).

La date simulée de l'atelier est le **jeudi 14 janvier 2027**.
