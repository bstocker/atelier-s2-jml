# Atelier S2 : le cycle de vie des identités

**Formation Cybersécurité avancée · Séance 2 · IAM et cycle de vie des identités**

En décembre, un compte de prestataire oublié a failli coûter 2,4 M€ au **Groupement Alcyon**. Les comptes de
l'attaque ont été coupés dans l'Active Directory, mais personne n'a vérifié l'**annuaire LDAP** du fournisseur
d'identité. La direction vous le confie. Votre mission : que plus aucune arrivée, mutation ou départ ne soit oublié.

📄 Le contexte est dans [`docs/organisation-alcyon.md`](docs/organisation-alcyon.md) : lisez la **section 7** (3 min).

---

## Démarrer

1. Sur la page GitHub du dépôt modèle : **Use this template → Create a new repository**. Choisissez votre compte
   personnel, nommez-le `atelier-s2-jml` et cochez **Private**. Dans *Settings → Collaborators*, ajoutez le formateur.
2. Dans votre dépôt : **Code → Codespaces → Create codespace on main**. Patientez 2 à 3 minutes.
3. Dans le terminal, tapez :

   ```bash
   make check
   ```

> **Pas de Codespace ?** Le dépôt fonctionne en local avec VS Code, l'extension *Dev Containers* et Docker.

## Comment ça marche

- Vos fichiers sont dans `travail/`. Les consignes sont en commentaire en haut de chaque fichier.
- Un annuaire **OpenLDAP** tourne dans votre Codespace. Il est à vous : `make zero` le remet à neuf.
- `make check` essaie vos scripts sur un annuaire **temporaire**. Vous pouvez vous tromper sans rien casser.
- `make jouer` applique vos scripts **validés** à votre annuaire, avec les vrais fichiers RH.
- **Bloqué ?** `make rattrapage EX=3` charge la solution des exercices 1 à 3 que vous n'avez pas réussis
  (votre version est gardée dans `travail/.sauvegarde/`).
- **Vous ne programmez pas ?** Les exercices 1, 2 et 7 se font sans code. Dans les exercices 3 à 6, il manque
  quelques lignes, et les indices les donnent presque entièrement. L'important est de comprendre l'ordre des étapes.
- Enregistrez régulièrement : `git add . && git commit -m "Exercice 3" && git push`

> ⚠️ Aucune donnée réelle de votre entreprise dans ce dépôt : ni nom, ni compte, ni mot de passe.

## Les exercices

| # | Exercice | Durée | Guidage |
|---|---|---|---|
| 1 | Explorer l'annuaire | 15 min | ●●● |
| 2 | Créer un compte à la main | 20 min | ●●● |
| 3 | Automatiser l'arrivée (*Joiner*) | 30 min | ●●○ |
| 4 | Automatiser la mutation (*Mover*) | 25 min | ●●○ |
| 5 | Automatiser le départ (*Leaver*) | 15 min | ●○○ |
| 6 | Le cas du prestataire | 20 min | ●○○ |
| 7 | Le processus JML et les magasins → **livrable** | 25 min | ○○○ |
| + | Pour aller plus loin : la réconciliation | libre | ○○○ |

---

### Exercice 1 : explorer l'annuaire
Fichier : `travail/ex1_exploration.yaml`

Un annuaire LDAP est un **arbre**. Chaque entrée a une adresse unique, son **dn** (*distinguished name*) :

```
dc=alcyon,dc=example
├── ou=Personnes       salariés connus du SIRH         uid=cmoreau,ou=Personnes,dc=alcyon,dc=example
├── ou=Prestataires    intervenants externes
├── ou=Magasins        comptes des points de vente
├── ou=Services        comptes techniques
├── ou=Desactives      comptes fermés, gardés pour la trace
└── ou=Groupes         les droits                      cn=GRP-WMS,ou=Groupes,dc=alcyon,dc=example
```

Trois commandes suffisent. Adaptez-les pour répondre aux 7 questions :

```bash
# Tout savoir sur une personne
ldapsearch -x -LLL "(uid=cmoreau)"

# Ses groupes (memberOf est calculé par le serveur : il faut le demander)
ldapsearch -x -LLL "(uid=cmoreau)" memberOf

# Les comptes d'une seule branche, avec l'attribut uid uniquement
ldapsearch -x -LLL -b "ou=Prestataires,dc=alcyon,dc=example" "(uid=*)" uid
```

**Combiner des conditions.** Une recherche accepte **un seul filtre**, entre guillemets. Tout ce qui suit le filtre
est lu comme un nom d'attribut à afficher. Pour poser deux conditions, on les réunit donc dans le même filtre, avec
l'opérateur placé **devant** :

| Filtre | Se lit |
|---|---|
| `(title=acheteur)` | le métier est « acheteur » |
| `(manager=*)` | l'attribut manager est rempli |
| `(!(manager=*))` | l'attribut manager n'est **pas** rempli |
| `(&(condition 1)(condition 2))` | condition 1 **ET** condition 2 |
| `(\|(condition 1)(condition 2))` | condition 1 **OU** condition 2 |

```bash
# Exemple : les acheteurs ET rattachés au siège
ldapsearch -x -LLL "(&(title=acheteur)(departmentNumber=SIEGE))" uid
```

<details><summary>💡 Indices</summary>

- Compter au lieu de lire : ajoutez `| grep -c "^dn:"` à la fin de la commande.
- Question 5 : le filtre complet est `"(&(uid=*)(!(alcyonDateFin=*)))"`, dans la branche `ou=Prestataires` (option `-b`). La condition `(uid=*)` écarte la branche elle-même, qui n'est pas un compte.
- Les membres d'un groupe : `ldapsearch -x -LLL "(cn=GRP-ADMIN-SERVEURS)" member`.
- `cn=admin` apparaît dans tous les groupes : un groupe LDAP standard (`groupOfNames`) ne peut pas être vide, on y met donc un membre technique. Ignorez-le.
- Une valeur illisible après `::` est un texte accentué, encodé en base64. C'est normal.
</details>

### Exercice 2 : créer un compte à la main
Fichier : `travail/ex2_arrivee_manuelle.ldif`

Élodie Vernier commence aujourd'hui à l'entrepôt 05. Sa **fiche RH** est en haut du fichier : matricule, métier, site et
responsable. Vous recopiez ces valeurs, vous n'en inventez aucune. Seul l'`uid` se construit, à partir du nom.
Complétez le fichier, puis envoyez-le à l'annuaire :

```bash
ldapmodify -x -D "cn=admin,dc=alcyon,dc=example" -w alcyon-demo -f travail/ex2_arrivee_manuelle.ldif
```

Chronométrez-vous. C'est votre point de comparaison pour la suite.

<details><summary>💡 Indices</summary>

- Les droits d'Élodie se lisent dans `donnees/matrice-roles.yaml` : `socle: salarie`, puis la ligne `preparateur`, puis le site `ENT-05`. Il y en a 4 en tout.
- Les opérations 3 à 5 sont des copies de l'opération 2 avec un autre nom de groupe. Laissez une **ligne vide** entre deux opérations.
- `Already exists (68)` : le compte a été créé lors d'un essai précédent. Faites `make zero`, puis recommencez.
- `Invalid credentials (49)` : erreur dans le mot de passe ou dans le dn de l'administrateur.
</details>

### Exercice 3 : automatiser l'arrivée
Fichier : `travail/ex3_arrivee.py`

Même travail, mais fait par un script à partir de l'export RH (`donnees/mouvements-rh.csv`). Trois étapes à compléter :
les homonymes, la fiche, les droits. Quand `make check EX=3` est vert, lancez **`make jouer`** et observez.

<details><summary>💡 Indices</summary>

- `rh` est un dictionnaire : `rh["matricule"]` donne `"A00401"`.
- Étape 1 : `uid = base` puis `numero = 2`. Ensuite `while annuaire.par_uid(uid):`, et dans la boucle `uid = f"{base}{numero}"` et `numero += 1`.
- Étape 2 : remplacez `a_completer("Étape 2 : le matricule")` par `rh["matricule"]`. Même idée pour les deux autres lignes, avec les colonnes `metier` et `site` : `title` et `departmentNumber` sont des noms de l'annuaire, ils n'existent pas dans l'export RH.
- Étape 3 : `for groupe in droits_attendus(rh["metier"], rh["site"], matrice):` puis, en retrait, `annuaire.ajouter_groupe(compte, groupe)`.
- En Python, ce qui est « dans » une boucle ou un `if` est décalé de 4 espaces.
</details>

### Exercice 4 : automatiser la mutation
Fichier : `travail/ex4_mutation.py`

Inès Lefort saisissait les factures fournisseurs, elle devient trésorière et lance les paiements. Que se passe-t-il
si on lui ajoute ses nouveaux droits sans retirer les anciens ?

Le script compare deux ensembles de groupes. Le signe `-` donne ce qui est dans le premier et **pas** dans le second.
Pour Inès Lefort :

| | Groupes |
|---|---|
| `actuels` : ce qu'elle a aujourd'hui | GRP-M365, GRP-INTRANET, GRP-SITE-SIEGE, GRP-SAP-FACTURES |
| `attendus` : ce que prévoit la matrice pour son nouveau poste | GRP-M365, GRP-INTRANET, GRP-SITE-SIEGE, GRP-SAP-PAIEMENTS, GRP-BANQUE |
| `actuels - attendus` : **à retirer** | GRP-SAP-FACTURES |
| `attendus - actuels` : **à ajouter** | GRP-SAP-PAIEMENTS, GRP-BANQUE |

Les groupes communs aux deux ensembles ne bougent pas.

<details><summary>💡 Indices</summary>

- Étape 1 : `if compte is None:` puis, en retrait, `raise ValueError(f"matricule {rh['matricule']} inconnu")`.
- Étape 2 : parcourez les groupes à retirer un par un, avec une boucle `for`, et retirez chacun d'eux :

  ```python
      for groupe in actuels - attendus:
          annuaire.retirer_groupe(compte, groupe)
  ```
- Étape 3 : c'est la même boucle en miroir, sur `attendus - actuels`, avec `annuaire.ajouter_groupe(compte, groupe)`.
- Étape 4 : procédez en deux temps. D'abord, retrouvez le compte du responsable : l'export RH donne son matricule, l'annuaire attend son `dn`. Ensuite, modifiez les trois attributs en un seul appel. Remplacez les `...` :

  ```python
      responsable = annuaire.par_matricule(rh["..."])
      annuaire.modifier(compte, {
          "title": rh["..."],
          "departmentNumber": rh["..."],
          "manager": responsable.dn,
      })
  ```

  À gauche, l'attribut de l'annuaire. À droite, la colonne de l'export RH : `metier`, `site` ou `manager`.
</details>

### Exercice 5 : automatiser le départ
Fichier : `travail/ex5_depart.py`

Thierry Colin, administrateur des serveurs, a quitté Alcyon mardi. Trois étapes, et l'ordre compte.

<details><summary>💡 Indices</summary>

- Verrouiller, retirer les groupes, dater, déplacer : quatre appels décrits en haut de `outils/annuaire.py`.
- Ces fonctions attendent la variable `compte`, pas un identifiant écrit en dur comme `"tcolin"`. Le script doit servir pour tous les départs, et l'exercice 6 le réutilise.
- Étape 1 : `annuaire.verrouiller(compte)`.
- Étape 2 : `compte.groupes` contient **plusieurs** groupes, mais `retirer_groupe` n'en retire **qu'un seul à la fois**. Il faut donc une boucle, comme à l'exercice 4 :

  ```python
      for groupe in compte.groupes:
          annuaire.retirer_groupe(compte, groupe)
  ```
- Étape 3 : la date s'écrit avec `annuaire.modifier(compte, {"alcyonDateDesactivation": jour})`. Déplacez le compte ensuite.
- Le verrou s'appuie sur la politique de mots de passe du serveur : même avec le bon mot de passe, la connexion est refusée.
</details>

### Exercice 6 : le cas du prestataire
Fichier : `travail/ex6_prestataire.py`

Le SIRH ne connaît pas les prestataires : personne ne préviendra de leur départ. Deux garde-fous le remplacent, un
**sponsor** interne et une **date de fin**. Ici, la technique est acquise : le code est donné dans les indices.
Concentrez-vous sur le **processus** que le script fait respecter.

| Moment | Règle | Pourquoi |
|---|---|---|
| Demande | Un sponsor interne, encore présent | Quelqu'un répond du prestataire et signale son départ |
| Demande | Une date de fin obligatoire | Sans elle, le compte survit à la mission |
| Demande | Une date de fin à moins d'un an | La mission se renouvelle par une décision, pas par oubli |
| Chaque nuit | Mission terminée : compte désactivé | Personne n'a besoin d'y penser |
| Chaque nuit | Pas de date de fin : compte signalé, pas coupé | Un humain décide avec le métier |

1. Ouvrez `donnees/demandes-prestataires.csv`. Parmi les cinq demandes, lesquelles acceptez-vous ? Pour quel motif refusez-vous les autres ? Attention, un sponsor peut avoir quitté Alcyon : cherchez son matricule dans `donnees/mouvements-rh.csv`.
2. Complétez le script avec le code des indices. Reliez chaque `if` à une règle du tableau.
3. Lancez `make check EX=6`, qui vérifie que votre script applique ces règles.

<details><summary>💡 Indices : le code des deux étapes</summary>

Remplacez chaque ligne `a_completer(...)` par le bloc correspondant, en gardant le décalage à gauche.

- Étape 1, les trois refus :

```python
    if sponsor is None or not sponsor.actif:
        raise ValueError("sponsor interne absent ou parti")
    if not demande["date_fin"]:
        raise ValueError("date de fin obligatoire")
    if demande["date_fin"] > date_max:
        raise ValueError("date de fin à plus d'un an")
```

- Étape 2, le tri de chaque nuit :

```python
        if not fin:
            sans_date.append(compte.uid)
        elif fin < jour:
            desactiver(annuaire, compte, jour)
            desactives.append(compte.uid)
```

- `fin < jour` et non `fin <= jour` : le dernier jour de mission est encore travaillé.
- Pourquoi ne pas couper les comptes sans date ? `ext-caissio` dépanne les caisses de 2 850 magasins : on traite avec le métier, vite, mais pas en aveugle.
- L'exercice 6 réutilise vos fonctions des exercices 3 et 5 : terminez-les d'abord, ou lancez `make rattrapage EX=5`.
</details>

### Exercice 7 : le processus JML et les identités en magasin
Fichier : `travail/ex7_processus.yaml` · à lire : [`docs/magasins.md`](docs/magasins.md) (5 min)

Un script ne vaut que si quelqu'un le déclenche. Écrivez la règle du jeu : qui prévient, en combien de temps, avec
quelle preuve. Puis décidez pour trois cas de magasin. Il n'y a pas une seule bonne réponse. Enfin :

```bash
make processus
```

produit **`livrables/processus-jml.md`**, votre livrable fil rouge n° 2. Poussez-le sur GitHub.

<details><summary>💡 Indices</summary>

- La source qui fait autorité est celle qui apprend l'événement **en premier et à coup sûr**.
- Pour un départ, distinguez le cas normal et le départ conflictuel d'un administrateur.
- Compte partagé : la question n'est pas « est-ce interdit ? » mais « comment sait-on qui l'a utilisé ? ».
</details>

### ➕ Pour aller plus loin : la réconciliation
Fichier : `travail/ex8_reconciliation.py`

Vos scripts traitent les événements qu'on leur transmet. Et ceux qu'on oublie de transmettre ? Comparez l'**état** de
l'annuaire à l'**état** du SIRH (`donnees/effectif-rh.csv`). Vérifiez avec `make check EX=+`, puis lancez
`make reconciliation` sur votre annuaire, **avant et après** `make jouer`.

Un salarié est parti sans que personne ne transmette le mouvement. Trouvez-le.

**Encore plus loin :**
- Un ancien salarié revient (*rehire*). Que fait votre script d'arrivée ? Que devrait-il faire ?
- Un sponsor quitte Alcyon : que deviennent ses prestataires ? Ajoutez la vérification.
- Vos scripts se connectent en `cn=admin`. Écrivez l'ACL d'un compte de service `svc-jml` qui n'aurait que les droits
  nécessaires (`annuaire/slapd.conf.modele`).

---

## Rappels de cours

| Notion | En une phrase |
|---|---|
| **Entité et identité** | Une personne (entité) peut avoir plusieurs identités : un ensemble d'attributs dans un contexte donné. |
| **Compte** | La représentation technique d'une identité dans un système. |
| **Source faisant autorité** | Le système dont l'information prévaut : le SIRH pour les salariés, le contrat pour les prestataires. |
| **Provisioning / déprovisioning** | Créer, modifier, puis retirer comptes et droits dans les systèmes cibles. |
| **JML** | *Joiner, Mover, Leaver* : arrivée, mutation, départ. |
| **RBAC** | Les droits viennent du rôle : « acheteur » donne `GRP-SAP-ACHATS`. |
| **ABAC** | Les droits viennent d'attributs évalués par une règle : site = ENT-05 donne `GRP-SITE-ENT05`. |
| **Idempotence** | Relancer le script ne change rien de plus : indispensable quand il tourne chaque nuit. |
| **Réconciliation** | Comparer l'état réel à l'état attendu pour trouver les écarts. |

## Pour réviser

- ISO/IEC 24760-1:2025, vocabulaire de la gestion des identités ; ISO/IEC 27002:2022, mesures 5.16 (identités) et 5.18 (droits d'accès)
- NIST CSF 2.0, catégorie PR.AA ; NIST SP 800-63-4 (2025) ; NIST SP 800-162 (ABAC)
- ANSSI, [Fiches pratiques ReCyF](https://messervices.cyber.gouv.fr/guides/fiches-pratiques-recyf), fiche « Gestion des identités »
- CNIL, [Sécurité : gérer les habilitations](https://cnil.fr/fr/securite-gerer-les-habilitations)
