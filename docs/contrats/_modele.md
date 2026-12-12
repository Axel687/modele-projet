# Contrat : <but>

Modèle de contrat (copié par `outils-modele/sync_modele.py`). Copier ce fichier en `docs/contrats/<but>.md` à la fin du plan, sur la branche `release/<but>`, et remplir chaque rubrique. Une rubrique sans objet porte « Aucune » et une raison, jamais un vide.

## 1. But

<Le résultat attendu, pas l'activité. Figé : le changer demande l'accord d'Axel.>

## 2. Pourquoi

<Ce que l'agent ne peut pas trouver dans le code.>

## 3. Contraintes et exclusions

- Contraintes : <…>
- Exclu : <…>

## 4. Frontières

Chaque endroit où une donnée entre de l'extérieur : ce qu'un agent envoie, ce qu'une API ou un site renvoie, ce qu'un utilisateur saisit, un fichier lu. Pour chacune, la propriété qui doit tenir **pour toute entrée**, pas seulement pour le chemin prévu. Elle est testée (test de propriétés ou test paramétré sur des formes inattendues) dans la première PR qui touche la frontière.

| Frontière | Pour toute entrée… | Test |
|---|---|---|
| <ex. outils MCP : valeurs envoyées par l'agent> | <ex. une forme inattendue est refusée avant l'appel réseau, jamais une trace Python> | <chemin du test, ou « à écrire dans la PR n » > |

## 5. Heuristiques

Le code qui devine au lieu de savoir (regex ou mots-clés sur du texte libre, normalisations, détecteurs). Il n'a pas de version exacte : on le juge sur un banc de cas réels étiquetés, contre un seuil fixé par Axel.

| Fonction | Banc | Seuil (décidé par Axel) |
|---|---|---|
| <ex. `is_internship`> | <`tests/banc/is_internship/`> | <ex. ≤ 5 % d'offres mal classées, 0 fuite> |

En relecture, un nouveau contre-exemple s'ajoute au banc ; il ne bloque que s'il fait passer le banc sous le seuil.

## 6. Fini quand

Critères vérifiables par une machine, et comment on les vérifie.

1. <critère> — vérifié par <commande, test, mesure>

## 7. Budget

- Plafond de temps : <durée> (obligatoire).
- Date de bilan : <AAAA-MM-JJ>. À cette date, si le chantier n'est pas fini : un bilan écrit dans la PR finale, ou dans une PR d'arrêt si le chantier s'arrête (fait, pas fait, pourquoi, ce qui reste sur la branche), et un rapport `pilotage` au statut `bloqué` ou `fini`. Un chantier n'est jamais laissé sans PR de fin.

## 8. Revenir vers Axel si

- Décision produit ou sécurité.
- Action irréversible.
- But à changer.
- Seuil d'une heuristique à fixer ou à changer.
- <autre>

## Classes de bugs du chantier

Tenues dans `docs/classes/<but>/`, un fichier par PR, par le skill `relecture` (étape 7), en ajout seulement. Chaque worker les lit avant de coder.
