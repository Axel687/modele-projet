# Modèle de projet

Dépôt modèle pour démarrer un projet avec le workflow « Addy Paseo » : `WORKFLOW.md`, modèle de `CLAUDE.md`, CI, skills des agents et fichiers de mémoire.

Après « Use this template » :

1. Écrire le `CLAUDE.md` (remplacer les `<...>`).
2. Régler la protection de `main` (elle ne se copie pas avec le modèle).
3. Remplir l'étape « Commandes de vérification » de `.github/workflows/ci.yml`.
4. Faire remplir la section « Ce projet » de `.claude/skills/verify/SKILL.md` par un agent au premier chantier, puis la relire et la committer soi-même.
5. Pilotage Notion : `pilotage init <projet> --repo <chemin>` (skill `pilotage-init`). Il crée la page agents et le jeton du serveur MCP. `.claude/settings.json` est déjà fourni par le modèle (connecteurs Notion et Obsidian de claude.ai coupés) ; ne le retirer que pour un dépôt qui en a besoin (`ecosys-notion`).
6. Supprimer le dossier `outils-modele/` : il ne sert qu'au modèle.
7. Telegram : rien à faire si `depots_sous = ["~"]` dans `~/.config/notif/config.toml`. Vérifier avec `notif etat` dans le dépôt.

Nouvelle machine : installer d'abord les outils du poste, une fois, à partir de leurs dépôts (`setup-telegram/docs/installation.md`, `ecosys-notion/docs/installation.md`). Leur usage par les agents est décrit dans `WORKFLOW.md`, section « Outils du poste ».

## Mettre les projets à jour quand le modèle change

`outils-modele/sync_modele.py` recopie les fichiers maîtres du modèle (`WORKFLOW.md`, skills communs, règles `deny` de `.claude/settings.json`) dans les projets, une PR par projet. Il part de `origin/main` du modèle et de chaque projet, dans un worktree temporaire, et ne touche jamais au dossier de travail d'un projet. Il ne modifie pas le `CLAUDE.md` : il affiche les lignes du modèle qui y manquent.

```bash
python3 outils-modele/sync_modele.py ~/projet-a ~/projet-b              # à blanc : ce qui changerait
python3 outils-modele/sync_modele.py --diff ~/projet-a                  # à blanc, diff complet
python3 outils-modele/sync_modele.py --appliquer ~/projet-a ~/projet-b  # branche chore/modele-vX.Y + PR
```

Un fichier maître modifié sur place dans un projet est signalé (« écart perdu au merge ») : le faire remonter d'abord dans le modèle s'il faut le garder. Les projets qui ne doivent pas recevoir une règle `deny` sont listés dans `EXCEPTIONS_DENY`. Tests : `python3 -m unittest discover -s outils-modele`.
