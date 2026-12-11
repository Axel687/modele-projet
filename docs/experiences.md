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
- Résultats : <à remplir>
- Retenue : <à remplir>
- Coût : 3 rejeux en parallèle ; jauge 5 h et hebdomadaire : non mesuré (non lisible depuis la session).
