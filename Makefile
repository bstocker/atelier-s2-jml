# Atelier S2 : commandes utiles (tapez `make` pour l'aide)
PY ?= python3
EX ?=

.PHONY: aide annuaire zero check jouer processus reconciliation rattrapage

aide:
	@echo "make annuaire          démarre l'annuaire OpenLDAP (automatique à l'ouverture du Codespace)"
	@echo "make zero              remet VOTRE annuaire dans son état de départ"
	@echo "make check             vérifie tous les exercices"
	@echo "make check EX=3        vérifie seulement l'exercice 3 (EX=+ pour le dernier)"
	@echo "make jouer             applique vos scripts validés à votre annuaire"
	@echo "make processus         produit livrables/processus-jml.md (après l'exercice 7)"
	@echo "make reconciliation    lance votre réconciliation (pour aller plus loin)"
	@echo "make rattrapage EX=3   charge la solution des exercices 1 à 3 pour continuer"

annuaire:
	@$(PY) outils/serveur.py demarrer

zero:
	@$(PY) outils/serveur.py reinitialiser

check:
	@$(PY) outils/verifier.py $(EX)

jouer:
	@$(PY) outils/jouer.py

processus:
	@$(PY) outils/processus.py

reconciliation:
	@$(PY) outils/reconciliation.py

rattrapage:
	@$(PY) outils/rattrapage.py $(EX)
