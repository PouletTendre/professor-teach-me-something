"""Black-box CLI tests for skills/professor-write-it/scripts/course_cli.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WRITE_SKILL_DIR = REPO_ROOT / "skills" / "professor-write-it"
PREAMBLE_TEMPLATE = WRITE_SKILL_DIR / "resources" / "preamble.tex"
STANDALONE_TEMPLATE = WRITE_SKILL_DIR / "resources" / "chapter-standalone.tex"
CLI_PATH = WRITE_SKILL_DIR / "scripts" / "course_cli.py"

DETECTED_LATEX_ENGINE = next(
    (eng for eng in ("lualatex", "xelatex", "pdflatex", "tectonic") if shutil.which(eng)),
    None,
)


def run_cli(args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    """Execute course_cli.py as a black-box subprocess."""
    cmd = [sys.executable, str(CLI_PATH), *args]
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )


def write_course_fixture(
    course_dir: Path,
    *,
    language: str = "fr",
    build_standalone: bool = True,
    with_synthesis: bool = True,
) -> dict[str, object]:
    """Create a realistic course directory fixture ready for init/assemble/compile."""
    course_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {
        "title": "Introduction aux graphes et parcours" if language == "fr" else "Graphs and Traversals",
        "goal": (
            "Modéliser un problème par un graphe et choisir le parcours adapté."
            if language == "fr"
            else "Model problems as graphs and select the right traversal."
        ),
        "language": language,
        "chapters": [
            {
                "number": 1,
                "slug": "ch01-fondamentaux",
                "title": "Sommets, arêtes et représentations" if language == "fr" else "Vertices, Edges, and Representations",
            },
            {
                "number": 2,
                "slug": "ch02-parcours",
                "title": "Parcours en largeur et profondeur" if language == "fr" else "Breadth-First and Depth-First Search",
            },
        ],
        "style_pass": True,
        "build_standalone_chapters": build_standalone,
    }
    (course_dir / "course.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    (course_dir / "MISSION.md").write_text(
        "# Mission : Graphes\n\n"
        "## Pourquoi\n"
        "Maîtriser les graphes avec des cas concrets (100% pratique & modélisation).\n\n"
        "## Critères de réussite\n"
        "- Choisir entre liste d'adjacence et matrice d'adjacence.\n"
        "- Implémenter BFS/DFS sans confusion.\n",
        encoding="utf-8",
    )

    (course_dir / "RESOURCES.md").write_text(
        "# Ressources : Graphes\n\n"
        "## Savoir (Sources primaires)\n"
        "- [Livre : _Algorithms_ par Sedgewick & Wayne](https://algs4.cs.princeton.edu/41graph/)\n"
        "  Couvre les représentations de base (100% utile pour `ch01_graph`).\n\n"
        "## Sagesse (Communautés & pratique)\n"
        "- [Forum C# & Algo #42](https://example.org/forum?tag=graphs&sort=top)\n"
        "  Retours terrain sur les pièges d'implémentation.\n",
        encoding="utf-8",
    )

    (course_dir / "GLOSSARY.md").write_text(
        "# Glossaire : Graphes\n\n"
        "Terminologie canonique du cours.\n\n"
        "## Termes\n\n"
        "**Liste d'adjacence** :\n"
        "Tableau associant chaque sommet à la suite de ses voisins (ex. `adj_list[u]`, coût 100% optimal en graphes creux).\n"
        "_À éviter_ : matrice creuse, tableau de liens\n"
        "_Note d'ambiguïté_ : En C++ & Python, on utilise `vector` ou `list`.\n",
        encoding="utf-8",
    )

    chapters_dir = course_dir / "chapters"
    solutions_dir = course_dir / "solutions"
    chapters_dir.mkdir(exist_ok=True)
    solutions_dir.mkdir(exist_ok=True)

    (chapters_dir / "ch01-fondamentaux.tex").write_text(
        r"""\chapter{Sommets, arêtes et représentations}\label{chap:ch01}

\begin{pretest}[Avant de commencer]
Combien de mémoire demande une matrice d'adjacence pour $10\,000$ sommets ?
\writezone[3]
\end{pretest}

\begin{intuition}
Un réseau de métro est un graphe : des stations et des liaisons.
\end{intuition}

\section{Définition et représentations}\label{sec:ch01-def}

\begin{definition}[Graphe orienté]
Un graphe $G = (V, E)$ associe un ensemble de sommets $V$ à des arcs $E$.
\end{definition}

\begin{exemple}[Degré d'un sommet]
Si $A$ est relié à $B$ et $C$, son degré vaut $2$.
\end{exemple}

\begin{exempleatrous}[Compléter la matrice]
Pour $3$ sommets et l'arête $(1,2)$, la case $(1,2)$ vaut \blankline[1.5cm] et $(1,3)$ vaut \blankline[1.5cm].
\end{exempleatrous}

\begin{cascontrastif}[Matrice vs Liste]
\contrastpair{Cas favorable : graphe creux}{Liste d'adjacence : $O(|V|+|E|)$ opérations.}{Piège : matrice creuse}{Matrice d'adjacence : $10^{10}$ entrées inutiles pour $10^5$ sommets.}
\end{cascontrastif}

\begin{stopexplique}
Pourquoi la liste d'adjacence accélère-t-elle l'itération sur les voisins ?
\end{stopexplique}

\begin{attention}
Ne confondez pas graphe simple et multigraphe.
\end{attention}

\begin{aretenir}
Choisir la liste d'adjacence pour les graphes creux.
\end{aretenir}

\begin{fichememo}
Complexité mémoire : $O(|V| + |E|)$ pour la liste d'adjacence.
\end{fichememo}

\begin{exercice}[Analyse de structure]\label{ex:ch01-01}
Soit le réseau défini en section~\ref{sec:ch01-def}. Donnez le degré de chaque sommet.

\metacogcheck
\end{exercice}
""",
        encoding="utf-8",
    )

    (chapters_dir / "ch02-parcours.tex").write_text(
        r"""\chapter{Parcours en largeur et profondeur}\label{chap:ch02}

\begin{reactivation}
Sans relire le chapitre~\ref{chap:ch01}, rappelez la complexité mémoire d'une liste d'adjacence.
\end{reactivation}

\section{Principe du parcours BFS}\label{sec:ch02-bfs}

\begin{definition}[File FIFO]
Le parcours en largeur explore les sommets couche par couche à l'aide d'une file.
\end{definition}

\begin{exercice}[Exploration sur un exemple]\label{ex:ch02-01}
Appliquez le parcours sur le graphe du chapitre~\ref{chap:ch01} (exercice~\ref{ex:ch01-01}).

\metacogcheck
\end{exercice}
""",
        encoding="utf-8",
    )

    (solutions_dir / "ch01-fondamentaux-sol.tex").write_text(
        r"\textbf{Exercice~\ref{ex:ch01-01}.} Compter le nombre d'arêtes incidentes à chaque sommet." + "\n",
        encoding="utf-8",
    )
    (solutions_dir / "ch02-parcours-sol.tex").write_text(
        r"\textbf{Exercice~\ref{ex:ch02-01}.} Initialiser la file avec le sommet de départ puis marquer les voisins." + "\n",
        encoding="utf-8",
    )

    if with_synthesis:
        (course_dir / "appendix-synthesis.tex").write_text(
            r"""\chapter*{Annexe de synthèse entrelacée}
\addcontentsline{toc}{chapter}{Annexe de synthèse entrelacée}

\begin{exercice}[Problème transversal]
Choisir une représentation et trouver un plus court chemin en nombre d'arêtes.

\metacogcheck
\end{exercice}
""",
            encoding="utf-8",
        )
        (solutions_dir / "synthesis-sol.tex").write_text(
            r"\textbf{Problème transversal.} Utiliser une liste d'adjacence et un parcours en largeur." + "\n",
            encoding="utf-8",
        )

    return manifest


class TestPreambleAndTemplates(unittest.TestCase):
    """Verify required LaTeX template files exist in skills/professor-write-it/resources."""

    def test_templates_and_cli_exist(self) -> None:
        self.assertTrue(PREAMBLE_TEMPLATE.is_file(), f"Missing {PREAMBLE_TEMPLATE}")
        self.assertTrue(STANDALONE_TEMPLATE.is_file(), f"Missing {STANDALONE_TEMPLATE}")
        self.assertTrue(CLI_PATH.is_file(), f"Missing {CLI_PATH}")


class TestCourseCliInit(unittest.TestCase):
    """Black-box tests for `course_cli.py init`."""

    def test_init_french_creates_structure_and_localized_preamble(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-fr"
            write_course_fixture(course_dir, language="fr")

            proc = run_cli(["init", str(course_dir), "--engine", "none", "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")

            payload = json.loads(proc.stdout)
            self.assertEqual(payload["language"], "fr")
            self.assertEqual(payload["latex_engine"], "none")
            self.assertIsInstance(payload["playwright_available"], bool)

            for rel in ("chapters", "solutions", "recaps", "figures/src", "figures/specs"):
                self.assertTrue((course_dir / rel).is_dir(), f"Missing dir {rel}")

            dot_dd = course_dir / ".diagram-design"
            self.assertTrue(dot_dd.is_file())
            self.assertEqual(dot_dd.read_text(encoding="utf-8").strip(), "profile: default")

            self.assertTrue((course_dir / "chapters" / "chapter-standalone.tex").is_file())

            preamble = (course_dir / "preamble.tex").read_text(encoding="utf-8")
            self.assertIn(r"\usepackage{iftex}", preamble)
            self.assertIn(r"\usepackage[french]{babel}", preamble)
            for color in (
                "InkColor",
                "SlateColor",
                "AccentColor",
                "LinkColor",
                "PaperTint",
                "AccentTint",
                "LinkTint",
                "RuleColor",
            ):
                self.assertIn(color, preamble)
            for env_or_macro in (
                "intuition",
                "definition",
                "exemple",
                "attention",
                "aretenir",
                "exercice",
                "fichememo",
                "reactivation",
                "pretest",
                r"\writezone",
                "exempleatrous",
                r"\blankline",
                "cascontrastif",
                "stopexplique",
                r"\metacogcheck",
            ):
                self.assertIn(env_or_macro, preamble)

            for fr_label in (
                "Définition",
                "À retenir",
                "Fiche mémo",
                "Rappel de réactivation",
                "Pré-test",
                "Exemple à compléter",
                "Cas contrastif",
                "Stop",
                "Su",
                "Hésité",
                "À revoir",
            ):
                self.assertIn(fr_label, preamble)

    def test_init_english_localizes_babel_and_titles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-en"
            write_course_fixture(course_dir, language="en")

            proc = run_cli(["init", str(course_dir), "--engine", "none", "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")

            payload = json.loads(proc.stdout)
            self.assertEqual(payload["language"], "en")

            preamble = (course_dir / "preamble.tex").read_text(encoding="utf-8")
            self.assertIn(r"\usepackage[english]{babel}", preamble)
            for en_label in (
                "Definition",
                "Example",
                "Key Takeaway",
                "Quick Reference",
                "Reactivation Recall",
                "Pre-test",
                "Faded Example",
                "Contrastive Case",
                "Stop",
                "Exercise",
                "Got it",
                "Hesitated",
                "Review",
            ):
                self.assertIn(en_label, preamble)

    def test_init_auto_detects_none_when_no_latex_on_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-no-tex"
            write_course_fixture(course_dir, language="fr")
            empty_bin = Path(tmp) / "empty-bin"
            empty_bin.mkdir()
            env = dict(os.environ)
            env["PATH"] = str(empty_bin)

            proc = run_cli(["init", str(course_dir), "--engine", "auto", "--json"], env=env)
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["latex_engine"], "none")

    def test_init_rejects_invalid_language(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-bad"
            write_course_fixture(course_dir, language="es")

            proc = run_cli(["init", str(course_dir), "--engine", "none", "--json"])
            self.assertNotEqual(proc.returncode, 0)
            combined = f"{proc.stdout}\n{proc.stderr}".lower()
            self.assertIn("language", combined)


class TestCourseCliAssemble(unittest.TestCase):
    """Black-box tests for `course_cli.py assemble`."""

    def test_assemble_generates_main_appendices_grid_and_standalones(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-assemble"
            write_course_fixture(course_dir, language="fr", build_standalone=True, with_synthesis=True)

            init_proc = run_cli(["init", str(course_dir), "--engine", "none", "--json"])
            self.assertEqual(init_proc.returncode, 0, init_proc.stderr)

            proc = run_cli(["assemble", str(course_dir), "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")

            main_tex = (course_dir / "main.tex").read_text(encoding="utf-8")
            self.assertIn(r"\input{preamble.tex}", main_tex)
            self.assertIn("Introduction aux graphes et parcours", main_tex)
            self.assertIn(r"\tableofcontents", main_tex)
            self.assertIn(r"\include{chapters/ch01-fondamentaux}", main_tex)
            self.assertIn(r"\include{chapters/ch02-parcours}", main_tex)
            self.assertIn("appendix-synthesis", main_tex)
            self.assertIn("appendix-glossary", main_tex)
            self.assertIn("appendix-solutions", main_tex)
            self.assertIn("appendix-resources", main_tex)

            # Spaced repetition grid covering all chapters
            for marker in ("J+1", "J+3", "J+7", "J+21", "Sommets", "Parcours en largeur"):
                self.assertIn(marker, main_tex)

            glossary_tex = (course_dir / "appendix-glossary.tex").read_text(encoding="utf-8")
            self.assertIn("Liste d'adjacence", glossary_tex)
            # Special characters escaped safely
            self.assertIn(r"100\%", glossary_tex)
            self.assertIn(r"C++ \& Python", glossary_tex)
            self.assertIn(r"adj\_list[u]", glossary_tex)

            resources_tex = (course_dir / "appendix-resources.tex").read_text(encoding="utf-8")
            self.assertIn("Sedgewick", resources_tex)
            self.assertIn(r"\&", resources_tex)
            self.assertIn(r"\#42", resources_tex)
            self.assertIn(r"ch01\_graph", resources_tex)

            solutions_tex = (course_dir / "appendix-solutions.tex").read_text(encoding="utf-8")
            self.assertIn("solutions/ch01-fondamentaux-sol.tex", solutions_tex)
            self.assertIn("solutions/ch02-parcours-sol.tex", solutions_tex)
            self.assertIn("solutions/synthesis-sol.tex", solutions_tex)

            sa1 = course_dir / "chapters" / "ch01-fondamentaux-standalone.tex"
            sa2 = course_dir / "chapters" / "ch02-parcours-standalone.tex"
            self.assertTrue(sa1.is_file())
            self.assertTrue(sa2.is_file())
            self.assertIn(r"\input{ch01-fondamentaux.tex}", sa1.read_text(encoding="utf-8"))
            self.assertIn(r"\input{ch02-parcours.tex}", sa2.read_text(encoding="utf-8"))
            self.assertIn(r"\setcounter{chapter}{1}", sa2.read_text(encoding="utf-8"))

    def test_assemble_skips_standalones_when_disabled_and_uses_english_grid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-en-no-sa"
            write_course_fixture(course_dir, language="en", build_standalone=False, with_synthesis=False)

            self.assertEqual(run_cli(["init", str(course_dir), "--engine", "none"]).returncode, 0)
            proc = run_cli(["assemble", str(course_dir), "--json"])
            self.assertEqual(proc.returncode, 0, proc.stderr)

            main_tex = (course_dir / "main.tex").read_text(encoding="utf-8")
            for marker in ("D+1", "D+3", "D+7", "D+21", "Spaced Repetition Grid"):
                self.assertIn(marker, main_tex)
            self.assertNotIn("appendix-synthesis", main_tex)

            self.assertFalse((course_dir / "chapters" / "ch01-fondamentaux-standalone.tex").exists())
            self.assertFalse((course_dir / "chapters" / "ch02-parcours-standalone.tex").exists())


class TestCourseCliCompile(unittest.TestCase):
    """Black-box tests for `course_cli.py compile`."""

    def test_compile_engine_none_generates_build_md_and_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-none"
            write_course_fixture(course_dir, language="fr")
            self.assertEqual(run_cli(["init", str(course_dir), "--engine", "none"]).returncode, 0)
            self.assertEqual(run_cli(["assemble", str(course_dir)]).returncode, 0)

            proc = run_cli(["compile", str(course_dir), "--engine", "none", "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")

            payload = json.loads(proc.stdout)
            self.assertEqual(payload["engine_used"], "none")
            self.assertFalse((course_dir / "main.pdf").exists())

            build_md = course_dir / "BUILD.md"
            self.assertTrue(build_md.is_file())
            build_text = build_md.read_text(encoding="utf-8")
            for expected in ("Overleaf", "main.tex", "lualatex", "pdflatex", "tectonic", ".zip"):
                self.assertIn(expected, build_text)

    @unittest.skipIf(DETECTED_LATEX_ENGINE is None, "No local LaTeX engine installed on PATH")
    def test_compile_real_latex_french_and_english_produce_pdfs(self) -> None:
        for lang in ("fr", "en"):
            with self.subTest(language=lang), tempfile.TemporaryDirectory() as tmp:
                course_dir = Path(tmp) / f"course-real-{lang}"
                write_course_fixture(course_dir, language=lang, build_standalone=True, with_synthesis=True)

                init_proc = run_cli(["init", str(course_dir), "--engine", "auto", "--json"])
                self.assertEqual(init_proc.returncode, 0, init_proc.stderr)
                init_payload = json.loads(init_proc.stdout)
                detected_engine = init_payload["latex_engine"]
                self.assertIn(detected_engine, ("lualatex", "xelatex", "pdflatex", "tectonic"))

                asm_proc = run_cli(["assemble", str(course_dir), "--json"])
                self.assertEqual(asm_proc.returncode, 0, asm_proc.stderr)

                comp_proc = run_cli(["compile", str(course_dir), "--engine", "auto", "--timeout", "90", "--json"])
                self.assertEqual(
                    comp_proc.returncode,
                    0,
                    f"[{lang}] compile failed.\nstdout:\n{comp_proc.stdout}\nstderr:\n{comp_proc.stderr}",
                )

                payload = json.loads(comp_proc.stdout)
                self.assertEqual(payload["engine_used"], detected_engine)
                self.assertEqual(payload["errors"], [])
                self.assertEqual(payload["undefined_references"], [])
                self.assertEqual(payload["missing_images"], [])
                self.assertEqual(payload["warnings"], [])

                main_pdf = course_dir / "main.pdf"
                self.assertTrue(main_pdf.is_file() and main_pdf.stat().st_size > 1000)

                sa1_pdf = course_dir / "chapters" / "ch01-fondamentaux-standalone.pdf"
                sa2_pdf = course_dir / "chapters" / "ch02-parcours-standalone.pdf"
                self.assertTrue(sa1_pdf.is_file() and sa1_pdf.stat().st_size > 1000)
                self.assertTrue(sa2_pdf.is_file() and sa2_pdf.stat().st_size > 1000)

    @unittest.skipIf(DETECTED_LATEX_ENGINE is None, "No local LaTeX engine installed on PATH")
    def test_compile_reports_structured_failure_on_broken_tex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-broken"
            write_course_fixture(course_dir, language="fr", build_standalone=False, with_synthesis=False)
            self.assertEqual(run_cli(["init", str(course_dir), "--engine", "auto"]).returncode, 0)

            # Inject an undefined control sequence and undefined reference
            ch1 = course_dir / "chapters" / "ch01-fondamentaux.tex"
            ch1.write_text(
                r"\chapter{Cassé}\label{chap:ch01}" + "\n"
                r"Référence manquante : \ref{sec:inexistante}." + "\n"
                r"\commandeTotalementInexistanteXYZ" + "\n",
                encoding="utf-8",
            )
            self.assertEqual(run_cli(["assemble", str(course_dir)]).returncode, 0)

            comp_proc = run_cli(["compile", str(course_dir), "--engine", "auto", "--timeout", "60", "--json"])
            self.assertNotEqual(comp_proc.returncode, 0)
            payload = json.loads(comp_proc.stdout)
            self.assertTrue(
                payload["errors"] or payload["undefined_references"],
                f"Expected structured errors in report: {payload}",
            )


if __name__ == "__main__":
    unittest.main()
