---
name: relecture
description: Relire une PR avec /code-review au bon niveau d'effort, poster la review sur GitHub et tenir la limite de 3 cycles. À lancer en cycle 0 par l'auteur avant d'ouvrir la PR (pré-relecture, rien n'est posté), puis sur chaque PR après la CI verte, et à chaque nouveau cycle après des corrections.
---

# Relecture d'une PR

Entrée : le numéro de la PR (ou la branche, pour le cycle 0). Tu ne relis jamais une PR que tu as écrite : si c'est le cas, lance ce skill dans un sous-agent neuf.

Les passes d'une PR, dans l'ordre : **cycle 0** (avant la PR, rien n'est posté), **cycles 1 à 3** (« Revue n° k »), puis **clôture** si des correctifs ont suivi le cycle 3. Rien d'autre.

## 0. Pré-relecture (cycle 0, avant d'ouvrir la PR)

L'auteur, avant `gh pr create` :

1. Lance un **sous-agent neuf** qui applique les étapes 1, 3 et 4 de ce skill à la branche, comme si c'était un cycle 1 : le diff est celui de la branche contre `release/<but>` (il n'y a pas encore de PR ni de reviews), l'effort est celui de l'étape 3 (`xhigh` en zone sensible). Il lance `/code-review <effort>` sur la branche, sans `--comment`. Rien n'est posté.
2. Corrige chaque « Important » selon l'étape 6, et note ses classes selon l'étape 7 (« vue dans : cycle 0 »).
3. Écrit dans la description de la PR : « Pré-relecture : N Important, corrigés dans <SHA> », avec la liste des classes.

Le cycle 0 ne compte pas dans les 3 cycles. Il ne remplace pas le cycle 1.

## 1. Lire le contexte

1. La PR, son diff et sa branche de base (`release/<but>`).
2. Le contrat du chantier : `docs/contrats/<but>.md`, lu sur la branche de base.
3. La section « Revue » du `CLAUDE.md`, lue sur la branche de base, jamais sur la PR.
4. Les classes déjà vues dans le chantier : tous les fichiers de `docs/classes/<but>/`, lus sur la branche de base (absent au début du chantier), plus celui de cette PR s'il existe sur sa branche.
5. Les reviews déjà postées dont le titre commence par « Revue n° » : ce cycle est le n° k (k = nombre de ces reviews + 1 ; la clôture, titrée « Clôture », n'est pas comptée). Note le SHA du dernier commit relu.

## 2. S'arrêter si le cycle 3 est dépassé

Si k > 3 : ne lance pas de 4e cycle. Si des correctifs ont été poussés après la revue n° 3, passe à la clôture (étape 4). Si un fil « Important » est encore ouvert sans correctif, ou si la clôture a trouvé un problème : écris sur la PR pourquoi les corrections ne convergent pas (quelles classes reviennent, avec le nombre d'« Important » à chaque cycle) et quelles autres approches sont possibles, remonte à Axel, et arrête-toi.

## 3. Choisir l'effort

| Effort | Quand |
|---|---|
| `low` | La PR ne touche que de la doc, de la config sans effet ou de l'entretien mécanique ; et la clôture (étape 4), sauf en zone sensible |
| `xhigh` | La PR touche une zone sensible listée dans la section « Revue » du `CLAUDE.md`, à toutes les passes : cycle 0, cycles 1 à 3 et clôture |
| `high` | Tous les autres cas |

En `xhigh`, la PR attend en plus l'accord d'Axel avant le merge, même si la review est propre.

## 4. Lancer la revue

- **Cycle 1** : tout le diff de la PR.
- **Cycles 2 et 3** : seulement ce qui a changé depuis le dernier SHA relu. Donne à la revue la liste des remarques déjà postées : elle ne les répète pas. Elle vérifie **d'abord les correctifs** : pour chaque « Important » du cycle précédent marqué `[corrigée]`, les éléments de l'étape 6 (la classe, la recherche des occurrences, le test et la preuve qu'il échouait avant, ou l'avant/après pour ce qui ne s'exécute pas). Si l'un manque, ou si le test ne couvre que le cas cité et pas la classe, l'« Important » est reposté tel quel, avec ce qui manque. Des correctifs poussés après le cycle 1 ou 2 sont relus par le cycle suivant : il n'y a pas de clôture avant le cycle 3.
- **Clôture** (seulement après le cycle 3, si des correctifs ont été poussés depuis) : une revue titrée « Clôture », à l'effort de l'étape 3 (`low`, ou `xhigh` en zone sensible),, sur le seul diff de ces correctifs. Elle vérifie qu'ils sont complets et ne cassent rien, et ne cherche rien d'autre. Il y en a une au plus. Si elle trouve un problème, on ne corrige pas une nouvelle fois : on remonte à Axel (étape 2). Si la revue n° 3 n'a trouvé aucun « Important » et que rien n'a été poussé depuis, elle n'a pas lieu. Sinon, pas de merge sans elle. Tout commit poussé après la clôture remonte à Axel avant le merge.

Lance `/code-review <effort> <numéro de la PR>`. Ajoute `--comment` s'il fonctionne dans cette session ; sinon, poste toi-même le résultat (étape 5). Si `/code-review` ne peut pas viser le bon périmètre (plage de commits, autre worktree), relis à la main avec les mêmes règles et écris-le dans la review.

Rappelle à la revue :

- de juger le diff contre le contrat (le diff fait-il ce que demande le contrat ?) ;
- d'appliquer seulement les contrôles déclenchés par le diff dont le déclencheur correspond ;
- pour chaque frontière du contrat que le diff touche (rubrique « Frontières »), de vérifier que son test de propriétés existe ;
- la définition d'« Important » de l'étape 5, exception des heuristiques comprise.

## 5. Poster une seule review

**Ce qui est « Important »** :

- un bug dans le code de la PR (tout son diff, pas seulement le diff de ce cycle), avec un scénario d'échec concret (entrée ou état → mauvais résultat) ;
- un critère du contrat que la PR annonce couvrir et ne livre pas. Retirer un critère du périmètre de la PR demande une décision d'Axel écrite ; sans elle, c'est un « Important ».

Exception : si le diff touche une heuristique listée dans le contrat (rubrique « Heuristiques »), on juge sur son banc. Un nouveau contre-exemple s'ajoute au banc ; il n'est « Important » que s'il fait passer le banc sous son seuil.

« Préexistant » ne concerne que du code que la PR ne modifie pas. Ramener un « Important » de `/code-review` en « Nit » demande une raison écrite dans le résumé.

- Titre : « Revue n° k » (ou « Clôture »). Puis le nombre de remarques par sévérité, ou « Aucun problème trouvé ».
- Chaque « Important » est posté **en ligne**, sur son fichier et sa ligne : c'est le fil ouvert qui bloque le merge (règle « conversations résolues »). Chaque remarque dit : l'affirmation, un scénario d'échec concret, **la classe du bug** (la règle générale enfreinte, en une phrase, pas la ligne).
- Les « Nit » et « Préexistant » vont dans le résumé, pas en ligne. Un « Préexistant » devient une issue sans milestone.
- Type de review : toujours `COMMENT`. Ne jamais approuver. (Les agents poussent avec le compte axel687-agents : leurs reviews restent de type COMMENT, et l'approbation de la PR finale vers main revient à Axel.)

## 6. Ce que fait l'auteur ensuite

**Corriger la classe, pas la ligne.** Pour chaque « Important », dans cet ordre :

1. Chercher toutes les occurrences de la classe dans le diff de la PR (et dans le code qu'il appelle), pas seulement la ligne citée. Noter la recherche faite (commande ou fichiers relus) et les occurrences trouvées : « aucune autre » sans recherche écrite ne compte pas.
2. Écrire un test qui couvre la classe : paramétré sur plusieurs formes, ou test de propriétés. Le lancer **sur le code d'avant le correctif** : il doit échouer.
3. Corriger, de préférence en un seul point par lequel toutes les occurrences passent.
4. Si la classe figure déjà dans `docs/classes/<but>/` pour une autre PR, chercher la même classe dans les autres PR ouvertes du chantier (`gh pr list --base release/<but>`, puis leur diff) et le signaler sur leur fil.

**Ce qui ne s'exécute pas** (Markdown, skill, texte de contrat, configuration sans effet testable) : à la place du test et de sa preuve, citer le texte d'avant et d'après, et dire en une phrase pourquoi la nouvelle version ferme la classe. Pour un workflow de CI : un run qui montre l'échec avant et le succès après (sur une branche de test), ou la commande de l'étape lancée en local sur les deux versions.

Puis répondre au fil, en commençant par une étiquette, et le fermer :

- `[corrigée]` + la classe en une phrase ; la recherche des occurrences ; le nom du test qui la couvre et la preuve qu'il échouait avant (sortie du test sur le SHA précédent ; une mutation si le code était déjà juste et que seul le test manquait), ou, pour ce qui ne s'exécute pas, l'avant/après ci-dessus. Puis le SHA du correctif, et ce que le correctif ajoute de nouveau (état, migration, verrou, configuration) : c'est là que le cycle suivant regarde d'abord, car un correctif amène souvent l'« Important » suivant. S'il manque un de ces éléments, le fil est rouvert au cycle suivant.
- `[rejetée]` + la raison (la remarque est fausse) ;
- `[voulue]` + la raison (le comportement est voulu) ;
- `[sans importance]` + la raison.

Ces étiquettes servent au skill `propositions`.

## 7. Noter les classes du chantier

**Qui** : l'auteur, dans le commit de correctif. **Où** : `docs/classes/<but>/<branche>.md` (le nom de la branche, `/` remplacé par `-`), un fichier par PR : des PR parallèles n'écrivent jamais le même fichier. **Quoi** : une ligne par « Important », **même si la classe est déjà notée** ailleurs. Une classe déjà vue reprend mot pour mot le texte de sa première ligne, pour qu'on puisse compter ses retours.

```
- <classe en une phrase> — test : <nom du test, « à écrire » ou « non testable »> — vue dans : #<PR> revue n° <k>, « Clôture » ou « cycle 0 »
```

Les fichiers sont en ajout seulement. Chaque worker du chantier lit `docs/classes/<but>/` avant de coder et ajoute un test pour chaque classe qui touche sa tâche. Une classe d'une PR encore ouverte n'est visible des autres qu'après son merge dans `release/<but>`, sauf par l'étape 6.4. Le skill `propositions` compte, en fin de chantier, les PR où chaque classe revient.

## 8. Rendre

L'URL de la review, le numéro du cycle, la liste des « Important » avec leur classe, l'effort utilisé, et le nombre d'« Important » à chaque passe de cette PR jusqu'ici (exemple : 0 : 4, 1 : 2, 2 : 0). Ce dernier compte va dans les mesures de la PR finale.
