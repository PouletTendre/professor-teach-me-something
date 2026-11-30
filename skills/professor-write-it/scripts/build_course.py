"""Agnostic run_workflow orchestration script for professor-write-it.

Model-agnostic (`model="inherit"` everywhere, zero hardcoded model names or tiers).
All deterministic steps (`init`, `export-diagrams`, `assemble`, `verify`, `compile`)
execute via `course_cli.py` at zero LLM token cost.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

MAX_FIX_ATTEMPTS = 2
TRANSITION_WINDOW_LINES = 25


def _resolve_skill_dir() -> str:
    raw = args.get("skill_dir")
    if raw:
        return str(raw).replace("\\", "/").rstrip("/")
    if "__file__" in globals():
        return str(Path(__file__).resolve().parent.parent).replace("\\", "/").rstrip("/")
    raise ValueError("args['skill_dir'] is required.")


def _resolve_chapter_stem(chapter: dict) -> str:
    slug = str(chapter["slug"]).strip()
    if re.match(r"^ch\d+-", slug):
        return slug
    return f"ch{int(chapter['number']):02d}-{slug}"


def _read_manifest(course_path: Path) -> dict:
    manifest_path = course_path / "course.json"
    if not manifest_path.is_file():
        raise ValueError(f"Missing course.json in {course_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key in ("title", "goal", "language", "chapters"):
        if key not in data:
            raise ValueError(f"Missing required key {key!r} in {manifest_path}")
    for idx, ch in enumerate(data["chapters"], start=1):
        for ch_key in ("number", "slug", "title"):
            if ch_key not in ch:
                raise ValueError(f"Chapter #{idx} missing {ch_key!r} in {manifest_path}")
    return data


def _read_boundary_window(file_path: Path, *, head: bool, lines_count: int = TRANSITION_WINDOW_LINES) -> str:
    if not file_path.is_file():
        return "(file missing)"
    all_lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    subset = all_lines[:lines_count] if head else all_lines[-lines_count:]
    return "\n".join(subset)


def run_cli(
    skill_dir: str,
    course_dir: str,
    subcommand: str,
    extra_args: list[str] | None = None,
) -> tuple[int, dict]:
    """Run a deterministic `course_cli.py` subcommand with `--json` output."""
    cli_path = f"{skill_dir}/scripts/course_cli.py"
    cmd = [sys.executable, cli_path, subcommand, course_dir, *(extra_args or []), "--json"]
    proc = subprocess.run(
        cmd,
        cwd=course_dir,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    payload: dict = {}
    if proc.stdout.strip():
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            payload = {"status": "error", "raw_stdout": proc.stdout.strip(), "raw_stderr": proc.stderr.strip()}
    else:
        payload = {"status": "error" if proc.returncode != 0 else "ok", "raw_stderr": proc.stderr.strip()}
    return proc.returncode, payload


# ---------------------------------------------------------------------------
# Configuration & Stage 1: Deterministic `course_cli.py init`
# ---------------------------------------------------------------------------
course_dir = str(Path(str(args.get("course_dir") or ".")).resolve()).replace("\\", "/")
course_path = Path(course_dir)
skill_dir = _resolve_skill_dir()
manifest = _read_manifest(course_path)

chapters = list(manifest["chapters"])
language = str(manifest["language"] or "fr").strip().lower()
style_pass = (
    bool(args["style_pass"])
    if "style_pass" in args and args["style_pass"] is not None
    else bool(manifest.get("style_pass", True))
)
if "build_standalone_chapters" in args and args["build_standalone_chapters"] is not None:
    build_standalone_chapters = bool(args["build_standalone_chapters"])
    standalone_cli_args = ["--standalone"] if build_standalone_chapters else ["--no-standalone"]
else:
    build_standalone_chapters = bool(manifest.get("build_standalone_chapters", True))
    standalone_cli_args = [] if build_standalone_chapters else ["--no-standalone"]
only_missing = bool(args.get("only_missing", False))

raw_diagram = args.get("diagram_skill_dir")
diagram_skill_dir = str(raw_diagram).replace("\\", "/").rstrip("/") if raw_diagram else None

raw_humanizer = args.get("humanizer_skill_path")
humanizer_skill_path = str(raw_humanizer).replace("\\", "/").rstrip("/") if raw_humanizer else None

requested_engine = str(args.get("latex_engine") or "auto").strip().lower()

phase("Stage 1 — Initialization (course_cli.py init)")
init_rc, init_report = run_cli(skill_dir, course_dir, "init", ["--engine", requested_engine])
if init_rc != 0 or init_report.get("status") != "ok":
    raise RuntimeError(f"course_cli.py init failed: {init_report}")

latex_engine = str(init_report.get("latex_engine", requested_engine))
playwright_available = (
    bool(args["playwright_available"])
    if "playwright_available" in args and args["playwright_available"] is not None
    else bool(init_report.get("playwright_available", False))
)
log(
    f"Init OK (language={language}, engine={latex_engine}, "
    f"playwright={playwright_available}, style_pass={style_pass}, "
    f"build_standalone_chapters={build_standalone_chapters})."
)


# ---------------------------------------------------------------------------
# JSON Schemas for workflow agents
# ---------------------------------------------------------------------------
CHAPTER_SCHEMA = {
    "type": "object",
    "properties": {
        "chapter_slug": {"type": "string"},
        "tex_path": {"type": "string"},
        "sol_path": {"type": "string"},
        "recap_path": {"type": "string"},
        "diagrams": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "spec_path": {"type": "string"},
                    "html_path": {"type": "string"},
                    "png_path": {"type": "string"},
                    "title": {"type": "string"},
                },
                "required": ["id", "spec_path", "html_path", "png_path", "title"],
            },
        },
    },
    "required": ["chapter_slug", "tex_path", "sol_path", "recap_path", "diagrams"],
}

BATCH_DIAGRAM_SCHEMA = {
    "type": "object",
    "properties": {
        "chapter_slug": {"type": "string"},
        "html_files": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": ["chapter_slug", "html_files", "notes"],
}

SYNTHESIS_SCHEMA = {
    "type": "object",
    "properties": {
        "synthesis_tex": {"type": "string"},
        "synthesis_sol_tex": {"type": "string"},
        "problem_count": {"type": "integer"},
    },
    "required": ["synthesis_tex", "synthesis_sol_tex", "problem_count"],
}

STYLE_SCHEMA = {
    "type": "object",
    "properties": {
        "target_id": {"type": "string"},
        "edited_files": {"type": "array", "items": {"type": "string"}},
        "mode": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["target_id", "edited_files", "mode", "summary"],
}

COHERENCE_SCHEMA = {
    "type": "object",
    "properties": {
        "edited_files": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": ["edited_files", "notes"],
}

FIX_SCHEMA = {
    "type": "object",
    "properties": {
        "edited_files": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["edited_files", "summary"],
}


# ---------------------------------------------------------------------------
# Stage 2: Sequential chapter drafting (`pipeline`)
# ---------------------------------------------------------------------------
phase("Stage 2 — Sequential chapter drafting")


def _prior_recaps(current_idx: int) -> list[str]:
    paths: list[str] = []
    for i in range(current_idx):
        num = int(chapters[i]["number"])
        paths.append(f"{course_dir}/recaps/ch{num:02d}-recap.md")
    return paths


async def draft_chapter(item: tuple[int, dict]) -> dict:
    idx, ch = item
    num = int(ch["number"])
    stem = _resolve_chapter_stem(ch)
    title = str(ch["title"])

    tex_path = f"{course_dir}/chapters/{stem}.tex"
    sol_path = f"{course_dir}/solutions/{stem}-sol.tex"
    recap_path = f"{course_dir}/recaps/ch{num:02d}-recap.md"

    if only_missing and Path(tex_path).is_file() and Path(sol_path).is_file() and Path(recap_path).is_file():
        log(f"Skipping existing chapter {stem} (only_missing=True).")
        return {
            "chapter_slug": stem,
            "tex_path": tex_path,
            "sol_path": sol_path,
            "recap_path": recap_path,
            "diagrams": [],
            "skipped": True,
        }

    prior_recaps = _prior_recaps(idx)
    prior_block = "\n".join(f"- `{p}`" for p in prior_recaps) if prior_recaps else "- (None: opening chapter.)"

    use_diagram_design = bool(diagram_skill_dir and playwright_available)
    if use_diagram_design:
        diagram_block = (
            f"- Visual policy: use inline `tikz`/`pgfplots` by default for math curves, compact trees, and simple flows.\n"
            f"- Only for complex schemas explicitly marked `diagram-design` in `syllabus.md` for chapter {num}: "
            f"insert `\\begin{{figure}}[htbp] ... \\includegraphics[width=0.92\\linewidth]{{figures/ch{num:02d}-figYY.png}} ... \\end{{figure}}` "
            f"in `{tex_path}`, write specs in `{course_dir}/figures/specs/ch{num:02d}-figYY.md`, and list them in `diagrams`."
        )
    else:
        diagram_block = (
            f"- `diagram-design` or Playwright is unavailable: draw ALL diagrams directly in `{tex_path}` using native `tikz`/`pgfplots` "
            "with the palette from `preamble.tex` (`InkColor`, `SlateColor`, `AccentColor`, `LinkColor`, `PaperTint`), keeping 4-9 nodes max per figure.\n"
            "- Return `diagrams: []`."
        )

    prompt = f"""Draft Chapter {num} ("{title}", stem `{stem}`) for the printable manual in `{course_dir}` (language: `{language}`).

## Required reading
1. `{skill_dir}/references/lesson-pedagogy.md`
2. `{skill_dir}/references/latex-style.md`
3. `{course_dir}/MISSION.md`
4. `{course_dir}/RESOURCES.md`
5. `{course_dir}/syllabus.md` (contract for Chapter {num})
6. `{course_dir}/GLOSSARY.md`
7. Prior chapter recaps:
{prior_block}

## Requirements
- Enforce all 7 evidence-based mechanisms for A4 paper from `lesson-pedagogy.md` (Ch2+ `reactivation`, `pretest` + `\\writezone`, `exemple` -> `exempleatrous` + `\\blankline`, `cascontrastif` + `\\contrastpair`, `stopexplique`, neutral-title `exercice` with Ch2+ interleaving + `\\metacogcheck`, `fichememo` + `\\metacogcheck`).
- Limit to 3-5 new notions, bind explanations tightly beside figures, and keep `GLOSSARY.md` canonical terms (never use `_À éviter_` terms).
- Write chapter LaTeX body to `{tex_path}` (no `\\documentclass` or `\\begin{{document}}`).
- Write all detailed solutions to `{sol_path}` (never inline below exercises).
- Write a concise 10-15 line recap to `{recap_path}`.
{diagram_block}

Call `finish` with `chapter_slug="{stem}"`, `tex_path`, `sol_path`, `recap_path`, and `diagrams`.
"""
    result = await agent(prompt=prompt, schema=CHAPTER_SCHEMA, role=f"Draft Ch{num:02d}", model="inherit")
    result["skipped"] = False
    return result


chapter_results = await pipeline(list(enumerate(chapters)), draft_chapter)
for res in chapter_results:
    log(f"Chapter {res['chapter_slug']} ready ({len(res['diagrams'])} complex diagram spec(s)).")


# ---------------------------------------------------------------------------
# Stage 3: Batched diagram-design generation (1 agent/chapter) + CLI export
# ---------------------------------------------------------------------------
phase("Stage 3 — Batched diagram-design & export-diagrams")
chapters_with_diagrams = [res for res in chapter_results if res.get("diagrams")]

if diagram_skill_dir and chapters_with_diagrams:
    log(f"Generating diagram-design HTML batches for {len(chapters_with_diagrams)} chapter(s) (1 agent per chapter).")

    def render_chapter_diagrams(ch_res: dict):
        stem = ch_res["chapter_slug"]
        diags = ch_res["diagrams"]
        spec_list = "\n".join(
            f"- `{d['id']}` ({d['title']}): spec=`{d['spec_path']}` -> html=`{d['html_path']}`"
            for d in diags
        )
        prompt = f"""Generate ALL `diagram-design` HTML+SVG source files for chapter `{stem}` in one batch.

## Required reading
1. `{diagram_skill_dir}/SKILL.md`
2. `{course_dir}/.diagram-design` (resolve `~/.diagram-design/profiles/default.md` via `references/profiles.md`)
3. Each specification file listed below and its matching `references/type-*.md` in `{diagram_skill_dir}/references/`.

## Chapter diagrams to produce
{spec_list}

## Instructions
- Produce every standalone HTML+SVG file at its exact `html_path` above without pausing for confirmation.
- Follow `diagram-design` density rules (4-9 nodes max, 4px grid, at most 2 accent nodes, no label overlaps).
- Optionally run `{diagram_skill_dir}/scripts/self_check.py` on generated HTML files; do NOT run PNG/SVG export yourself (the deterministic CLI exports all diagrams next).

Call `finish` with `chapter_slug="{stem}"`, `html_files`, and `notes`.
"""
        return agent(prompt=prompt, schema=BATCH_DIAGRAM_SCHEMA, role=f"Diagrams {stem}", model="inherit")

    await parallel(chapters_with_diagrams, render_chapter_diagrams)

    pw_flag = "on" if playwright_available else "off"
    exp_rc, exp_report = run_cli(
        skill_dir,
        course_dir,
        "export-diagrams",
        ["--diagram-skill-dir", diagram_skill_dir, "--playwright", pw_flag],
    )
    if exp_rc != 0:
        log(f"export-diagrams reported errors: {exp_report.get('errors')}")
    else:
        log(f"export-diagrams OK ({len(exp_report.get('figures', []))} file(s), format={exp_report.get('format')}).")
else:
    log("No batched diagram-design calls needed (native TikZ/PGFPlots or no complex specs).")


# ---------------------------------------------------------------------------
# Stage 4: Lightweight Interleaved Synthesis Appendix (`appendix-synthesis.tex`)
# ---------------------------------------------------------------------------
phase("Stage 4 — Interleaved Synthesis Appendix")
all_recap_paths = "\n".join(
    f"- `{course_dir}/recaps/ch{int(ch['number']):02d}-recap.md`"
    for ch in chapters
)
synthesis_tex_path = f"{course_dir}/appendix-synthesis.tex"
synthesis_sol_path = f"{course_dir}/solutions/synthesis-sol.tex"

synthesis_prompt = f"""Create the **Annexe de synthèse entrelacée** (`{synthesis_tex_path}`) and its solutions (`{synthesis_sol_path}`) for `{course_dir}` (language: `{language}`).

## Read ONLY these files (never read full chapters)
1. `{skill_dir}/references/lesson-pedagogy.md` (Section 3)
2. `{skill_dir}/references/latex-style.md` (Section 4)
3. `{course_dir}/MISSION.md`
4. `{course_dir}/GLOSSARY.md`
5. Chapter recaps:
{all_recap_paths}

## Requirements
- Write `{synthesis_tex_path}` starting with localized `\\chapter*{{...}}`, `\\addcontentsline{{toc}}{{chapter}}{{...}}`, and `\\markboth{{...}}{{...}}` (no `\\documentclass` or `\\begin{{document}}`).
- Include 4 to 6 cross-chapter problems using `\\begin{{synthese}}[Neutral Title] ... \\metacogcheck \\end{{synthese}}` (dedicated synthesis counter `S1..Sk` with ZERO chapter numbers or method hints).
- Write detailed solutions (including how to recognize which method applies) in `{synthesis_sol_path}` using `\\subsection*{{...}}` (no `\\chapter`).
- Respect `GLOSSARY.md` canonical terms strictly.

Call `finish` with `synthesis_tex="{synthesis_tex_path}"`, `synthesis_sol_tex="{synthesis_sol_path}"`, and `problem_count`.
"""
synthesis_res = await agent(
    prompt=synthesis_prompt,
    schema=SYNTHESIS_SCHEMA,
    role="Synthesis Appendix",
    model="inherit",
)
log(f"Synthesis appendix ready ({synthesis_res['problem_count']} cross-chapter problems).")


# ---------------------------------------------------------------------------
# Stage 5: Conditional `style_pass` (`parallel`)
# ---------------------------------------------------------------------------
if style_pass:
    phase("Stage 5 — Style pass (humanizer or standalone)")
    style_mode = "humanizer" if humanizer_skill_path else "standalone-checklist"
    style_targets: list[tuple[str, list[str]]] = [
        (res["chapter_slug"], [res["tex_path"], res["sol_path"]])
        for res in chapter_results
        if not res.get("skipped")
    ]
    style_targets.append(("appendix-synthesis", [synthesis_tex_path, synthesis_sol_path]))

    def polish_target(item: tuple[str, list[str]]):
        target_id, files = item
        files_block = "\n".join(f"- `{f}`" for f in files)
        guide_block = (
            f"1. `{humanizer_skill_path}` (apply in **File mode**)\n"
            f"2. `{skill_dir}/references/voice-sample.md`\n"
            f"3. `{course_dir}/GLOSSARY.md`"
            if humanizer_skill_path
            else f"1. `{skill_dir}/references/voice-sample.md` (execute all 4 steps of Section 4)\n2. `{course_dir}/GLOSSARY.md`"
        )
        prompt = f"""Apply the style pass (`{style_mode}`) in place for `{target_id}` (language: `{language}`).

## Required reading
{guide_block}

## Files to edit in place
{files_block}

## Rules
- Edit prose only to match the target voice sample and remove AI writing tells.
- Strictly preserve all LaTeX commands/macros (`\\writezone`, `\\blankline`, `\\contrastpair`, `\\metacogcheck`, `\\label`, `\\ref`, `\\includegraphics`), math, `lstlisting`/`verbatim`, `tabular`, brace balance, and `GLOSSARY.md` canonical terms.

Call `finish` with `target_id="{target_id}"`, `edited_files`, `mode="{style_mode}"`, and `summary`.
"""
        return agent(prompt=prompt, schema=STYLE_SCHEMA, role=f"Style {target_id}", model="inherit")

    style_results = await parallel(style_targets, polish_target)
    log(f"Style pass ({style_mode}) finished on {len(style_results)} target group(s).")
else:
    log("Stage 5 skipped (style_pass=false).")


# ---------------------------------------------------------------------------
# Stage 6: Micro-coherence pass (recaps + ~25-line opening/closing boundaries)
# ---------------------------------------------------------------------------
phase("Stage 6 — Micro-coherence (recaps and transitions only)")
if len(chapters) > 1:
    transition_blocks: list[str] = []
    for idx in range(len(chapters) - 1):
        ch_a = chapters[idx]
        ch_b = chapters[idx + 1]
        stem_a = _resolve_chapter_stem(ch_a)
        stem_b = _resolve_chapter_stem(ch_b)
        path_a = course_path / "chapters" / f"{stem_a}.tex"
        path_b = course_path / "chapters" / f"{stem_b}.tex"
        tail_a = _read_boundary_window(path_a, head=False, lines_count=TRANSITION_WINDOW_LINES)
        head_b = _read_boundary_window(path_b, head=True, lines_count=TRANSITION_WINDOW_LINES)
        transition_blocks.append(
            f"### Transition Ch{int(ch_a['number']):02d} (`chapters/{stem_a}.tex` last {TRANSITION_WINDOW_LINES} lines) "
            f"-> Ch{int(ch_b['number']):02d} (`chapters/{stem_b}.tex` first {TRANSITION_WINDOW_LINES} lines)\n"
            f"```latex\n{tail_a}\n```\n->\n```latex\n{head_b}\n```"
        )
    transitions_text = "\n\n".join(transition_blocks)
    coherence_prompt = f"""Perform a lightweight inter-chapter micro-coherence pass for `{course_dir}`.

## Scope constraint (critical for token efficiency)
Read ONLY `{course_dir}/GLOSSARY.md`, the short files in `{course_dir}/recaps/`, and the boundary transition windows below. Never load full chapters into context.

## Chapter recaps
{all_recap_paths}

## Consecutive chapter boundary windows ({TRANSITION_WINDOW_LINES} lines each)
{transitions_text}

## Task
- Smooth any abrupt transition between the closing of chapter i and opening of chapter i+1, and align any inconsistent notation or terminology with `GLOSSARY.md` by editing ONLY the opening/closing ~25-line boundary of the relevant chapter file(s).

Call `finish` with `edited_files` and `notes`.
"""
    coherence_res = await agent(
        prompt=coherence_prompt,
        schema=COHERENCE_SCHEMA,
        role="Micro-coherence",
        model="inherit",
    )
    log(f"Micro-coherence finished: {len(coherence_res['edited_files'])} boundary edit(s).")
else:
    log("Single-chapter course: no inter-chapter transitions to smooth.")


# ---------------------------------------------------------------------------
# Stage 7 & 8: Deterministic assemble + verify + compile & conditional fix
# ---------------------------------------------------------------------------
phase("Stage 7 — Deterministic assemble, verify, and compile")


async def run_conditional_fix(stage_name: str, report: dict) -> None:
    fix_prompt = f"""Fix the LaTeX / structural issues reported by `course_cli.py {stage_name}` in `{course_dir}`.

## Reported diagnostic JSON
```json
{json.dumps(report, ensure_ascii=False, indent=2)}
```

## Instructions
- Inspect ONLY the affected file(s) and line(s) named in the diagnostic above (plus `{course_dir}/GLOSSARY.md` if `forbidden_glossary_term` appears).
- Fix every reported anomaly/error cleanly while preserving `preamble.tex` macros and `GLOSSARY.md` canonical terms.
- Do not run `assemble` or `compile` yourself; the workflow re-runs `verify`, `assemble`, and `compile` deterministically after you finish.

Call `finish` with `edited_files` and `summary`.
"""
    fix_res = await agent(prompt=fix_prompt, schema=FIX_SCHEMA, role=f"LaTeX Fix ({stage_name})", model="inherit")
    log(f"Conditional fix ({stage_name}) applied to {len(fix_res['edited_files'])} file(s): {fix_res['summary']}")


asm_rc, asm_report = run_cli(skill_dir, course_dir, "assemble", standalone_cli_args)
if asm_rc != 0:
    raise RuntimeError(f"course_cli.py assemble failed: {asm_report}")

ver_rc, ver_report = run_cli(skill_dir, course_dir, "verify")
for attempt in range(MAX_FIX_ATTEMPTS):
    if ver_rc == 0:
        break
    phase(f"Stage 8 — Conditional LaTeX fix after verify (attempt {attempt + 1})")
    await run_conditional_fix("verify", ver_report)
    asm_rc, asm_report = run_cli(skill_dir, course_dir, "assemble", standalone_cli_args)
    ver_rc, ver_report = run_cli(skill_dir, course_dir, "verify")

if ver_rc != 0:
    raise RuntimeError(f"course_cli.py verify still failing after {MAX_FIX_ATTEMPTS} fix attempts: {ver_report}")

comp_rc, comp_report = run_cli(skill_dir, course_dir, "compile", ["--engine", latex_engine, *standalone_cli_args])
for attempt in range(MAX_FIX_ATTEMPTS):
    if comp_rc == 0:
        break
    phase(f"Stage 8 — Conditional LaTeX fix after compile (attempt {attempt + 1})")
    await run_conditional_fix("compile", comp_report)
    ver_rc, ver_report = run_cli(skill_dir, course_dir, "verify")
    asm_rc, asm_report = run_cli(skill_dir, course_dir, "assemble", standalone_cli_args)
    comp_rc, comp_report = run_cli(skill_dir, course_dir, "compile", ["--engine", latex_engine, *standalone_cli_args])

if comp_rc != 0:
    raise RuntimeError(f"course_cli.py compile still failing after {MAX_FIX_ATTEMPTS} fix attempts: {comp_report}")

if comp_report.get("pdf_path"):
    msg = (
        f"Manual compiled ({comp_report['engine_used']}): {comp_report['pdf_path']} "
        f"({comp_report.get('page_count', 0)} pages, {len(chapters)} chapters, "
        f"{len(comp_report.get('standalone_pdfs', []))} standalone PDF(s))."
    )
else:
    msg = (
        f"LaTeX sources verified and assembled in {course_dir} ({len(chapters)} chapters). "
        f"See {comp_report.get('build_md', f'{course_dir}/BUILD.md')} for local or Overleaf compilation."
    )

log(msg)
print(msg)
