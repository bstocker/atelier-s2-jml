FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04
# OpenLDAP est installé mais ne démarre pas seul : `make annuaire` le lance avec les données de l'atelier.
RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d && chmod +x /usr/sbin/policy-rc.d \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      slapd ldap-utils make python3 python3-ldap3 python3-yaml \
 && rm -rf /var/lib/apt/lists/*
# Raccourcis pour les commandes ldapsearch et ldapmodify
ENV LDAPURI=ldap://localhost:1389 LDAPBASE=dc=alcyon,dc=example
