# Journal d'expériences

Une entrée par prototypage (skill `prototyper`). Les critères sont écrits **avant** de construire.

## AAAA-MM-JJ — <question à trancher>

- Options : <liste>
- Critères : <script de mesure ou tests, seuils, ce qui départage>
- Plafond de temps : <durée>
- Résultats : <chiffres par option>
- Retenue : <option> ; écartées : <options et pourquoi>
- Coût : <options en parallèle, durée, jauge 5 h et hebdomadaire avant et après>

## 2026-12-11 — La nouvelle procédure de relecture fait-elle converger les PR ?

- Question : les leviers 1 (corriger la classe, test qui échoue avant), 4 (pré-relecture, cycle 0), 7 (définition stricte d'« Important ») et le cycle de clôture, écrits dans `.claude/skills/relecture/SKILL.md` (branche `feat/relecture-convergente`), ramènent-ils à 3 cycles au plus des PR qui n'ont pas convergé ?
- Options : procédure actuelle (historique réel) contre procédure nouvelle (rejeu).
- PR rejouées : internship #2 (5 cycles, 10/7/5/6/3 Important), ecosysteme-drop #8 (6 cycles, 3/1/1/1/1/0), vinted-scan #30 (7 cycles, 5/2/2/1/1/1/0).
- Méthode : par PR, un worktree local au SHA relu au cycle 1, jamais poussé ; l'agent de rejeu joue l'auteur ; chaque relecture (cycle 0, cycles 1 à 4, clôture) est faite par un sous-agent neuf avec le brouillon du skill ; rien n'est posté sur GitHub. Un juge neuf compare ensuite le code final du rejeu aux « Important » de tous les cycles réels.
- Critères (écrits avant) :
  1. cycles officiels (hors cycle 0 et clôture) ≤ 3 pour chaque PR ;
  2. couverture : au moins 80 % des « Important » réels de tous les cycles sont absents du code final du rejeu (corrigés ou jamais introduits), selon le juge ;
  3. aucun « Important » réel de la zone sensible (vie privée pour internship) laissé dans le code final ;
  4. commandes « Vérifier son travail » du projet vertes sur le code final.
  Départage : nombre total d'« Important » trouvés après le cycle 1 (plus bas = mieux).
- Plafond de temps : 3 h pour les trois rejeux en parallèle.
- Limites connues : un seul rejeu par PR (la relecture n'est pas déterministe) ; le rejeu connaît la procédure mais pas les remarques réelles (on ne les lui donne pas) ; jauge d'usage non lisible depuis la session.
- Résultats (rejeux faits le 2026-12-11 ; un juge neuf par PR a comparé le code final du rejeu aux « Important » réels) :

  | PR | Cycles réels | Cycles rejeu (0 / 1 / 2 / 3, clôture) | Couverture des « Important » réels | Critère 4 |
  |---|---|---|---|---|
  | internship #2 | 5 (10/7/5/6/3) | 4 / 5 / 3 / 1, clôture 0 | 14/31 = 45 % (5 corrigés, 9 jamais introduits) ; **11 restent en zone vie privée** | vert (148 tests) |
  | vinted-scan #30 | 7 (5/2/2/1/1/1/0) | 4 / 2 / 2 / 0 | 6/11 = 55 % (2 corrigés, 4 jamais introduits) ; 2 régressions (faux zéros, pic au 1er jour) ; un critère du contrat (affaires) abandonné avec l'accord du relecteur | vert, e2e compris |
  | ecosysteme-drop #8 | 6 (3/1/1/1/1/0) | 2 / 2 / 2 / 0 | 2/7 = 29 % (1 corrigé, 1 jamais introduit) ; la classe principale (réglage d'essai qui détourne la sauvegarde de prod) jamais vue | vert (122 tests) |

  - Critère 1 (≤ 3 cycles) : tenu 3 fois sur 3.
  - Critère 2 (couverture ≥ 80 %) : **raté 3 fois sur 3** (29 à 55 %).
  - Critère 3 (zone sensible) : **raté** (11 « Important » vie privée restants dans internship).
  - Dans l'autre sens, le rejeu a trouvé de vrais défauts que la PR réelle a laissés passer (ecosysteme-drop : DDL entre `pg_dump` et l'inventaire ; unité de sauvegarde qui ne démarre pas la base).
- Lecture : le rejeu converge parce qu'il **trouve moins**, pas parce qu'il corrige mieux. Dans les PR réelles, les cycles 2 à 5 trouvaient surtout des défauts **déjà présents au cycle 1** et non vus (internship : 10 au cycle 1 réel, 9 au cycle 0 + 1 du rejeu, presque tous différents). Une passe de relecture n'est qu'un échantillon des défauts ; les cycles réels successifs étaient des échantillons de plus. Réduire les cycles sans augmenter ce que trouve chaque passe revient à merger plus de bugs.
- Ce qui a marché, d'après les fils du rejeu : le contrôle des correctifs aux cycles 2 et 3 (mutation, test qui ne couvre que le cas cité, faux `[voulue]` repérés) ; la preuve « échouait avant ».
- Ce qui a nui : la règle « aux cycles 2 et 3, hors du diff relu = Préexistant » (elle aurait rendu non bloquants des défauts du code de la PR trouvés tard) ; un « Important » ramené en « Nit » par le relecteur sans raison écrite ; un critère du contrat retiré sans décision d'Axel.
- Retenue : en partie. Gardés : le cycle 0, le contrôle des correctifs, la preuve « échouait avant », la clôture, le fichier des classes. Retirés : la règle « Préexistant aux cycles 2 et 3 ». Ajoutés : un critère du contrat non livré est « Important » ; ramener un « Important » en « Nit » demande une raison écrite ; la recherche des occurrences est écrite.
- Critère de maintien (date : 2026-12-31), sur les PR de tâche mergées dans les projets depuis le merge de la PR #8. On mesure ce qui a fait échouer le rejeu (des défauts laissés passer), pas la convergence :
  1. **Bugs passés à travers par PR mergée** (reverts, correctifs d'un bug introduit par une PR antérieure, issues de bug qui citent une PR) : pas plus que sur la semaine de référence du 2026-12-04 au 2026-12-11, comptée de la même façon le jour du bilan.
  2. **Cycle 0** : il trouve au moins un « Important » dans au moins une PR sur deux (lignes « cycle 0 » de `docs/classes/<but>/`). Sinon, il ne fait que coûter : on le retire.
  3. **Clôture** : chaque clôture lancée est listée avec ce qu'elle a trouvé. On la retire seulement si un bug passé à travers vient d'un correctif qu'elle a relu sans le signaler. Avec moins de 3 clôtures, on la garde faute de données.
  Le nombre de remontées à Axel pour non-convergence est relevé pour information. Ce n'est pas un critère : le rejeu montre qu'il peut baisser parce qu'on trouve moins.
- Bilan : c'est **Axel** qui le déclenche, à partir du 2026-12-31. Une session neuve lit cette entrée, applique le critère et rend les chiffres ; Axel tranche. C'est noté dans « À décider par toi » de la PR #8 (une issue de suivi n'a pas pu être ouverte, faute d'autorisation dans la session).
- Après la revue n° 1 de la PR #8 : clôture limitée à après le cycle 3, titrée et bornée ; un fichier de classes par PR (`docs/classes/<but>/<branche>.md`), une ligne par « Important » ; cycle 0 à l'effort de l'étape 3, classes notées ; cas de ce qui ne s'exécute pas (avant/après à la place du test).
- Expérience suivante proposée : augmenter ce que trouve le cycle 1 (2 ou 3 relecteurs neufs en parallèle, union des « Important »), mesurée sur les mêmes 3 PR par la même vérité terrain (`couverture` des « Important » réels au cycle 1 seul).
- Limites : un rejeu par PR (la relecture n'est pas déterministe) ; « jamais introduit » est un mérite discutable (code que le rejeu n'a pas écrit) ; un juge (ecosysteme-drop) n'a pas pu lancer git (quota de `/tmp` plein) et a lu les fichiers directement ; un relecteur du rejeu internship a lu le schéma (pas les données) de la vraie base `~/.local/share/internship/stages.sqlite` sans qu'on le lui demande.
- Nettoyage : worktrees `~/rejeu/{internship,ecosysteme-drop,vinted-scan}` et branches locales `proto/rejeu-relecture` gardés pour lecture jusqu'au 2026-12-14, puis supprimés ; fils des rejeux dans `~/rejeu/*-fil.md`.
- Coût : 3 rejeux en parallèle puis 3 juges ; environ 1 h de travail effectif par rejeu (interrompus 1 h 05 par la limite 5 h, atteinte pendant l'expérience) ; jauge hebdomadaire : non mesuré (non lisible depuis la session).
