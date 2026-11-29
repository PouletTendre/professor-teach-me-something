# professor-teach-me-something

Un skill d'agent IA conforme au standard ouvert [Agent Skills](https://agentskills.io/home) qui transforme n'importe quel sujet en un **véritable programme d'apprentissage chapitré**, rédigé progressivement et compilé en **manuel LaTeX / PDF imprimable**.

Conçu pour corriger le défaut classique des cours générés par IA (un long bloc monolithique difficile à relire), ce workflow reproduit la démarche d'un professeur : cadrage, sources primaires, contrat de chapitre, schémas généreux, exercices de rétention durable et prose naturelle.

---

## Workflow en 4 phases

1. **Entretien de cadrage (`grilling`)** : questions structurées par rounds pour fixer l'objectif concret, le niveau de départ, le formalisme et le hors-périmètre (`MISSION.md`).
2. **Sources primaires, Programme & Glossaire** : recherche de références fiables (`RESOURCES.md`), découpage en chapitres progressifs (`syllabus.md`), terminologie unifiée (`GLOSSARY.md`), puis **validation humaine obligatoire** avant toute rédaction.
3. **Production chapitrée** :
   - **3a — Rédaction séquentielle** : chaque chapitre lit les récaps des chapitres précédents pour éviter les répétitions et créer un vrai fil rouge.
   - **3b — Schémas sans plafond** : autant de figures que nécessaire (`diagram-design` en PNG haute définition pour l'impression, ou TikZ natif en repli).
   - **3c — Passe style** : réécriture naturelle (`humanizer` en mode fichier, ou checklist anti-tics IA intégrée) sans altérer le LaTeX ni les mathématiques.
4. **Cohérence globale & Assemblage** : lissage des transitions inter-chapitres, annexes (glossaire, corrigés séparés, ressources) et compilation PDF (`main.pdf` + PDF autonome par chapitre).

---

## Installation (toutes machines & toutes IA)

### Méthode recommandée (CLI universelle)

```bash
npx skills add <votre-compte>/professor-teach-me-something
```

### Installation manuelle (git clone / copie)

| Agent / IDE | Dossier global | Dossier projet (recommandé en équipe) |
|---|---|---|
| **Standard universel** | — | `.agents/skills/professor-teach-me-something/` |
| **Antigravity** | `~/.gemini/config/skills/professor-teach-me-something/` | `.agents/skills/professor-teach-me-something/` |
| **Claude Code** | `~/.claude/skills/professor-teach-me-something/` | `.claude/skills/professor-teach-me-something/` |
| **Codex** | `~/.codex/skills/professor-teach-me-something/` | `.agents/skills/professor-teach-me-something/` |
| **Cursor** | `~/.cursor/skills/professor-teach-me-something/` | `.cursor/skills/professor-teach-me-something/` |

---

## Dépendances optionnelles et replis automatiques

Le skill fonctionne **sans aucune dépendance obligatoire**. S'il détecte des outils supplémentaires sur votre machine, il les exploite automatiquement :

| Capacité | Si présente (mode optimal) | Si absente (repli propre) |
|---|---|---|
| **Compilateur LaTeX** | Détection auto : `lualatex`, `xelatex`, `pdflatex` ou `tectonic` → PDF complet + chapitres autonomes. | Génère tout le projet `.tex` vérifié + `BUILD.md` prêt à importer en 1 clic dans **Overleaf**. |
| **Skill `diagram-design`** | Schémas éditoriaux HTML/SVG exportés en PNG `@3x` transparent (via Playwright) ou SVG. | Schémas dessinés directement en **TikZ / PGFPlots natif** avec la même palette sobre de `preamble.tex`. |
| **Skill `humanizer`** | Passe de réécriture en *File mode* sur chaque chapitre `.tex`. | Procédure autonome en 4 étapes et checklist anti-tics IA intégrées dans `references/voice-sample.md`. |
| **Orchestration** | `run_workflow` (Antigravity) ou sous-agents natifs (Claude Code, Codex, Cursor). | Exécution séquentielle dans le contexte principal en s'appuyant sur `recaps/`. |

### Installer les bonus recommandés (facultatif)

- **LaTeX léger (tout OS)** : [Tectonic](https://tectonic-typesetting.github.io/), TeX Live (macOS/Linux) ou MiKTeX (Windows).
- **Playwright (pour l'export PNG `@3x` de `diagram-design`)** :
  ```bash
  pip install playwright
  python -m playwright install chromium
  ```

---

## Utilisation

Invoquez simplement le skill dans votre agent avec le thème souhaité :

```text
/professor-teach-me-something Je veux comprendre les bases de données relationnelles et l'indexation B-Tree en profondeur.
```

---

## Crédits et inspirations

- Approche d'entretien par rounds et pédagogie (*Mission*, *Resources*, *Glossary*, *Fluency vs Storage Strength*) inspirées des skills [`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) et [`teach`](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md) de Matt Pocock.
- Schémas éditoriaux via `diagram-design` et réécriture naturelle via `humanizer`.

Licence : [MIT](LICENSE).
