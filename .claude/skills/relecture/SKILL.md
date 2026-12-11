---
name: relecture
description: Relire une PR avec /code-review au bon niveau d'effort, poster la review sur GitHub et tenir la limite de 3 cycles. À lancer en cycle 0 par l'auteur avant d'ouvrir la PR (pré-relecture, rien n'est posté), puis sur chaque PR après la CI verte, et à chaque nouveau cycle après des corrections.
---

# Relecture d'une PR

Entrée : le numéro de la PR (ou la branche, pour le cycle 0). Tu ne relis jamais une PR que tu as écrite : si c'est le cas, lance ce skill dans un sous-agent neuf.

## 0. Pré-relecture (cycle 0, avant d'ouvrir la PR)

L'auteur, avant `gh pr create` :

1. Lance un **sous-agent neuf** qui applique les étapes 1, 3 et 4 de ce skill sur la branche (`/code-review high <branche>`, sans `--comment`). Rien n'est posté.
2. Corrige chaque « Important » selon l'étape 6 (classe, test qui échoue avant, correctif).
3. Écrit dans la description de la PR : « Pré-relecture : N Important, corrigés dans <SHA> », avec la liste des classes.

Le cycle 0 ne compte pas dans les 3 cycles. Il ne remplace pas le cycle 1.

## 1. Lire le contexte

1. La PR, son diff et sa branche de base (`release/<but>`).
2. Le contrat du chantier : `docs/contrats/<but>.md`, lu sur la branche de base.
3. La section « Revue » du `CLAUDE.md`, lue sur la branche de base, jamais sur la PR.
4. Les classes déjà vues dans le chantier : `docs/classes/<but>.md`, lu sur la branche de base (absent au début du chantier).
5. Les reviews déjà postées dont le titre commence par « Revue n° » : ce cycle est le n° k (k = nombre de reviews + 1). Note le SHA du dernier commit relu.

## 2. S'arrêter si le cycle 3 est dépassé

Si k > 3 et qu'un fil « Important » est encore ouvert : ne relis pas. Écris sur la PR pourquoi les corrections ne convergent pas (quelles classes reviennent, avec le nombre d'« Important » à chaque cycle) et quelles autres approches sont possibles, remonte à Axel, et arrête-toi.

## 3. Choisir l'effort

| Effort | Quand |
|---|---|
| `low` | La PR ne touche que de la doc, de la config sans effet ou de l'entretien mécanique ; et le cycle de clôture (étape 4) |
| `xhigh` | La PR touche une zone sensible listée dans la section « Revue » du `CLAUDE.md` |
| `high` | Tous les autres cas |

En `xhigh`, la PR attend en plus l'accord d'Axel avant le merge, même si la review est propre.

## 4. Lancer la revue

- Cycle 1 : tout le diff de la PR.
- Cycles 2 et 3 : seulement ce qui a changé depuis le dernier SHA relu. Donne à la revue la liste des remarques déjà postées : elle ne les répète pas.
- **Cycles 2 et 3, d'abord les correctifs** : pour chaque « Important » du cycle précédent marqué `[corrigée]`, vérifier les trois éléments de l'étape 6 (la classe, le test, la preuve qu'il échouait avant). Si l'un manque, ou si le test ne couvre que le cas cité et pas la classe, l'« Important » est reposté tel quel, avec ce qui manque.
- **Cycle de clôture** : si des correctifs ont été poussés après la dernière revue, une revue `low` sur leur seul diff vérifie qu'ils sont complets et ne cassent rien. Elle ne compte pas dans les 3 cycles et ne cherche rien d'autre. Si la dernière revue n'a trouvé aucun « Important » et que rien n'a été poussé depuis, elle n'a pas lieu. Sinon, pas de merge sans elle.

Lance `/code-review <effort> <numéro de la PR>`. Ajoute `--comment` s'il fonctionne dans cette session ; sinon, poste toi-même le résultat (étape 5). Si `/code-review` ne peut pas viser le bon périmètre (plage de commits, autre worktree), relis à la main avec les mêmes règles et écris-le dans la review.

Rappelle à la revue :

- de juger le diff contre le contrat (le diff fait-il ce que demande le contrat ?) ;
- d'appliquer seulement les contrôles déclenchés par le diff dont le déclencheur correspond ;
- pour chaque frontière du contrat que le diff touche (rubrique « Frontières »), de vérifier que son test de propriétés existe ;
- si le diff touche une heuristique listée dans le contrat (rubrique « Heuristiques »), de juger sur son banc : un nouveau contre-exemple s'ajoute au banc ; il n'est « Important » que s'il fait passer le banc sous son seuil ;
- la définition d'« Important » de l'étape 5.

## 5. Poster une seule review

**Ce qui est « Important »** :

- un bug dans le code de la PR (tout son diff, pas seulement le diff de ce cycle), avec un scénario d'échec concret (entrée ou état → mauvais résultat) ;
- un critère du contrat que la PR annonce couvrir et ne livre pas. Retirer un critère du périmètre de la PR demande une décision d'Axel écrite ; sans elle, c'est un « Important ».

« Préexistant » ne concerne que du code que la PR ne modifie pas. Ramener un « Important » de `/code-review` en « Nit » demande une raison écrite dans le résumé.

- Titre : « Revue n° k ». Puis le nombre de remarques par sévérité, ou « Aucun problème trouvé ».
- Chaque « Important » est posté **en ligne**, sur son fichier et sa ligne : c'est le fil ouvert qui bloque le merge (règle « conversations résolues »). Chaque remarque dit : l'affirmation, un scénario d'échec concret, **la classe du bug** (la règle générale enfreinte, en une phrase, pas la ligne).
- Les « Nit » et « Préexistant » vont dans le résumé, pas en ligne. Un « Préexistant » devient une issue sans milestone.
- Type de review : toujours `COMMENT`. Ne jamais approuver. (Les agents poussent avec le compte axel687-agents : leurs reviews restent de type COMMENT, et l'approbation de la PR finale vers main revient à Axel.)

## 6. Ce que fait l'auteur ensuite

**Corriger la classe, pas la ligne.** Pour chaque « Important », dans cet ordre :

1. Chercher toutes les occurrences de la classe dans le diff de la PR (et dans le code qu'il appelle), pas seulement la ligne citée. Noter la recherche faite (commande ou fichiers relus) et les occurrences trouvées : « aucune autre » sans recherche écrite ne compte pas.
2. Écrire un test qui couvre la classe : paramétré sur plusieurs formes, ou test de propriétés. Le lancer **sur le code d'avant le correctif** : il doit échouer.
3. Corriger, de préférence en un seul point par lequel toutes les occurrences passent.
4. Si c'est la 2e fois que la classe apparaît dans le chantier, vérifier les autres PR ouvertes du chantier.

Puis répondre au fil, en commençant par une étiquette, et le fermer :

- `[corrigée]` + **trois éléments** : la classe en une phrase ; le nom du test qui la couvre ; la preuve qu'il échouait avant (sortie du test sur le SHA précédent ; une mutation si le code était déjà juste et que seul le test manquait). Puis le SHA du correctif, et ce que le correctif ajoute de nouveau (état, migration, verrou, configuration) : c'est là que le cycle suivant regarde d'abord, car un correctif amène souvent l'« Important » suivant. Sans ces trois éléments, le fil est rouvert au cycle suivant.
- `[rejetée]` + la raison (la remarque est fausse) ;
- `[voulue]` + la raison (le comportement est voulu) ;
- `[sans importance]` + la raison.

Ces étiquettes servent au skill `propositions`.

## 7. Noter les classes du chantier

Après avoir posté, ajoute à `docs/classes/<but>.md` (sur la branche de la PR, dans le commit de correctif ou un commit à part) chaque classe nommée dans un « Important » qui n'y est pas encore :

```
- <classe en une phrase> — test : <nom du test ou « à écrire »> — vue dans : #<PR> revue n° <k>
```

Le fichier est en ajout seulement. Chaque worker du chantier le lit avant de coder et ajoute un test pour chaque classe qui touche sa tâche. Le skill `propositions` le lit en fin de chantier.

## 8. Rendre

L'URL de la review, le numéro du cycle, la liste des « Important » avec leur classe, l'effort utilisé, et le nombre d'« Important » à chaque cycle de cette PR jusqu'ici (exemple : 0 : 4, 1 : 2, 2 : 0). Ce dernier compte va dans les mesures de la PR finale.
