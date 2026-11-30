#!/usr/bin/env python3
"""Deterministic build CLI (zero LLM tokens) for professor-write-it.

Subcommands:
  init <course_dir>      Detect environment, create build directories, localize preamble.
  assemble <course_dir>  Generate main.tex, appendices, spaced grid, and standalone wrappers.
  compile <course_dir>   Compile main.tex & standalone PDFs, or write BUILD.md if engine=none.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

LATEX_ENGINES_ORDER = ("lualatex", "xelatex", "pdflatex", "tectonic")
VALID_LANGUAGES = ("fr", "en")

RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
PREAMBLE_TEMPLATE = RESOURCES_DIR / "preamble.tex"
STANDALONE_TEMPLATE = RESOURCES_DIR / "chapter-standalone.tex"

LOCALE_CONFIG: dict[str, dict[str, Any]] = {
    "fr": {
        "babel": "french",
        "preamble_macros": {
            "ProfTitleIntuition": "Intuition",
            "ProfTitleDefinition": "Définition",
            "ProfTitleExemple": "Exemple",
            "ProfTitleAttention": "Attention",
            "ProfTitleARetenir": "À retenir",
            "ProfTitleExercice": "Exercice",
            "ProfTitleFicheMemo": "Fiche mémo",
            "ProfTitleReactivation": "Rappel de réactivation",
            "ProfTitlePretest": "Pré-test --- Essayez avant de lire",
            "ProfTitleExempleATrous": "Exemple à compléter",
            "ProfTitleCasContrastif": "Cas contrastif",
            "ProfTitleStopExplique": r"Stop \& Explique",
            "ProfMetacogLabel": r"Confiance : $\square$~Su \quad $\square$~Hésité \quad $\square$~À revoir",
        },
        "title_kicker": "Manuel d'apprentissage imprimable",
        "title_why": "Pourquoi ce cours",
        "title_criteria": "Critères de réussite",
        "grid_title": "Grille de révision espacée",
        "grid_intro": (
            "Après chaque chapitre et ses exercices, cochez votre niveau de confiance puis "
            "planifiez vos rappels actifs à J+1, J+3, J+7 et J+21 sans relire le cours au préalable."
        ),
        "grid_col_chapter": "Chapitre",
        "grid_col_confidence": "Confiance",
        "grid_conf_cells": r"{\footnotesize $\square$~Su\quad $\square$~Hésité\quad $\square$~À revoir}",
        "grid_intervals": ("J+1", "J+3", "J+7", "J+21"),
        "glossary_title": "Glossaire",
        "glossary_empty": "Aucun terme enregistré dans le glossaire.",
        "glossary_avoid": "À éviter",
        "glossary_ambiguity": "Note d'ambiguïté",
        "resources_title": "Ressources et pour aller plus loin",
        "resources_empty": "Aucune ressource enregistrée.",
        "solutions_title": "Corrigés des exercices",
        "solutions_empty": "Aucun corrigé disponible.",
        "solutions_chapter_prefix": "Chapitre",
        "solutions_synthesis_heading": "Corrigés --- Annexe de synthèse entrelacée",
    },
    "en": {
        "babel": "english",
        "preamble_macros": {
            "ProfTitleIntuition": "Intuition",
            "ProfTitleDefinition": "Definition",
            "ProfTitleExemple": "Example",
            "ProfTitleAttention": "Caution",
            "ProfTitleARetenir": "Key Takeaway",
            "ProfTitleExercice": "Exercise",
            "ProfTitleFicheMemo": "Quick Reference",
            "ProfTitleReactivation": "Reactivation Recall",
            "ProfTitlePretest": "Pre-test --- Try Before Reading",
            "ProfTitleExempleATrous": "Faded Example --- Fill In",
            "ProfTitleCasContrastif": "Contrastive Case",
            "ProfTitleStopExplique": r"Stop \& Explain",
            "ProfMetacogLabel": r"Confidence: $\square$~Got it \quad $\square$~Hesitated \quad $\square$~Review",
        },
        "title_kicker": "Printable Study Manual",
        "title_why": "Course Goal",
        "title_criteria": "Success Criteria",
        "grid_title": "Spaced Repetition Grid",
        "grid_intro": (
            "After completing each chapter and its exercises, check your confidence level and "
            "schedule active recall reviews at D+1, D+3, D+7, and D+21 before rereading notes."
        ),
        "grid_col_chapter": "Chapter",
        "grid_col_confidence": "Confidence",
        "grid_conf_cells": r"{\footnotesize $\square$~Got it\quad $\square$~Hesitated\quad $\square$~Review}",
        "grid_intervals": ("D+1", "D+3", "D+7", "D+21"),
        "glossary_title": "Glossary",
        "glossary_empty": "No terms recorded in the glossary.",
        "glossary_avoid": "Avoid",
        "glossary_ambiguity": "Ambiguity note",
        "resources_title": "Resources and Further Reading",
        "resources_empty": "No resources recorded.",
        "solutions_title": "Exercise Solutions",
        "solutions_empty": "No solutions available.",
        "solutions_chapter_prefix": "Chapter",
        "solutions_synthesis_heading": "Solutions --- Interleaved Synthesis Appendix",
    },
}


class CliError(Exception):
    """Domain or validation error reported cleanly by the CLI."""


def _is_engine_usable(engine: str, binary_path: str) -> bool:
    """Verify a TeX Live binary is actually usable (avoiding incomplete TeX Live stubs)."""
    kpsewhich = Path(binary_path).parent / "kpsewhich"
    if not kpsewhich.is_file():
        return True
    probes: dict[str, list[list[str]]] = {
        "lualatex": [["-engine=luahbtex", "lualatex.fmt"], ["luaotfload-main.lua"]],
        "xelatex": [["-engine=xetex", "xelatex.fmt"]],
        "pdflatex": [["-engine=pdftex", "pdflatex.fmt"]],
    }
    engine_probes = probes.get(engine)
    if not engine_probes:
        return True
    try:
        for probe_args in engine_probes:
            proc = subprocess.run(
                [str(kpsewhich), *probe_args],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if proc.returncode != 0 or not proc.stdout.strip():
                return False
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def detect_latex_engine(requested: str) -> str:
    """Resolve LaTeX engine from `--engine` and PATH priority order."""
    req = requested.lower()
    if req == "none":
        return "none"
    if req == "auto":
        for engine in LATEX_ENGINES_ORDER:
            binary = shutil.which(engine)
            if binary is not None and _is_engine_usable(engine, binary):
                return engine
        return "none"
    if req in LATEX_ENGINES_ORDER:
        return req
    raise CliError(f"Unsupported LaTeX engine: {requested!r}")


def detect_playwright() -> bool:
    """Check whether Python Playwright package is importable without importing it."""
    return importlib.util.find_spec("playwright") is not None


def load_course_manifest(course_dir: Path) -> dict[str, Any]:
    """Read and validate `<course_dir>/course.json`."""
    manifest_path = course_dir / "course.json"
    if not manifest_path.is_file():
        raise CliError(f"Missing course manifest: {manifest_path}")

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CliError(f"Invalid JSON in {manifest_path}: {exc}") from exc

    if not isinstance(data, dict):
        raise CliError("course.json must be a JSON object")

    for required_str in ("title", "language"):
        val = data.get(required_str)
        if not isinstance(val, str) or not val.strip():
            raise CliError(f"course.json field {required_str!r} must be a non-empty string")

    if "goal" not in data or not isinstance(data["goal"], str):
        raise CliError("course.json field 'goal' must be a string")

    language = data["language"].strip().lower()
    if language not in VALID_LANGUAGES:
        raise CliError(
            f"Unsupported language {data['language']!r} in course.json; expected one of {VALID_LANGUAGES}"
        )

    chapters = data.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise CliError("course.json field 'chapters' must be a non-empty list")

    normalized_chapters: list[dict[str, Any]] = []
    for idx, entry in enumerate(chapters, start=1):
        if not isinstance(entry, dict):
            raise CliError(f"course.json chapters[{idx - 1}] must be an object")
        num = entry.get("number")
        slug = entry.get("slug")
        title = entry.get("title")
        if not isinstance(num, int) or isinstance(num, bool) or num < 1:
            raise CliError(f"course.json chapters[{idx - 1}].number must be a positive integer")
        if not isinstance(slug, str) or not slug.strip():
            raise CliError(f"course.json chapters[{idx - 1}].slug must be a non-empty string")
        if not isinstance(title, str) or not title.strip():
            raise CliError(f"course.json chapters[{idx - 1}].title must be a non-empty string")
        normalized_chapters.append({"number": num, "slug": slug.strip(), "title": title.strip()})

    style_pass = data.get("style_pass", True)
    if not isinstance(style_pass, bool):
        raise CliError("course.json field 'style_pass' must be a boolean")

    build_standalone = data.get("build_standalone_chapters", True)
    if not isinstance(build_standalone, bool):
        raise CliError("course.json field 'build_standalone_chapters' must be a boolean")

    return {
        "title": data["title"].strip(),
        "goal": data["goal"].strip(),
        "language": language,
        "chapters": normalized_chapters,
        "style_pass": style_pass,
        "build_standalone_chapters": build_standalone,
    }


def resolve_chapter_stem(course_dir: Path, chapter: dict[str, Any]) -> str:
    """Resolve chapter file stem (`chNN-slug`) consistently whether slug already has `chNN-` or not."""
    slug = str(chapter["slug"])
    if re.match(r"^ch\d+-", slug):
        return slug
    prefixed = f"ch{int(chapter['number']):02d}-{slug}"
    chapters_dir = course_dir / "chapters"
    if (chapters_dir / f"{prefixed}.tex").exists() or not (chapters_dir / f"{slug}.tex").exists():
        return prefixed
    return slug


def build_locale_block(language: str) -> str:
    """Render the localized LaTeX preamble macro block for `fr` or `en`."""
    cfg = LOCALE_CONFIG[language]
    lines = [
        "% __PROF_LOCALE_START__",
        f"\\usepackage[{cfg['babel']}]{{babel}}",
    ]
    for macro_name, macro_value in cfg["preamble_macros"].items():
        lines.append(f"\\newcommand{{\\{macro_name}}}{{{macro_value}}}")
    lines.append("% __PROF_LOCALE_END__")
    return "\n".join(lines)


def render_localized_preamble(language: str) -> str:
    """Load the preamble template and inject the requested language configuration."""
    if not PREAMBLE_TEMPLATE.is_file():
        raise CliError(f"Missing preamble template: {PREAMBLE_TEMPLATE}")
    template = PREAMBLE_TEMPLATE.read_text(encoding="utf-8")
    pattern = re.compile(
        r"% __PROF_LOCALE_START__.*?% __PROF_LOCALE_END__",
        re.DOTALL,
    )
    if not pattern.search(template):
        raise CliError(f"Locale marker block not found in {PREAMBLE_TEMPLATE}")
    return pattern.sub(lambda _: build_locale_block(language), template, count=1)


# ---------------------------------------------------------------------------
# Markdown -> LaTeX safe conversion helpers
# ---------------------------------------------------------------------------

_LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "$": r"\$",
    "&": r"\&",
    "#": r"\#",
    "^": r"\textasciicircum{}",
    "_": r"\_",
    "~": r"\textasciitilde{}",
    "%": r"\%",
}
_LATEX_ESCAPE_RE = re.compile("|".join(re.escape(k) for k in _LATEX_ESCAPES))

# Tokenize markdown inline constructs: [label](url), `code`, **bold**, word-boundary _italic_, *italic*
_MD_TOKEN_RE = re.compile(
    r"\[(?P<link_text>[^\]\n]+)\]\((?P<link_url>[^)\n]+)\)"
    r"|`(?P<code>[^`\n]+)`"
    r"|\*\*(?P<bold>[^*\n]+?)\*\*"
    r"|(?:(?<=^)|(?<=[\s(\[\"'—:]))_(?P<u_italic>[^_\n]+?)_(?=$|[\s).,;:!?\]\"'—])"
    r"|\*(?P<s_italic>[^*\n]+?)\*"
)


def escape_latex_text(text: str) -> str:
    """Escape LaTeX special characters in plain text."""
    return _LATEX_ESCAPE_RE.sub(lambda m: _LATEX_ESCAPES[m.group(0)], text)


def escape_latex_url(url: str) -> str:
    """Escape characters inside a URL for `hyperref` `\\href{url}{...}`."""
    return (
        url.replace("\\", r"\\")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("%", r"\%")
        .replace("#", r"\#")
    )


def markdown_inline_to_latex(text: str) -> str:
    """Convert inline Markdown formatting to safely escaped LaTeX."""
    out: list[str] = []
    pos = 0
    for match in _MD_TOKEN_RE.finditer(text):
        if match.start() > pos:
            out.append(escape_latex_text(text[pos : match.start()]))

        if match.group("link_text") is not None:
            label = markdown_inline_to_latex(match.group("link_text"))
            url = escape_latex_url(match.group("link_url").strip())
            out.append(f"\\href{{{url}}}{{{label}}}")
        elif match.group("code") is not None:
            out.append(f"\\texttt{{{escape_latex_text(match.group('code'))}}}")
        elif match.group("bold") is not None:
            out.append(f"\\textbf{{{markdown_inline_to_latex(match.group('bold'))}}}")
        elif match.group("u_italic") is not None:
            out.append(f"\\emph{{{markdown_inline_to_latex(match.group('u_italic'))}}}")
        elif match.group("s_italic") is not None:
            out.append(f"\\emph{{{markdown_inline_to_latex(match.group('s_italic'))}}}")

        pos = match.end()

    if pos < len(text):
        out.append(escape_latex_text(text[pos:]))
    return "".join(out)


def parse_mission_summary(mission_path: Path) -> tuple[list[str], list[str]]:
    """Extract `why` paragraphs and `success criteria` bullets from MISSION.md."""
    if not mission_path.is_file():
        return [], []

    why_lines: list[str] = []
    criteria: list[str] = []
    section = ""
    for raw_line in mission_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            heading = line[3:].strip().lower()
            if "pourquoi" in heading or "why" in heading or "goal" in heading:
                section = "why"
            elif "crit" in heading or "success" in heading:
                section = "criteria"
            else:
                section = "other"
            continue
        if line.startswith("# "):
            continue
        if not line:
            continue
        if section == "why":
            why_lines.append(line)
        elif section == "criteria" and line.startswith(("- ", "* ")):
            criteria.append(line[2:].strip())

    return why_lines, criteria


def generate_glossary_tex(course_dir: Path, language: str) -> str:
    """Convert GLOSSARY.md into safely escaped `appendix-glossary.tex`."""
    cfg = LOCALE_CONFIG[language]
    title = cfg["glossary_title"]
    lines = [
        f"\\chapter*{{{title}}}",
        f"\\addcontentsline{{toc}}{{chapter}}{{{title}}}",
        f"\\markboth{{{title}}}{{{title}}}",
        "",
    ]

    glossary_path = course_dir / "GLOSSARY.md"
    if not glossary_path.is_file():
        lines.append(cfg["glossary_empty"])
        return "\n".join(lines) + "\n"

    raw_lines = glossary_path.read_text(encoding="utf-8").splitlines()
    intro_parts: list[str] = []
    entries: list[dict[str, Any]] = []
    current_entry: dict[str, Any] | None = None
    in_terms_section = False

    term_header_re = re.compile(r"^(?:[-*]\s+)?\*\*(.+?)\*\*\s*:?\s*(.*)$")
    avoid_re = re.compile(r"^_(?:À éviter|Avoid)_\s*:\s*(.+)$", re.IGNORECASE)
    note_re = re.compile(r"^_(?:Note d'ambiguïté|Ambiguity note)_\s*:\s*(.+)$", re.IGNORECASE)

    for raw in raw_lines:
        stripped = raw.strip()
        if stripped.startswith("# "):
            continue
        if stripped.startswith("## "):
            in_terms_section = True
            continue
        if not stripped:
            continue

        term_match = term_header_re.match(stripped)
        if term_match and not avoid_re.match(stripped) and not note_re.match(stripped):
            if current_entry is not None:
                entries.append(current_entry)
            rest = term_match.group(2).strip()
            current_entry = {
                "term": term_match.group(1).strip(),
                "definition": [rest] if rest else [],
                "avoid": "",
                "note": "",
            }
            in_terms_section = True
            continue

        if current_entry is not None:
            avoid_match = avoid_re.match(stripped)
            if avoid_match:
                current_entry["avoid"] = avoid_match.group(1).strip()
                continue
            note_match = note_re.match(stripped)
            if note_match:
                current_entry["note"] = note_match.group(1).strip()
                continue
            current_entry["definition"].append(stripped)
        elif not in_terms_section:
            intro_parts.append(stripped)

    if current_entry is not None:
        entries.append(current_entry)

    if intro_parts:
        lines.append(markdown_inline_to_latex(" ".join(intro_parts)))
        lines.append("")

    if not entries:
        lines.append(cfg["glossary_empty"])
        return "\n".join(lines) + "\n"

    lines.append(r"\begin{description}[style=nextline, leftmargin=1.2em, itemsep=0.6em]")
    for entry in entries:
        term_tex = markdown_inline_to_latex(entry["term"])
        def_tex = markdown_inline_to_latex(" ".join(entry["definition"])) if entry["definition"] else ""
        parts = [def_tex] if def_tex else []
        if entry["avoid"]:
            parts.append(
                f"\\textit{{{escape_latex_text(cfg['glossary_avoid'])} :}} "
                f"{markdown_inline_to_latex(entry['avoid'])}"
            )
        if entry["note"]:
            parts.append(
                f"\\textit{{{escape_latex_text(cfg['glossary_ambiguity'])} :}} "
                f"{markdown_inline_to_latex(entry['note'])}"
            )
        body_tex = r" \\ ".join(parts) if parts else ""
        lines.append(f"  \\item[{term_tex}] {body_tex}")
    lines.append(r"\end{description}")
    return "\n".join(lines) + "\n"


def generate_resources_tex(course_dir: Path, language: str) -> str:
    """Convert RESOURCES.md into safely escaped `appendix-resources.tex`."""
    cfg = LOCALE_CONFIG[language]
    title = cfg["resources_title"]
    lines = [
        f"\\chapter*{{{title}}}",
        f"\\addcontentsline{{toc}}{{chapter}}{{{title}}}",
        f"\\markboth{{{title}}}{{{title}}}",
        "",
    ]

    resources_path = course_dir / "RESOURCES.md"
    if not resources_path.is_file():
        lines.append(cfg["resources_empty"])
        return "\n".join(lines) + "\n"

    sections: list[tuple[str, list[str], list[str]]] = []
    cur_heading = ""
    cur_paragraphs: list[str] = []
    cur_items: list[str] = []

    def flush_section() -> None:
        if cur_heading or cur_paragraphs or cur_items:
            sections.append((cur_heading, list(cur_paragraphs), list(cur_items)))

    for raw in resources_path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if stripped.startswith("# "):
            continue
        if stripped.startswith("## "):
            flush_section()
            cur_heading = stripped[3:].strip()
            cur_paragraphs.clear()
            cur_items.clear()
            continue
        if not stripped:
            continue
        if stripped.startswith(("- ", "* ")):
            cur_items.append(stripped[2:].strip())
        elif cur_items:
            cur_items[-1] = f"{cur_items[-1]} {stripped}"
        else:
            cur_paragraphs.append(stripped)

    flush_section()

    if not sections:
        lines.append(cfg["resources_empty"])
        return "\n".join(lines) + "\n"

    for heading, paragraphs, items in sections:
        if heading:
            lines.append(f"\\section*{{{markdown_inline_to_latex(heading)}}}")
        for para in paragraphs:
            lines.append(markdown_inline_to_latex(para))
            lines.append("")
        if items:
            lines.append(r"\begin{itemize}[leftmargin=1.4em, itemsep=0.45em]")
            for item in items:
                lines.append(f"  \\item {markdown_inline_to_latex(item)}")
            lines.append(r"\end{itemize}")
        lines.append("")

    return "\n".join(lines) + "\n"


def generate_solutions_tex(course_dir: Path, manifest: dict[str, Any]) -> str:
    """Generate `appendix-solutions.tex` from chapter solutions and optional synthesis solutions."""
    language = manifest["language"]
    cfg = LOCALE_CONFIG[language]
    title = cfg["solutions_title"]
    lines = [
        f"\\chapter*{{{title}}}",
        f"\\addcontentsline{{toc}}{{chapter}}{{{title}}}",
        f"\\markboth{{{title}}}{{{title}}}",
        "",
    ]

    found_any = False
    for ch in manifest["chapters"]:
        stem = resolve_chapter_stem(course_dir, ch)
        sol_rel = f"solutions/{stem}-sol.tex"
        if not (course_dir / sol_rel).is_file():
            alt_rel = f"solutions/{ch['slug']}-sol.tex"
            if (course_dir / alt_rel).is_file():
                sol_rel = alt_rel
            else:
                continue

        found_any = True
        heading = f"{cfg['solutions_chapter_prefix']}~{ch['number']} --- {escape_latex_text(ch['title'])}"
        lines.append(f"\\section*{{{heading}}}")
        lines.append(f"\\input{{{sol_rel}}}")
        lines.append("")

    synthesis_sol = course_dir / "solutions" / "synthesis-sol.tex"
    if synthesis_sol.is_file():
        found_any = True
        lines.append(f"\\section*{{{cfg['solutions_synthesis_heading']}}}")
        lines.append(r"\input{solutions/synthesis-sol.tex}")
        lines.append("")

    if not found_any:
        lines.append(cfg["solutions_empty"])

    return "\n".join(lines) + "\n"


def generate_spaced_grid_tex(manifest: dict[str, Any]) -> str:
    """Generate the printable Spaced Repetition Grid covering all chapters."""
    language = manifest["language"]
    cfg = LOCALE_CONFIG[language]
    d1, d2, d3, d4 = cfg["grid_intervals"]
    title = cfg["grid_title"]

    lines = [
        f"\\chapter*{{{title}}}",
        f"\\addcontentsline{{toc}}{{chapter}}{{{title}}}",
        f"\\markboth{{{title}}}{{{title}}}",
        "",
        escape_latex_text(cfg["grid_intro"]),
        "",
        r"\vspace{0.8em}",
        r"\noindent\begin{tabular}{@{}p{0.35\linewidth}p{0.31\linewidth}@{\hspace{6pt}}c@{\hspace{6pt}}c@{\hspace{6pt}}c@{\hspace{6pt}}c@{}}",
        r"\toprule",
        f"\\textbf{{{cfg['grid_col_chapter']}}} & \\textbf{{{cfg['grid_col_confidence']}}} & "
        f"\\textbf{{{d1}}} & \\textbf{{{d2}}} & \\textbf{{{d3}}} & \\textbf{{{d4}}} \\\\",
        r"\midrule",
    ]
    for ch in manifest["chapters"]:
        ch_label = f"Ch{ch['number']:02d} --- {escape_latex_text(ch['title'])}"
        lines.append(
            f"{ch_label} & {cfg['grid_conf_cells']} & "
            r"$\square$ & $\square$ & $\square$ & $\square$ \\"
        )
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            "",
        ]
    )
    return "\n".join(lines)


def generate_main_tex(course_dir: Path, manifest: dict[str, Any]) -> str:
    """Generate `main.tex` deterministically from course.json, MISSION.md, chapters, and appendices."""
    language = manifest["language"]
    cfg = LOCALE_CONFIG[language]
    why_lines, criteria = parse_mission_summary(course_dir / "MISSION.md")

    title_tex = escape_latex_text(manifest["title"])
    goal_tex = escape_latex_text(manifest["goal"])

    titlepage_lines = [
        r"\begin{titlepage}",
        r"\thispagestyle{empty}",
        r"\vspace*{1.5cm}",
        f"{{\\small\\scshape\\color{{SlateColor}}{cfg['title_kicker']}}}\\par\\vspace{{0.6em}}",
        f"{{\\Huge\\bfseries\\color{{InkColor}}{title_tex}}}\\par\\vspace{{0.8em}}",
        r"{\color{AccentColor}\rule{0.35\linewidth}{1.5pt}}\par\vspace{1.2em}",
        f"{{\\large\\color{{SlateColor}}{goal_tex}}}\\par\\vspace{{2em}}",
    ]
    if why_lines:
        titlepage_lines.extend(
            [
                f"{{\\normalsize\\bfseries\\color{{InkColor}}{cfg['title_why']}}}\\par\\vspace{{0.4em}}",
                markdown_inline_to_latex(" ".join(why_lines)) + r"\par\vspace{1.2em}",
            ]
        )
    if criteria:
        titlepage_lines.append(
            f"{{\\normalsize\\bfseries\\color{{InkColor}}{cfg['title_criteria']}}}\\par\\vspace{{0.3em}}"
        )
        titlepage_lines.append(r"\begin{itemize}[leftmargin=1.4em, itemsep=0.3em]")
        for item in criteria:
            titlepage_lines.append(f"  \\item {markdown_inline_to_latex(item)}")
        titlepage_lines.append(r"\end{itemize}")

    titlepage_lines.extend(
        [
            r"\vfill",
            r"{\color{RuleColor}\rule{\linewidth}{0.5pt}}",
            r"\end{titlepage}",
        ]
    )

    lines = [
        r"\documentclass[11pt,a4paper]{report}",
        r"\input{preamble.tex}",
        "",
        r"\begin{document}",
        *titlepage_lines,
        "",
        r"\tableofcontents",
        r"\clearpage",
        "",
        generate_spaced_grid_tex(manifest),
    ]

    for ch in manifest["chapters"]:
        stem = resolve_chapter_stem(course_dir, ch)
        lines.append(f"\\include{{chapters/{stem}}}")

    if (course_dir / "appendix-synthesis.tex").is_file():
        lines.append(r"\include{appendix-synthesis}")

    lines.extend(
        [
            r"\include{appendix-glossary}",
            r"\include{appendix-solutions}",
            r"\include{appendix-resources}",
            r"\end{document}",
            "",
        ]
    )
    return "\n".join(lines)


def generate_standalone_wrapper(stem: str, chapter_number: int) -> str:
    """Render standalone `.tex` wrapper for a single chapter."""
    return (
        f"% Standalone chapter wrapper for {stem}\n"
        "\\documentclass[11pt,a4paper]{report}\n"
        "\\usepackage{xr-hyper}\n"
        "\\input{../preamble.tex}\n"
        "\\graphicspath{{../}}\n"
        "\\IfFileExists{../main.aux}{\\externaldocument{../main}}{}\n\n"
        "\\begin{document}\n"
        f"\\setcounter{{chapter}}{{{max(0, chapter_number - 1)}}}\n"
        f"\\input{{{stem}.tex}}\n"
        "\\end{document}\n"
    )


def generate_build_md(course_dir: Path, manifest: dict[str, Any] | None) -> str:
    """Generate `<course_dir>/BUILD.md` with local and Overleaf instructions."""
    language = manifest["language"] if manifest else "fr"
    title = manifest["title"] if manifest else course_dir.name
    standalone_cmds = ""
    if manifest and manifest.get("build_standalone_chapters", True):
        stems = [resolve_chapter_stem(course_dir, ch) for ch in manifest["chapters"]]
        if stems:
            cmd_lines = "\n".join(
                f"lualatex -interaction=nonstopmode -halt-on-error {stem}-standalone.tex"
                for stem in stems
            )
            if language == "fr":
                standalone_cmds = (
                    "\n### Chapitres autonomes (optionnel)\n\n"
                    "```bash\ncd chapters\n"
                    f"{cmd_lines}\n```\n"
                )
            else:
                standalone_cmds = (
                    "\n### Standalone Chapters (Optional)\n\n"
                    "```bash\ncd chapters\n"
                    f"{cmd_lines}\n```\n"
                )

    if language == "en":
        return (
            f"# Build Guide — {title}\n\n"
            "No local LaTeX compiler was invoked. Use one of the options below to produce `main.pdf`.\n\n"
            "## Option 1: Overleaf (3 clicks, zero local install)\n\n"
            "1. Compress the entire course folder into a `.zip` archive (keeping `main.tex`, `preamble.tex`, "
            "`chapters/`, `solutions/`, `figures/`, and `appendix-*.tex`).\n"
            "2. In Overleaf, click **New Project -> Upload Project** and select the `.zip` file.\n"
            "3. Open **Menu**, set **Main document** to `main.tex` and **Compiler** to **LuaLaTeX** "
            "(or **pdfLaTeX**), then click **Recompile**.\n\n"
            "## Option 2: Local Compilation\n\n"
            "Run from this course directory once a TeX distribution is installed:\n\n"
            "```bash\n"
            "# Recommended (Tectonic handles multiple passes automatically):\n"
            "tectonic main.tex\n\n"
            "# Or LuaLaTeX / pdfLaTeX / XeLaTeX (run twice for table of contents and cross-references):\n"
            "lualatex -interaction=nonstopmode -halt-on-error main.tex\n"
            "lualatex -interaction=nonstopmode -halt-on-error main.tex\n\n"
            "# Equivalent with pdflatex:\n"
            "pdflatex -interaction=nonstopmode -halt-on-error main.tex\n"
            "pdflatex -interaction=nonstopmode -halt-on-error main.tex\n"
            "```\n"
            f"{standalone_cmds}"
        )

    return (
        f"# Guide de compilation — {title}\n\n"
        "Aucun compilateur LaTeX local n'a été exécuté. Utilisez l'une des deux méthodes ci-dessous pour générer `main.pdf`.\n\n"
        "## Option 1 : Importer sur Overleaf (sans installation locale)\n\n"
        "1. Compresser l'intégralité du dossier du cours en archive `.zip` (en conservant `main.tex`, "
        "`preamble.tex`, `chapters/`, `solutions/`, `figures/` et `appendix-*.tex`).\n"
        "2. Dans Overleaf, cliquer sur **New Project -> Upload Project** et importer le fichier `.zip`.\n"
        "3. Ouvrir le **Menu**, sélectionner `main.tex` comme document principal et choisir le compilateur "
        "**LuaLaTeX** (ou **pdfLaTeX**), puis cliquer sur **Recompile**.\n\n"
        "## Option 2 : Compilation locale\n\n"
        "Exécuter depuis la racine de ce dossier une fois une distribution TeX installée :\n\n"
        "```bash\n"
        "# Avec Tectonic (gère automatiquement les passes multiples) :\n"
        "tectonic main.tex\n\n"
        "# Ou avec LuaLaTeX / pdfLaTeX / XeLaTeX (2 passes pour table des matières et renvois) :\n"
        "lualatex -interaction=nonstopmode -halt-on-error main.tex\n"
        "lualatex -interaction=nonstopmode -halt-on-error main.tex\n\n"
        "# Équivalent avec pdflatex :\n"
        "pdflatex -interaction=nonstopmode -halt-on-error main.tex\n"
        "pdflatex -interaction=nonstopmode -halt-on-error main.tex\n"
        "```\n"
        f"{standalone_cmds}"
    )


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def cmd_init(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    """Initialize build structure, detect environment, and localize templates."""
    course_dir = Path(args.course_dir).resolve()
    if not course_dir.is_dir():
        raise CliError(f"Course directory does not exist: {course_dir}")

    manifest = load_course_manifest(course_dir)
    language = manifest["language"]
    latex_engine = detect_latex_engine(args.engine)
    playwright_available = detect_playwright()

    dirs_to_create = [
        "chapters",
        "solutions",
        "recaps",
        "figures",
        "figures/src",
        "figures/specs",
    ]
    created_dirs: list[str] = []
    for rel in dirs_to_create:
        target = course_dir / rel
        target.mkdir(parents=True, exist_ok=True)
        created_dirs.append(rel)

    files_written: list[str] = []

    dot_dd = course_dir / ".diagram-design"
    if not dot_dd.exists():
        dot_dd.write_text("profile: default\n", encoding="utf-8")
        files_written.append(".diagram-design")

    preamble_text = render_localized_preamble(language)
    (course_dir / "preamble.tex").write_text(preamble_text, encoding="utf-8")
    files_written.append("preamble.tex")

    if not STANDALONE_TEMPLATE.is_file():
        raise CliError(f"Missing standalone template: {STANDALONE_TEMPLATE}")
    shutil.copyfile(STANDALONE_TEMPLATE, course_dir / "chapters" / "chapter-standalone.tex")
    files_written.append("chapters/chapter-standalone.tex")

    report = {
        "status": "ok",
        "command": "init",
        "course_dir": str(course_dir),
        "language": language,
        "latex_engine": latex_engine,
        "playwright_available": playwright_available,
        "directories_created": created_dirs,
        "files_written": files_written,
    }
    return 0, report


def cmd_assemble(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    """Deterministically generate main.tex, appendices, spaced grid, and standalone wrappers."""
    course_dir = Path(args.course_dir).resolve()
    if not course_dir.is_dir():
        raise CliError(f"Course directory does not exist: {course_dir}")

    manifest = load_course_manifest(course_dir)
    language = manifest["language"]
    (course_dir / "chapters").mkdir(parents=True, exist_ok=True)

    glossary_path = course_dir / "appendix-glossary.tex"
    glossary_path.write_text(generate_glossary_tex(course_dir, language), encoding="utf-8")

    resources_path = course_dir / "appendix-resources.tex"
    resources_path.write_text(generate_resources_tex(course_dir, language), encoding="utf-8")

    solutions_path = course_dir / "appendix-solutions.tex"
    solutions_path.write_text(generate_solutions_tex(course_dir, manifest), encoding="utf-8")

    main_path = course_dir / "main.tex"
    main_path.write_text(generate_main_tex(course_dir, manifest), encoding="utf-8")

    standalone_files: list[str] = []
    if manifest["build_standalone_chapters"]:
        for ch in manifest["chapters"]:
            stem = resolve_chapter_stem(course_dir, ch)
            sa_rel = f"chapters/{stem}-standalone.tex"
            (course_dir / sa_rel).write_text(
                generate_standalone_wrapper(stem, int(ch["number"])),
                encoding="utf-8",
            )
            standalone_files.append(sa_rel)

    report = {
        "status": "ok",
        "command": "assemble",
        "course_dir": str(course_dir),
        "language": language,
        "main_tex": "main.tex",
        "appendices": [
            "appendix-glossary.tex",
            "appendix-resources.tex",
            "appendix-solutions.tex",
        ],
        "has_synthesis_appendix": (course_dir / "appendix-synthesis.tex").is_file(),
        "has_synthesis_solutions": (course_dir / "solutions" / "synthesis-sol.tex").is_file(),
        "standalone_files": standalone_files,
    }
    return 0, report


def parse_latex_log(log_text: str, source_rel: str) -> dict[str, Any]:
    """Parse LaTeX `.log` / command output for errors, undefined refs, missing images, overfull hboxes."""
    errors: list[dict[str, str]] = []
    undefined_refs: list[dict[str, str]] = []
    missing_images: list[dict[str, str]] = []
    critical_overfulls: list[dict[str, Any]] = []
    page_count: int | None = None

    lines = log_text.splitlines()
    for idx, line in enumerate(lines):
        if line.startswith("! "):
            context = ""
            for lookahead in range(idx + 1, min(idx + 5, len(lines))):
                if lines[lookahead].startswith("l."):
                    context = lines[lookahead].strip()
                    break
            msg = line[2:].strip()
            errors.append(
                {
                    "file": source_rel,
                    "message": msg,
                    "context": context,
                }
            )
            if (
                ("File `" in msg and "not found" in msg)
                or "Cannot determine size of graphic" in msg
                or "Unable to load picture or PDF file" in msg
            ):
                missing_images.append({"file": source_rel, "message": msg})
        elif "LaTeX Warning: Reference " in line and "undefined" in line:
            undefined_refs.append({"file": source_rel, "message": line.strip()})
        elif "LaTeX Warning: Citation " in line and "undefined" in line:
            undefined_refs.append({"file": source_rel, "message": line.strip()})
        elif "There were undefined references" in line:
            if not any("Reference" in r["message"] for r in undefined_refs):
                undefined_refs.append({"file": source_rel, "message": line.strip()})
        elif (
            ("File `" in line and "not found" in line)
            or "Cannot determine size of graphic" in line
            or "Unable to load picture or PDF file" in line
            or "Error: Cannot read image" in line
        ):
            missing_images.append({"file": source_rel, "message": line.strip()})
        else:
            overfull_match = re.search(r"Overfull \\hbox \(([0-9]+(?:\.[0-9]+)?)pt too wide\)", line)
            if overfull_match:
                pts = float(overfull_match.group(1))
                if pts > 15.0:
                    critical_overfulls.append(
                        {"file": source_rel, "overflow_pt": pts, "message": line.strip()}
                    )

        page_match = re.search(r"Output written on .+?\((\d+)\s+pages?", line)
        if page_match:
            page_count = int(page_match.group(1))

    return {
        "errors": errors,
        "undefined_references": undefined_refs,
        "missing_images": missing_images,
        "critical_overfull_hboxes": critical_overfulls,
        "page_count": page_count,
    }


def compile_single_tex(
    tex_path: Path,
    source_rel: str,
    engine: str,
    timeout: int,
) -> dict[str, Any]:
    """Compile a single `.tex` file (2 passes for TeX engines, 1 for tectonic) with timeout."""
    if not tex_path.is_file():
        return {
            "target": source_rel,
            "pdf_path": None,
            "page_count": None,
            "errors": [{"file": source_rel, "message": f"Missing source file: {tex_path}", "context": ""}],
            "undefined_references": [],
            "missing_images": [],
            "critical_overfull_hboxes": [],
        }

    passes = 1 if engine == "tectonic" else 2
    cmd = (
        ["tectonic", tex_path.name]
        if engine == "tectonic"
        else [engine, "-interaction=nonstopmode", "-halt-on-error", tex_path.name]
    )

    last_stdout = ""
    last_stderr = ""
    returncode = 0
    timed_out = False

    for _ in range(passes):
        try:
            proc = subprocess.run(
                cmd,
                cwd=tex_path.parent,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            last_stdout = proc.stdout
            last_stderr = proc.stderr
            returncode = proc.returncode
            if returncode != 0:
                break
        except subprocess.TimeoutExpired:
            timed_out = True
            returncode = 124
            break

    log_path = tex_path.with_suffix(".log")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
    diagnostic_source = log_text if log_text.strip() else f"{last_stdout}\n{last_stderr}"
    parsed = parse_latex_log(diagnostic_source, source_rel)

    if timed_out:
        parsed["errors"].append(
            {
                "file": source_rel,
                "message": f"Compilation timed out after {timeout}s using {engine}",
                "context": "",
            }
        )
    elif returncode != 0 and not parsed["errors"] and not parsed["missing_images"]:
        parsed["errors"].append(
            {
                "file": source_rel,
                "message": f"{engine} exited with code {returncode}",
                "context": (last_stderr or last_stdout).strip()[:400],
            }
        )

    pdf_path = tex_path.with_suffix(".pdf")
    valid_pdf = pdf_path.is_file() and pdf_path.stat().st_size > 0
    if not valid_pdf and not parsed["errors"]:
        parsed["errors"].append(
            {"file": source_rel, "message": f"PDF was not produced or is empty: {pdf_path.name}", "context": ""}
        )

    return {
        "target": source_rel,
        "pdf_path": str(pdf_path) if valid_pdf else None,
        "page_count": parsed["page_count"],
        "errors": parsed["errors"],
        "undefined_references": parsed["undefined_references"],
        "missing_images": parsed["missing_images"],
        "critical_overfull_hboxes": parsed["critical_overfull_hboxes"],
    }


def cmd_compile(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    """Compile main.tex and standalone chapter wrappers, or emit BUILD.md when engine=none."""
    course_dir = Path(args.course_dir).resolve()
    if not course_dir.is_dir():
        raise CliError(f"Course directory does not exist: {course_dir}")

    manifest: dict[str, Any] | None = None
    if (course_dir / "course.json").is_file():
        manifest = load_course_manifest(course_dir)

    engine = detect_latex_engine(args.engine)
    if engine == "none":
        build_md = course_dir / "BUILD.md"
        build_md.write_text(generate_build_md(course_dir, manifest), encoding="utf-8")
        return 0, {
            "status": "ok",
            "command": "compile",
            "engine_used": "none",
            "build_md": str(build_md),
            "pdf_path": None,
            "standalone_pdfs": [],
            "page_count": 0,
            "errors": [],
            "undefined_references": [],
            "missing_images": [],
            "warnings": ["No LaTeX engine used; generated BUILD.md for local or Overleaf compilation."],
        }

    if shutil.which(engine) is None:
        return 1, {
            "status": "error",
            "command": "compile",
            "engine_used": engine,
            "pdf_path": None,
            "standalone_pdfs": [],
            "page_count": 0,
            "errors": [{"file": "main.tex", "message": f"Requested engine {engine!r} is not installed on PATH", "context": ""}],
            "undefined_references": [],
            "missing_images": [],
            "warnings": [],
        }

    main_res = compile_single_tex(course_dir / "main.tex", "main.tex", engine, args.timeout)
    all_errors = list(main_res["errors"])
    all_undef = list(main_res["undefined_references"])
    all_missing = list(main_res["missing_images"])
    all_warnings = [w["message"] for w in main_res["critical_overfull_hboxes"]]
    standalone_pdfs: list[str] = []

    main_ok = not all_errors and not all_undef and not all_missing and main_res["pdf_path"] is not None
    build_standalone = manifest["build_standalone_chapters"] if manifest else True

    if main_ok and build_standalone:
        if manifest:
            sa_targets = [
                course_dir / "chapters" / f"{resolve_chapter_stem(course_dir, ch)}-standalone.tex"
                for ch in manifest["chapters"]
            ]
        else:
            sa_targets = sorted((course_dir / "chapters").glob("*-standalone.tex"))

        for sa_tex in sa_targets:
            sa_rel = str(sa_tex.relative_to(course_dir))
            sa_res = compile_single_tex(sa_tex, sa_rel, engine, args.timeout)
            all_errors.extend(sa_res["errors"])
            all_undef.extend(sa_res["undefined_references"])
            all_missing.extend(sa_res["missing_images"])
            all_warnings.extend(w["message"] for w in sa_res["critical_overfull_hboxes"])
            if sa_res["pdf_path"]:
                standalone_pdfs.append(sa_res["pdf_path"])

    ok = not all_errors and not all_undef and not all_missing and main_res["pdf_path"] is not None
    report = {
        "status": "ok" if ok else "error",
        "command": "compile",
        "engine_used": engine,
        "pdf_path": main_res["pdf_path"],
        "standalone_pdfs": standalone_pdfs,
        "page_count": main_res["page_count"] or 0,
        "errors": all_errors,
        "undefined_references": all_undef,
        "missing_images": all_missing,
        "warnings": all_warnings,
    }
    return (0 if ok else 1), report


def build_parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="course_cli.py",
        description="Deterministic LaTeX course build CLI (stdlib only).",
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    p_init = subparsers.add_parser("init", help="Initialize build layout and localize preamble.")
    p_init.add_argument("course_dir", help="Path to the course directory containing course.json.")
    p_init.add_argument(
        "--engine",
        choices=("auto", *LATEX_ENGINES_ORDER, "none"),
        default="auto",
        help="LaTeX engine selection or auto-detection (default: auto).",
    )
    p_init.add_argument("--json", action="store_true", help="Print JSON output.")

    p_asm = subparsers.add_parser("assemble", help="Assemble main.tex, appendices, and standalones.")
    p_asm.add_argument("course_dir", help="Path to the course directory.")
    p_asm.add_argument("--json", action="store_true", help="Print JSON output.")

    p_comp = subparsers.add_parser("compile", help="Compile PDFs or generate BUILD.md if engine=none.")
    p_comp.add_argument("course_dir", help="Path to the course directory.")
    p_comp.add_argument(
        "--engine",
        choices=("auto", *LATEX_ENGINES_ORDER, "none"),
        default="auto",
        help="LaTeX engine selection or auto-detection (default: auto).",
    )
    p_comp.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="Timeout in seconds per compilation pass (default: 60).",
    )
    p_comp.add_argument("--json", action="store_true", help="Print JSON output.")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)

    handlers = {
        "init": cmd_init,
        "assemble": cmd_assemble,
        "compile": cmd_compile,
    }
    try:
        code, report = handlers[args.subcommand](args)
    except CliError as exc:
        err_report = {"status": "error", "command": args.subcommand, "error": str(exc)}
        if getattr(args, "json", False):
            print(json.dumps(err_report, ensure_ascii=False, indent=2))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1

    if getattr(args, "json", False):
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[{report['command']}] status={report['status']}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
