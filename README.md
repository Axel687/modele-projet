# Modèle de projet

Dépôt modèle pour démarrer un projet avec le workflow « Addy Paseo » : `WORKFLOW.md`, modèle de `CLAUDE.md`, CI, skills des agents et fichiers de mémoire.

Après « Use this template » :

1. Écrire le `CLAUDE.md` (remplacer les `<...>`).
2. Régler la protection de `main` (elle ne se copie pas avec le modèle).
3. Remplir l'étape « Commandes de vérification » de `.github/workflows/ci.yml`.
4. Faire remplir la section « Ce projet » de `.claude/skills/verify/SKILL.md` par un agent au premier chantier, puis la relire et la committer soi-même.
5. Pilotage Notion : `pilotage init <projet> --repo <chemin>` (skill `pilotage-init`). Il crée la page agents et le jeton du serveur MCP. `.claude/settings.json` est déjà fourni par le modèle (connecteurs Notion et Obsidian de claude.ai coupés) ; ne le retirer que pour un dépôt qui en a besoin (`ecosys-notion`).
6. Telegram : rien à faire si `depots_sous = ["~"]` dans `~/.config/notif/config.toml`. Vérifier avec `notif etat` dans le dépôt.

Nouvelle machine : installer d'abord les outils du poste, une fois, à partir de leurs dépôts (`setup-telegram/docs/installation.md`, `ecosys-notion/docs/installation.md`). Leur usage par les agents est décrit dans `WORKFLOW.md`, section « Outils du poste ».
