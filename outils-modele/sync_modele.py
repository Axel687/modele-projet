#!/usr/bin/env python3
"""Recopier les fichiers maîtres du modèle dans les projets, une PR par projet.

Usage :
    python3 outils-modele/sync_modele.py ~/vinted-scan ~/internship ...           # à blanc
    python3 outils-modele/sync_modele.py --diff ~/vinted-scan                     # à blanc, diff complet
    python3 outils-modele/sync_modele.py --appliquer ~/vinted-scan ...            # branche, commit, PR

Le script part toujours de `origin/main` (modèle et projets), dans un worktree
temporaire : il ne touche jamais au dossier de travail d'un projet.

Ce qu'il fait dans chaque projet :
- copie tels quels les fichiers de FICHIERS_MAITRES ;
- copie le skill `verify` en gardant la section « Ce projet » du projet ;
- supprime ce qui est dans SUPPRIMES (un dossier n'est supprimé que s'il ne
  contient rien d'autre qu'un `.gitkeep`, sauf les skills retirés du modèle) ;
- ajoute à `.claude/settings.json` les règles `deny` du modèle, sans rien retirer,
  sauf celles d'EXCEPTIONS_DENY pour ce projet ;
- ajoute `.github/` aux fichiers surveillés par le job `regles-intactes` de
  `.github/workflows/ci.yml`, sans toucher au reste de la CI du projet ;
- ne modifie jamais `CLAUDE.md` : il affiche les lignes du modèle qui y manquent.

Il signale chaque fichier maître que le projet a modifié sur place (contenu
différent de toutes les versions passées du modèle) : ces écarts sont perdus
au merge, sauf s'ils remontent d'abord dans le modèle.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MODELE = Path(__file__).resolve().parent.parent
REF = "origin/main"

FICHIERS_MAITRES = [
    "WORKFLOW.md",
    ".claude/skills/relecture/SKILL.md",
    ".claude/skills/propositions/SKILL.md",
    ".claude/skills/prototyper/SKILL.md",
    "docs/contrats/_modele.md",
]
VERIFY = ".claude/skills/verify/SKILL.md"
SECTION_PROJET = "## Ce projet"
SKILLS_RETIRES = [".claude/skills/carte-architecture"]
DOSSIERS_VIDES_RETIRES = ["docs/architecture"]
SETTINGS = ".claude/settings.json"
CLAUDE_SECTION = "## Ce que l'agent ne voit pas dans le code"
CI = ".github/workflows/ci.yml"
REGLES_ANCIEN = "-- WORKFLOW.md CLAUDE.md .claude/)"
REGLES_NOUVEAU = "-- WORKFLOW.md CLAUDE.md .claude/ .github/)"

# Règles deny du modèle que certains projets ne doivent pas recevoir.
# Clé : nom du dépôt GitHub (sans le propriétaire).
EXCEPTIONS_DENY: dict[str, set[str]] = {
    # ecosys-notion crée les vues Notion avec le connecteur claude.ai.
    "ecosys-notion": {"mcp__claude_ai_Notion"},
}


class Erreur(Exception):
    pass


def git(depot: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(
        ["git", "-C", str(depot), *args], capture_output=True, text=True, check=False
    )
    if check and r.returncode != 0:
        raise Erreur(f"git {' '.join(args)} ({depot}) : {r.stderr.strip()}")
    return r.stdout


def lire_modele(chemin: str, ref: str = REF) -> str:
    return git(MODELE, "show", f"{ref}:{chemin}")


def versions_passees(chemin: str) -> set[str]:
    """Tous les contenus que le fichier a eus dans l'historique du modèle."""
    commits = git(MODELE, "log", "--format=%H", REF, "--", chemin).split()
    contenus = set()
    for c in commits:
        r = subprocess.run(
            ["git", "-C", str(MODELE), "show", f"{c}:{chemin}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode == 0:
            contenus.add(r.stdout)
    return contenus


# --- Fonctions pures (testées dans outils-modele/test_sync_modele.py) ---


def decouper_section(texte: str, titre: str) -> tuple[str, str, str]:
    """(avant, section, après) ; la section va du titre au titre de même niveau suivant."""
    niveau = len(titre) - len(titre.lstrip("#"))
    lignes = texte.splitlines(keepends=True)
    debut = next((i for i, l in enumerate(lignes) if l.rstrip("\n") == titre), None)
    if debut is None:
        return texte, "", ""
    motif = re.compile(rf"^#{{1,{niveau}}} ")
    fin = next(
        (i for i in range(debut + 1, len(lignes)) if motif.match(lignes[i])),
        len(lignes),
    )
    return "".join(lignes[:debut]), "".join(lignes[debut:fin]), "".join(lignes[fin:])


def verify_fusionne(modele: str, projet: str | None) -> str:
    """Le skill verify du modèle, avec la section « Ce projet » du projet."""
    if projet is None:
        return modele
    _, section_projet, _ = decouper_section(projet, SECTION_PROJET)
    if not section_projet:
        return modele
    avant, _, apres = decouper_section(modele, SECTION_PROJET)
    return avant + section_projet + apres


def verify_sans_section(texte: str) -> str:
    avant, _, apres = decouper_section(texte, SECTION_PROJET)
    return avant + apres


def settings_fusionnes(
    existant: str | None, deny_modele: list[str], exclus: set[str]
) -> str | None:
    """Ajoute les deny du modèle (moins `exclus`) sans rien retirer. None si rien ne change."""
    donnees = json.loads(existant) if existant else {}
    perms = donnees.setdefault("permissions", {})
    deny = perms.setdefault("deny", [])
    ajout = [r for r in deny_modele if r not in deny and r not in exclus]
    if not ajout and existant is not None:
        return None
    if not ajout and not deny:
        return None
    deny.extend(ajout)
    return json.dumps(donnees, indent=2, ensure_ascii=False) + "\n"


def lignes_claude_manquantes(modele: str, projet: str) -> list[str]:
    """Puces de « Ce que l'agent ne voit pas » du modèle, sans gabarit, absentes du projet."""
    _, section, _ = decouper_section(modele, CLAUDE_SECTION)
    puces = [l for l in section.splitlines() if l.startswith("- ")]
    return [l for l in puces if not re.search(r"<[^>]+>", l) and l not in projet]


def ci_regles_etendues(texte: str) -> tuple[str | None, str | None]:
    """Ajoute `.github/` aux fichiers surveillés par `regles-intactes`.

    Rend (nouveau texte ou None si rien ne change, alerte ou None).
    """
    if REGLES_NOUVEAU in texte:
        return None, None
    if texte.count(REGLES_ANCIEN) != 1:
        return None, (
            f"{CI} : ligne de `regles-intactes` introuvable ou modifiée ; "
            "ajouter `.github/` à la main"
        )
    return texte.replace(REGLES_ANCIEN, REGLES_NOUVEAU), None


# --- Traitement d'un projet ---


def nom_depot(depot: Path) -> str:
    url = git(depot, "remote", "get-url", "origin").strip()
    return re.sub(r"\.git$", "", url.rstrip("/")).split("/")[-1]


def version_modele() -> str:
    m = re.search(r"v(\d+\.\d+)", lire_modele("WORKFLOW.md").splitlines()[0])
    if not m:
        raise Erreur(
            "version introuvable sur la première ligne de WORKFLOW.md du modèle"
        )
    return m.group(1)


def preparer(arbre: Path, nom: str) -> list[str]:
    """Applique le modèle dans `arbre`. Rend les avertissements."""
    alertes = []

    for chemin in FICHIERS_MAITRES:
        cible = arbre / chemin
        if cible.exists() and cible.read_text() not in versions_passees(chemin):
            alertes.append(
                f"{chemin} : modifié sur place dans le projet (écart perdu au merge)"
            )
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(lire_modele(chemin))

    cible = arbre / VERIFY
    projet = cible.read_text() if cible.exists() else None
    if projet is not None:
        connus = {verify_sans_section(v) for v in versions_passees(VERIFY)}
        if verify_sans_section(projet) not in connus:
            alertes.append(
                f"{VERIFY} : modifié sur place hors « Ce projet » (écart perdu au merge)"
            )
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(verify_fusionne(lire_modele(VERIFY), projet))

    for chemin in SKILLS_RETIRES:
        if (arbre / chemin).exists():
            shutil.rmtree(arbre / chemin)
    for chemin in DOSSIERS_VIDES_RETIRES:
        d = arbre / chemin
        if d.is_dir():
            reste = [p.name for p in d.iterdir() if p.name != ".gitkeep"]
            if reste:
                alertes.append(
                    f"{chemin} : gardé, il contient {', '.join(sorted(reste))}"
                )
            else:
                shutil.rmtree(d)

    cible = arbre / CI
    if cible.exists():
        nouveau_ci, alerte = ci_regles_etendues(cible.read_text())
        if alerte:
            alertes.append(alerte)
        if nouveau_ci is not None:
            cible.write_text(nouveau_ci)
    else:
        alertes.append(f"{CI} : absent ; `regles-intactes` n'existe pas dans ce projet")

    deny_modele = (
        json.loads(lire_modele(SETTINGS)).get("permissions", {}).get("deny", [])
    )
    cible = arbre / SETTINGS
    existant = cible.read_text() if cible.exists() else None
    nouveau = settings_fusionnes(existant, deny_modele, EXCEPTIONS_DENY.get(nom, set()))
    if nouveau is not None:
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(nouveau)

    return alertes


def corps_pr(version: str, alertes: list[str], manquantes: list[str], stat: str) -> str:
    l = [
        (
            f"Mise à jour vers le modèle v{version} (`Axel687/modele-projet`, `{REF}`), "
            "faite par `outils-modele/sync_modele.py`."
        ),
        "",
        "## Fichiers",
        "",
        "```",
        stat.rstrip(),
        "```",
        "",
        (
            "Les fichiers maîtres sont copiés tels quels. `verify` garde sa section « Ce projet ». "
            "`.claude/settings.json` reçoit les règles `deny` du modèle, sans rien perdre. "
            "Dans `.github/workflows/ci.yml`, seul le job `regles-intactes` peut changer : il surveille aussi `.github/` (voir le diff)."
        ),
        "",
        "## Écarts au modèle",
        "",
    ]
    l += [f"- {a}" for a in alertes] or [
        "Aucun : aucun fichier maître n'avait été modifié sur place."
    ]
    l += [
        "",
        "## À ajouter par Axel dans `CLAUDE.md` (« Ce que l'agent ne voit pas »)",
        "",
    ]
    l += manquantes or ["Rien : les lignes du modèle y sont déjà."]
    l += [
        "",
        "## Merge",
        "",
        (
            "La PR modifie `WORKFLOW.md`, `.claude/` et `.github/` : `regles-intactes` échoue, c'est voulu. "
            "Merge avec le droit de contournement."
        ),
        "",
        "🤖 Generated with [Claude Code](https://claude.com/claude-code)",
    ]
    return "\n".join(l) + "\n"


def traiter(depot: Path, appliquer: bool, diff: bool, version: str) -> None:
    nom = nom_depot(depot)
    branche = f"chore/modele-v{version}"
    print(f"\n=== {nom} ({depot})")
    git(depot, "fetch", "-q", "origin")
    if appliquer and git(depot, "ls-remote", "--heads", "origin", branche).strip():
        raise Erreur(f"la branche {branche} existe déjà sur origin")

    tmp = Path(tempfile.mkdtemp(prefix=f"sync-{nom}-"))
    arbre = tmp / nom
    if appliquer:
        git(depot, "worktree", "add", "-q", "-b", branche, str(arbre), REF)
    else:
        git(depot, "worktree", "add", "-q", "--detach", str(arbre), REF)
    try:
        alertes = preparer(arbre, nom)
        git(arbre, "add", "-A")
        stat = git(arbre, "diff", "--cached", "--stat")
        claude = arbre / "CLAUDE.md"
        manquantes = lignes_claude_manquantes(
            lire_modele("CLAUDE.md"), claude.read_text() if claude.exists() else ""
        )
        if not stat.strip():
            print("Déjà à jour.")
        else:
            print(stat.rstrip())
            if diff:
                print(git(arbre, "diff", "--cached"))
        for a in alertes:
            print(f"  ⚠ {a}")
        if manquantes:
            print("  CLAUDE.md, lignes du modèle absentes (à ajouter par Axel) :")
            for m in manquantes:
                print(f"    {m}")

        if appliquer and stat.strip():
            git(
                arbre,
                "commit",
                "-q",
                "-m",
                f"chore: modèle v{version} (WORKFLOW, skills, settings, CI)\n\n"
                "Recopié depuis Axel687/modele-projet par outils-modele/sync_modele.py.\n\n"
                "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>",
            )
            git(arbre, "push", "-q", "-u", "origin", branche)
            r = subprocess.run(
                [
                    "gh",
                    "pr",
                    "create",
                    "--base",
                    "main",
                    "--head",
                    branche,
                    "--title",
                    f"chore: modèle v{version} (WORKFLOW, skills, settings, CI)",
                    "--body",
                    corps_pr(version, alertes, manquantes, stat),
                ],
                cwd=arbre,
                capture_output=True,
                text=True,
                check=False,
            )
            if r.returncode != 0:
                raise Erreur(f"gh pr create : {r.stderr.strip()}")
            print(f"  PR : {r.stdout.strip()}")
    finally:
        git(depot, "worktree", "remove", "--force", str(arbre), check=False)
        if appliquer:
            git(depot, "branch", "-D", branche, check=False)
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("depots", nargs="+", type=Path)
    p.add_argument(
        "--appliquer",
        action="store_true",
        help="créer la branche, committer, ouvrir la PR",
    )
    p.add_argument("--diff", action="store_true", help="afficher le diff complet")
    a = p.parse_args()

    try:
        url_modele = git(MODELE, "remote", "get-url", "origin").strip()
        if "modele-projet" not in url_modele:
            raise Erreur(
                f"ce script ne tourne que depuis le dépôt modele-projet (ici : {url_modele}) ; "
                "dans un projet créé depuis le modèle, supprimer le dossier outils-modele/"
            )
        git(MODELE, "fetch", "-q", "origin")
        version = version_modele()
    except Erreur as e:
        print(f"sync_modele : {e}", file=sys.stderr)
        return 1
    print(
        f"Modèle v{version} ({REF}){'' if a.appliquer else ' — à blanc, rien n est écrit'}"
    )

    vus, echecs = set(), 0
    for depot in a.depots:
        depot = depot.expanduser().resolve()
        try:
            url = git(depot, "remote", "get-url", "origin").strip()
            if url.rstrip("/").removesuffix(".git") in vus:
                print(f"\n=== {depot} : même dépôt GitHub qu'un précédent, ignoré")
                continue
            vus.add(url.rstrip("/").removesuffix(".git"))
            traiter(depot, a.appliquer, a.diff, version)
        except Erreur as e:
            echecs += 1
            print(f"  ✗ {e}", file=sys.stderr)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
