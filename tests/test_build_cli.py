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

\begin{synthese}[Problème transversal]\label{syn:01}
Choisir une représentation et trouver un plus court chemin en nombre d'arêtes.

\metacogcheck
\end{synthese}

\begin{synthese}[Optimisation de parcours]\label{syn:02}
Comparer l'exploration en largeur et en profondeur sur un graphe orienté.

\metacogcheck
\end{synthese}
""",
            encoding="utf-8",
        )
        (solutions_dir / "synthesis-sol.tex").write_text(
            r"\textbf{Problème~\ref{syn:01}.} Utiliser une liste d'adjacence et un parcours en largeur." + "\n\n"
            r"\textbf{Problème~\ref{syn:02}.} Adapter le choix selon la profondeur attendue." + "\n",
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
                "synthese",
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
                "Problème de synthèse",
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
                "Synthesis Problem",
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

    def test_assemble_respects_no_standalone_and_standalone_cli_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-override-no"
            write_course_fixture(course_dir, language="fr", build_standalone=True)
            self.assertEqual(run_cli(["init", str(course_dir), "--engine", "none"]).returncode, 0)

            proc_no = run_cli(["assemble", str(course_dir), "--no-standalone", "--json"])
            self.assertEqual(proc_no.returncode, 0, proc_no.stderr)
            self.assertEqual(json.loads(proc_no.stdout)["standalone_files"], [])
            self.assertFalse((course_dir / "chapters" / "ch01-fondamentaux-standalone.tex").exists())

            comp_none = run_cli(["compile", str(course_dir), "--engine", "none", "--no-standalone", "--json"])
            self.assertEqual(comp_none.returncode, 0, comp_none.stderr)
            self.assertNotIn("-standalone.tex", (course_dir / "BUILD.md").read_text(encoding="utf-8"))

            if DETECTED_LATEX_ENGINE is not None:
                comp_real = run_cli(["compile", str(course_dir), "--engine", "auto", "--no-standalone", "--json"])
                self.assertEqual(comp_real.returncode, 0, comp_real.stderr)
                self.assertEqual(json.loads(comp_real.stdout)["standalone_pdfs"], [])
                self.assertFalse((course_dir / "chapters" / "ch01-fondamentaux-standalone.pdf").exists())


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

    def test_compile_fails_when_main_tex_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-unassembled"
            write_course_fixture(course_dir, language="fr")
            self.assertEqual(run_cli(["init", str(course_dir), "--engine", "none"]).returncode, 0)

            for engine_arg in ("none", "auto"):
                with self.subTest(engine=engine_arg):
                    proc = run_cli(["compile", str(course_dir), "--engine", engine_arg, "--json"])
                    self.assertNotEqual(proc.returncode, 0)
                    payload = json.loads(proc.stdout)
                    self.assertEqual(payload["status"], "error")
                    self.assertTrue(payload["errors"], f"Expected structured error for missing main.tex: {payload}")
                    self.assertIn("main.tex", payload["errors"][0]["message"])
            self.assertFalse((course_dir / "BUILD.md").exists())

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

                # Synthesis problems must NOT carry the last chapter's number (2.1 / 2.2)
                syn_aux_path = course_dir / "appendix-synthesis.aux"
                if syn_aux_path.is_file():
                    aux_text = syn_aux_path.read_text(encoding="utf-8", errors="replace")
                    self.assertIn(r"\newlabel{syn:01}{{S1}", aux_text)
                    self.assertIn(r"\newlabel{syn:02}{{S2}", aux_text)
                    self.assertNotIn(r"\newlabel{syn:01}{{2.", aux_text)
                    self.assertNotIn(r"\newlabel{syn:02}{{2.", aux_text)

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


def write_valid_verify_fixture(course_dir: Path) -> None:
    """Create a clean, consistent course directory with zero structural or glossary anomalies."""
    write_course_fixture(course_dir, language="fr", build_standalone=True, with_synthesis=True)
    # Replace ch01 prose that intentionally used 'matrice creuse' inside cascontrastif in the build fixture
    ch1 = course_dir / "chapters" / "ch01-fondamentaux.tex"
    ch1.write_text(
        ch1.read_text(encoding="utf-8").replace("Piège : matrice creuse", "Piège : table pleine inutile"),
        encoding="utf-8",
    )
    figures_dir = course_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    (figures_dir / "ch01-fig01.png").write_bytes(b"\x89PNG\r\n\x1a\nFAKEPNGDATA")
    ch1.write_text(
        ch1.read_text(encoding="utf-8")
        + "\n"
        + r"""\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.9\linewidth]{figures/ch01-fig01.png}
  \caption{Représentation par liste d'adjacence.}\label{fig:ch01-01}
\end{figure}
Voir la figure~\ref{fig:ch01-01} et l'exercice~\ref{ex:ch01-01}.
""",
        encoding="utf-8",
    )
    assert run_cli(["init", str(course_dir), "--engine", "none"]).returncode == 0
    assert run_cli(["assemble", str(course_dir)]).returncode == 0


class TestCourseCliVerify(unittest.TestCase):
    """Black-box tests for `course_cli.py verify`."""

    def test_verify_valid_course_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-valid"
            write_valid_verify_fixture(course_dir)

            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(payload["command"], "verify")
            self.assertEqual(payload["anomaly_count"], 0)
            self.assertEqual(payload["anomalies"], [])

    def test_verify_ignores_comments_escaped_braces_and_verbatim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-stress"
            write_valid_verify_fixture(course_dir)
            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            ch2.write_text(
                ch2.read_text(encoding="utf-8")
                + "\n"
                + r"""% Commentaire piege : { \begin{inexistant} \end{autre} \ref{sec:fantome} matrice creuse
Texte avec accolades echappees \{ \} et pourcentage 100\% suivi d'accolade {normale}.
Fin de ligne avec double backslash \\% { commentaire apres double backslash
\begin{verbatim}
{ accolade non fermee dans verbatim \begin{rien} \ref{inexistant} matrice creuse
\end{verbatim}
\begin{lstlisting}[language=Python]
d = {"cle": [1, 2}  # \begin{faux} tableau de liens
\end{lstlisting}
Code en ligne : \verb|{ \begin{x}| et \texttt{matrice creuse}.
""",
                encoding="utf-8",
            )

            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["anomalies"], [])

    def test_verify_detects_unbalanced_braces(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-bad-brace"
            write_valid_verify_fixture(course_dir)
            ch1 = course_dir / "chapters" / "ch01-fondamentaux.tex"
            ch1.write_text(
                ch1.read_text(encoding="utf-8") + "\nTexte avec \\textbf{accolade non fermee.\n",
                encoding="utf-8",
            )

            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "error")
            brace_anomalies = [a for a in payload["anomalies"] if "brace" in a["type"]]
            self.assertTrue(brace_anomalies, f"Expected brace anomaly in {payload}")
            self.assertIn("ch01-fondamentaux.tex", brace_anomalies[0]["file"])
            self.assertGreater(brace_anomalies[0]["line"], 0)

        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-extra-close-brace"
            write_valid_verify_fixture(course_dir)
            sol1 = course_dir / "solutions" / "ch01-fondamentaux-sol.tex"
            sol1.write_text(
                sol1.read_text(encoding="utf-8") + "\nAccolade fermante en trop }.\n",
                encoding="utf-8",
            )
            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            brace_anomalies = [a for a in payload["anomalies"] if "brace" in a["type"]]
            self.assertTrue(brace_anomalies, f"Expected brace anomaly in {payload}")
            self.assertIn("ch01-fondamentaux-sol.tex", brace_anomalies[0]["file"])

    def test_verify_detects_unclosed_or_mismatched_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-unclosed-env"
            write_valid_verify_fixture(course_dir)
            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            ch2.write_text(
                ch2.read_text(encoding="utf-8") + "\n\\begin{intuition}\nOubli de fermeture.\n",
                encoding="utf-8",
            )
            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            env_anomalies = [a for a in payload["anomalies"] if "environment" in a["type"]]
            self.assertTrue(env_anomalies, f"Expected environment anomaly in {payload}")
            self.assertIn("ch02-parcours.tex", env_anomalies[0]["file"])
            self.assertIn("intuition", env_anomalies[0]["message"])

        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-mismatched-env"
            write_valid_verify_fixture(course_dir)
            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            ch2.write_text(
                ch2.read_text(encoding="utf-8")
                + "\n\\begin{definition}[Test]\nContenu.\n\\end{exemple}\n",
                encoding="utf-8",
            )
            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            env_anomalies = [a for a in payload["anomalies"] if "environment" in a["type"]]
            self.assertTrue(env_anomalies, f"Expected environment anomaly in {payload}")
            self.assertIn("definition", env_anomalies[0]["message"])
            self.assertIn("exemple", env_anomalies[0]["message"])

    def test_verify_detects_orphan_cross_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-orphan-ref"
            write_valid_verify_fixture(course_dir)
            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            ch2.write_text(
                ch2.read_text(encoding="utf-8")
                + "\n"
                + r"""\begin{equation}\label{eq:ch02-01}
1 + 1 = 2
\end{equation}
Valides : \eqref{eq:ch02-01}, \pageref{chap:ch01}, \autoref{fig:ch01-01}, \cref{chap:ch01,ex:ch01-01}.
Orpheline : voir \Cref{sec:fantome} et \ref{eq:inexistante}.
""",
                encoding="utf-8",
            )

            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            ref_anomalies = [a for a in payload["anomalies"] if "label" in a["type"] or "ref" in a["type"]]
            self.assertEqual(len(ref_anomalies), 2, f"Expected exactly 2 orphan refs, got: {payload}")
            messages = "\n".join(a["message"] for a in ref_anomalies)
            self.assertIn("sec:fantome", messages)
            self.assertIn("eq:inexistante", messages)
            self.assertNotIn("eq:ch02-01", messages)
            self.assertNotIn("fig:ch01-01", messages)

    def test_verify_detects_missing_and_empty_includegraphics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-bad-img"
            write_valid_verify_fixture(course_dir)
            (course_dir / "figures" / "ch01-fig02.svg").write_text("<svg/>", encoding="utf-8")
            (course_dir / "figures" / "empty-diagram.png").write_bytes(b"")

            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            ch2.write_text(
                ch2.read_text(encoding="utf-8")
                + "\n"
                + r"""\includegraphics{figures/ch01-fig02}
\includegraphics[width=0.8\linewidth]{ch01-fig01}
\includegraphics[width=0.8\linewidth]{figures/missing-diagram.png}
\includegraphics{figures/empty-diagram.png}
""",
                encoding="utf-8",
            )

            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            img_anomalies = [a for a in payload["anomalies"] if "image" in a["type"]]
            self.assertEqual(len(img_anomalies), 2, f"Expected 2 image anomalies, got: {payload}")
            messages = "\n".join(a["message"] for a in img_anomalies)
            self.assertIn("missing-diagram.png", messages)
            self.assertIn("empty-diagram.png", messages)
            self.assertNotIn("ch01-fig02", messages)
            self.assertNotIn("ch01-fig01", messages)

    def test_verify_detects_forbidden_glossary_term_in_prose_without_syntax_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-glossary"
            write_valid_verify_fixture(course_dir)
            glossary_path = course_dir / "GLOSSARY.md"
            glossary_path.write_text(
                glossary_path.read_text(encoding="utf-8")
                + "\n**Graphe creux** :\n"
                + "Graphe avec peu d'arêtes.\n"
                + "_Avoid_ : sparse matrix\n",
                encoding="utf-8",
            )
            (course_dir / "figures" / "matrice_creuse_ok.png").write_bytes(b"PNGDATA")

            # First verify only non-prose occurrences do NOT trigger
            ch2 = course_dir / "chapters" / "ch02-parcours.tex"
            base_ch2 = ch2.read_text(encoding="utf-8")
            ch2.write_text(
                base_ch2
                + "\n"
                + r"""% Commentaire : matrice creuse et sparse matrix
\section{Illustration}\label{sec:matrice creuse}
Voir section~\ref{sec:matrice creuse}, code \texttt{matrice creuse} et \texttt{sparse matrix}.
\includegraphics{figures/matrice_creuse_ok.png}
\begin{verbatim}
tableau de liens / sparse matrix
\end{verbatim}
""",
                encoding="utf-8",
            )
            assert run_cli(["assemble", str(course_dir)]).returncode == 0
            clean_proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertEqual(clean_proc.returncode, 0, f"Unexpected failure on non-prose syntax: {clean_proc.stdout}")

            # Now add forbidden terms in actual prose (including bold prose & case variation)
            ch2.write_text(
                ch2.read_text(encoding="utf-8")
                + "\nOn utilise parfois une Matrice creuse ou un \\textbf{tableau de liens} et a sparse matrix.\n",
                encoding="utf-8",
            )
            proc = run_cli(["verify", str(course_dir), "--json"])
            self.assertNotEqual(proc.returncode, 0)
            payload = json.loads(proc.stdout)
            glossary_anomalies = [a for a in payload["anomalies"] if "glossary" in a["type"]]
            self.assertEqual(len(glossary_anomalies), 3, f"Expected 3 glossary anomalies, got: {payload}")
            joined = "\n".join(a["message"].lower() for a in glossary_anomalies)
            self.assertIn("matrice creuse", joined)
            self.assertIn("tableau de liens", joined)
            self.assertIn("sparse matrix", joined)


def create_fake_diagram_skill(
    skill_dir: Path,
    *,
    png_behavior: str = "ok",
    svg_behavior: str = "ok",
) -> None:
    """Create a temporary fake diagram-design skill directory with export_png.py & export_svg.py."""
    scripts_dir = skill_dir / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    log_file = skill_dir / "invocations.log"

    (scripts_dir / "export_png.py").write_text(
        f"""import pathlib, sys
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
scale = sys.argv[3] if len(sys.argv) > 3 else ""
with open({str(log_file)!r}, "a", encoding="utf-8") as fh:
    fh.write(f"PNG|{{src.name}}|{{out.name}}|{{scale}}\\n")
out.parent.mkdir(parents=True, exist_ok=True)
mode = {png_behavior!r}
if mode == "fail":
    sys.stderr.write("simulated png failure\\n")
    raise SystemExit(1)
if mode == "empty":
    out.write_bytes(b"")
else:
    out.write_bytes(b"\\x89PNG\\r\\n\\x1a\\nFAKE_3X_PNG_" + src.stem.encode("utf-8"))
""",
        encoding="utf-8",
    )
    (scripts_dir / "export_svg.py").write_text(
        f"""import pathlib, sys
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
with open({str(log_file)!r}, "a", encoding="utf-8") as fh:
    fh.write(f"SVG|{{src.name}}|{{out.name}}\\n")
out.parent.mkdir(parents=True, exist_ok=True)
mode = {svg_behavior!r}
if mode == "fail":
    sys.stderr.write("simulated svg failure\\n")
    raise SystemExit(2)
if mode == "empty":
    out.write_bytes(b"")
else:
    out.write_text(f"<svg data-src='{{src.stem}}'/>", encoding="utf-8")
""",
        encoding="utf-8",
    )


class TestCourseCliExportDiagrams(unittest.TestCase):
    """Black-box tests for `course_cli.py export-diagrams`."""

    def test_export_diagrams_empty_sources_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            course_dir = Path(tmp) / "course-empty-figs"
            (course_dir / "figures" / "src").mkdir(parents=True)

            proc = run_cli(["export-diagrams", str(course_dir), "--json"])
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(payload["command"], "export-diagrams")
            self.assertEqual(payload["figures"], [])
            self.assertEqual(payload["errors"], [])

    def test_export_diagrams_playwright_on_runs_export_png_at_3x(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            course_dir = root / "course-png"
            src_dir = course_dir / "figures" / "src"
            src_dir.mkdir(parents=True)
            (src_dir / "ch01-fig02.html").write_text("<html><svg/></html>", encoding="utf-8")
            (src_dir / "ch01-fig01.html").write_text("<html><svg/></html>", encoding="utf-8")

            skill_dir = root / "fake-diagram-design"
            create_fake_diagram_skill(skill_dir)

            proc = run_cli(
                [
                    "export-diagrams",
                    str(course_dir),
                    "--diagram-skill-dir",
                    str(skill_dir),
                    "--playwright",
                    "on",
                    "--json",
                ]
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(payload["errors"], [])
            self.assertEqual(len(payload["figures"]), 2)

            # Sorted order & PNG @3x contract
            self.assertEqual(
                [(f["source"], f["output"], f["format"], f["ok"]) for f in payload["figures"]],
                [
                    ("figures/src/ch01-fig01.html", "figures/ch01-fig01.png", "png", True),
                    ("figures/src/ch01-fig02.html", "figures/ch01-fig02.png", "png", True),
                ],
            )
            for item in payload["figures"]:
                self.assertGreater(item["size_bytes"], 0)
                out_file = course_dir / item["output"]
                self.assertTrue(out_file.is_file() and out_file.stat().st_size == item["size_bytes"])

            invocations = (skill_dir / "invocations.log").read_text(encoding="utf-8").splitlines()
            self.assertEqual(
                invocations,
                [
                    "PNG|ch01-fig01.html|ch01-fig01.png|3",
                    "PNG|ch01-fig02.html|ch01-fig02.png|3",
                ],
            )

    def test_export_diagrams_playwright_off_runs_export_svg(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            course_dir = root / "course-svg"
            src_dir = course_dir / "figures" / "src"
            src_dir.mkdir(parents=True)
            (src_dir / "ch02-fig01.html").write_text("<html><svg/></html>", encoding="utf-8")

            skill_dir = root / "fake-diagram-design"
            create_fake_diagram_skill(skill_dir)

            proc = run_cli(
                [
                    "export-diagrams",
                    str(course_dir),
                    "--diagram-skill-dir",
                    str(skill_dir),
                    "--playwright",
                    "off",
                    "--json",
                ]
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(len(payload["figures"]), 1)
            fig = payload["figures"][0]
            self.assertEqual(fig["source"], "figures/src/ch02-fig01.html")
            self.assertEqual(fig["output"], "figures/ch02-fig01.svg")
            self.assertEqual(fig["format"], "svg")
            self.assertTrue(fig["ok"])
            self.assertGreater(fig["size_bytes"], 0)
            self.assertTrue((course_dir / "figures" / "ch02-fig01.svg").is_file())

            invocations = (skill_dir / "invocations.log").read_text(encoding="utf-8").splitlines()
            self.assertEqual(invocations, ["SVG|ch02-fig01.html|ch02-fig01.svg"])

    def test_export_diagrams_fails_on_exporter_error_or_empty_output(self) -> None:
        for behavior in ("fail", "empty"):
            with self.subTest(behavior=behavior), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                course_dir = root / f"course-{behavior}"
                src_dir = course_dir / "figures" / "src"
                src_dir.mkdir(parents=True)
                (src_dir / "ch01-fig01.html").write_text("<html><svg/></html>", encoding="utf-8")

                skill_dir = root / "fake-diagram-design"
                create_fake_diagram_skill(skill_dir, png_behavior=behavior, svg_behavior=behavior)

                proc = run_cli(
                    [
                        "export-diagrams",
                        str(course_dir),
                        "--diagram-skill-dir",
                        str(skill_dir),
                        "--playwright",
                        "on",
                        "--json",
                    ]
                )
                self.assertNotEqual(proc.returncode, 0)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["status"], "error")
                self.assertTrue(payload["errors"])
                self.assertEqual(len(payload["figures"]), 1)
                self.assertFalse(payload["figures"][0]["ok"])
                self.assertEqual(payload["figures"][0]["size_bytes"], 0)

    def test_export_diagrams_fails_when_skill_dir_missing_or_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            course_dir = root / "course-missing-skill"
            src_dir = course_dir / "figures" / "src"
            src_dir.mkdir(parents=True)
            (src_dir / "ch01-fig01.html").write_text("<html><svg/></html>", encoding="utf-8")

            proc_omitted = run_cli(["export-diagrams", str(course_dir), "--playwright", "off", "--json"])
            self.assertNotEqual(proc_omitted.returncode, 0)
            self.assertEqual(json.loads(proc_omitted.stdout)["status"], "error")

            proc_bad_dir = run_cli(
                [
                    "export-diagrams",
                    str(course_dir),
                    "--diagram-skill-dir",
                    str(root / "does-not-exist"),
                    "--playwright",
                    "off",
                    "--json",
                ]
            )
            self.assertNotEqual(proc_bad_dir.returncode, 0)
            self.assertEqual(json.loads(proc_bad_dir.stdout)["status"], "error")

    def test_export_diagrams_auto_detects_playwright_presence_and_absence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            course_dir = root / "course-auto"
            src_dir = course_dir / "figures" / "src"
            src_dir.mkdir(parents=True)
            (src_dir / "ch01-fig01.html").write_text("<html><svg/></html>", encoding="utf-8")

            skill_dir = root / "fake-diagram-design"
            create_fake_diagram_skill(skill_dir)

            # 1. With simulated playwright module on PYTHONPATH -> PNG @3x
            fake_pkg_dir = root / "fake_site_packages"
            (fake_pkg_dir / "playwright").mkdir(parents=True)
            (fake_pkg_dir / "playwright" / "__init__.py").write_text("", encoding="utf-8")
            env_with_pw = dict(os.environ)
            env_with_pw["PYTHONPATH"] = str(fake_pkg_dir)

            proc_on = run_cli(
                [
                    "export-diagrams",
                    str(course_dir),
                    "--diagram-skill-dir",
                    str(skill_dir),
                    "--playwright",
                    "auto",
                    "--json",
                ],
                env=env_with_pw,
            )
            self.assertEqual(proc_on.returncode, 0, proc_on.stderr)
            self.assertEqual(json.loads(proc_on.stdout)["figures"][0]["format"], "png")

            # 2. Without playwright on PYTHONPATH (using -I or clean PYTHONPATH when not installed) -> SVG if absent
            env_no_pw = dict(os.environ)
            env_no_pw.pop("PYTHONPATH", None)
            # Ensure even if playwright were installed globally, verify auto matches detect_playwright
            pw_probe = subprocess.run(
                [sys.executable, "-c", "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('playwright') else 1)"],
                env=env_no_pw,
                capture_output=True,
            )
            expected_fmt = "png" if pw_probe.returncode == 0 else "svg"
            proc_auto = run_cli(
                [
                    "export-diagrams",
                    str(course_dir),
                    "--diagram-skill-dir",
                    str(skill_dir),
                    "--playwright",
                    "auto",
                    "--json",
                ],
                env=env_no_pw,
            )
            self.assertEqual(proc_auto.returncode, 0, proc_auto.stderr)
            self.assertEqual(json.loads(proc_auto.stdout)["figures"][0]["format"], expected_fmt)


if __name__ == "__main__":
    unittest.main()
