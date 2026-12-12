import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_modele as s

VERIFY_MODELE = """# Vérifier
intro
## Ce projet

- **Lancer** : `<commande>`

## 1. Savoir quoi vérifier
nouveau texte du modèle
"""

VERIFY_PROJET = """# Vérifier
intro ancienne
## Ce projet

- **Lancer** : `make up`
- **Piloter** : Playwright

## 1. Savoir quoi vérifier
ancien texte
"""


CI_PROJET = """jobs:
  verifier:
    steps:
      - run: make test
  regles-intactes:
    steps:
      - run: |
          changes=$(git diff --name-only "$BASE_SHA"...HEAD -- WORKFLOW.md CLAUDE.md .claude/)
"""


class CiRegles(unittest.TestCase):
    def test_ajoute_github_sans_toucher_au_reste(self):
        nouveau, alerte = s.ci_regles_etendues(CI_PROJET)
        self.assertIsNone(alerte)
        self.assertIn("-- WORKFLOW.md CLAUDE.md .claude/ .github/)", nouveau)
        self.assertEqual(nouveau.replace(" .github/)", ")"), CI_PROJET)

    def test_idempotent(self):
        nouveau, _ = s.ci_regles_etendues(CI_PROJET)
        self.assertEqual(s.ci_regles_etendues(nouveau), (None, None))

    def test_ligne_modifiee_dans_le_projet_alerte_sans_rien_changer(self):
        texte = CI_PROJET.replace(".claude/)", ".claude/ docs/)")
        nouveau, alerte = s.ci_regles_etendues(texte)
        self.assertIsNone(nouveau)
        self.assertIn("à la main", alerte)

    def test_ligne_absente_alerte(self):
        nouveau, alerte = s.ci_regles_etendues("jobs: {}\n")
        self.assertIsNone(nouveau)
        self.assertIsNotNone(alerte)

    def test_le_modele_lui_meme_est_deja_a_jour(self):
        ci = (Path(__file__).resolve().parent.parent / s.CI).read_text()
        self.assertIn(s.REGLES_NOUVEAU, ci)


class Verify(unittest.TestCase):
    def test_garde_la_section_du_projet_et_prend_le_reste_du_modele(self):
        r = s.verify_fusionne(VERIFY_MODELE, VERIFY_PROJET)
        self.assertIn("`make up`", r)
        self.assertIn("Playwright", r)
        self.assertIn("nouveau texte du modèle", r)
        self.assertNotIn("ancien texte", r)
        self.assertNotIn("intro ancienne", r)
        self.assertNotIn("<commande>", r)

    def test_sans_fichier_projet_prend_le_modele(self):
        self.assertEqual(s.verify_fusionne(VERIFY_MODELE, None), VERIFY_MODELE)

    def test_idempotent(self):
        une = s.verify_fusionne(VERIFY_MODELE, VERIFY_PROJET)
        self.assertEqual(s.verify_fusionne(VERIFY_MODELE, une), une)

    def test_section_absente_du_projet(self):
        self.assertEqual(s.verify_fusionne(VERIFY_MODELE, "# autre\n"), VERIFY_MODELE)

    def test_sous_titres_restent_dans_la_section(self):
        projet = VERIFY_PROJET.replace("- **Piloter**", "### Détail\n- **Piloter**")
        r = s.verify_fusionne(VERIFY_MODELE, projet)
        self.assertIn("### Détail", r)


class Settings(unittest.TestCase):
    DENY = ("mcp__claude_ai_Notion", "mcp__claude_ai_Obsidian")

    def test_cree_le_fichier(self):
        r = json.loads(s.settings_fusionnes(None, list(self.DENY), set()))
        self.assertEqual(r["permissions"]["deny"], list(self.DENY))

    def test_ne_retire_rien_et_garde_le_reste(self):
        existant = json.dumps(
            {"permissions": {"deny": ["Bash(rm:*)"], "allow": ["x"]}, "env": {"A": "1"}}
        )
        r = json.loads(s.settings_fusionnes(existant, list(self.DENY), set()))
        self.assertEqual(r["permissions"]["deny"], ["Bash(rm:*)", *self.DENY])
        self.assertEqual(r["permissions"]["allow"], ["x"])
        self.assertEqual(r["env"], {"A": "1"})

    def test_rien_a_faire(self):
        existant = json.dumps({"permissions": {"deny": list(self.DENY)}})
        self.assertIsNone(s.settings_fusionnes(existant, list(self.DENY), set()))

    def test_exception(self):
        r = json.loads(
            s.settings_fusionnes(None, list(self.DENY), {"mcp__claude_ai_Notion"})
        )
        self.assertEqual(r["permissions"]["deny"], ["mcp__claude_ai_Obsidian"])

    def test_tout_exclu_sans_fichier(self):
        self.assertIsNone(s.settings_fusionnes(None, ["a"], {"a"}))

    def test_idempotent(self):
        une = s.settings_fusionnes(None, list(self.DENY), set())
        self.assertIsNone(s.settings_fusionnes(une, list(self.DENY), set()))


class Claude(unittest.TestCase):
    MODELE = """# P
## Ce que l'agent ne voit pas dans le code

- Machines : vscan-dev et vscan-prod.
- Secrets : <noms>.
- Outils : notif.

## Revue
- Pas une puce de la section.
"""

    def test_lignes_manquantes_sans_gabarit(self):
        projet = "texte\n- Outils : notif.\n"
        self.assertEqual(
            s.lignes_claude_manquantes(self.MODELE, projet),
            ["- Machines : vscan-dev et vscan-prod."],
        )


if __name__ == "__main__":
    unittest.main()
