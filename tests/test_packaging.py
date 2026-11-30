"""Black-box packaging and contract tests for the multi-skills repository."""

from __future__ import annotations

import ast
import json
from pathlib import Path
import re
import subprocess
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
FRAMING_SKILL_DIR = SKILLS_DIR / "professor-teach-me-something"
FRAMING_SKILL_MD = FRAMING_SKILL_DIR / "SKILL.md"
INTERVIEW_MD = FRAMING_SKILL_DIR / "references" / "interview.md"
SYLLABUS_CONTRACT_MD = FRAMING_SKILL_DIR / "references" / "syllabus-contract.md"

WRITE_SKILL_DIR = SKILLS_DIR / "professor-write-it"
WRITE_SKILL_MD = WRITE_SKILL_DIR / "SKILL.md"
LESSON_PEDAGOGY_MD = WRITE_SKILL_DIR / "references" / "lesson-pedagogy.md"
LATEX_STYLE_MD = WRITE_SKILL_DIR / "references" / "latex-style.md"
VOICE_SAMPLE_MD = WRITE_SKILL_DIR / "references" / "voice-sample.md"
BUILD_COURSE_PY = WRITE_SKILL_DIR / "scripts" / "build_course.py"
COURSE_CLI_PY = WRITE_SKILL_DIR / "scripts" / "course_cli.py"


def parse_frontmatter(markdown_text: str) -> dict[str, object]:
    """Parse simple YAML frontmatter from a SKILL.md file using stdlib only."""
    lines = markdown_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")

    end_index = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_index = idx
            break
    if end_index is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")

    data: dict[str, object] = {}
    i = 1
    while i < end_index:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            raise ValueError(f"Invalid YAML frontmatter line: {line!r}")

        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()

        if val in (">-", "|", ">", "|-"):
            folded_lines: list[str] = []
            i += 1
            while i < end_index and (lines[i].startswith("  ") or not lines[i].strip()):
                folded_lines.append(lines[i].strip())
                i += 1
            data[key] = " ".join(part for part in folded_lines if part)
            continue

        if val == "true":
            data[key] = True
        elif val == "false":
            data[key] = False
        elif (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            data[key] = val[1:-1]
        else:
            data[key] = val
        i += 1

    return data


def iter_skill_markdown_files(skill_dir: Path) -> list[Path]:
    """Return all Markdown files inside a skill directory."""
    return sorted(skill_dir.rglob("*.md"))


class TestFramingSkillPackaging(unittest.TestCase):
    """Contract tests for skills/professor-teach-me-something."""

    def test_skill_files_exist(self) -> None:
        self.assertTrue(FRAMING_SKILL_MD.is_file(), f"Missing {FRAMING_SKILL_MD}")
        self.assertTrue(INTERVIEW_MD.is_file(), f"Missing {INTERVIEW_MD}")
        self.assertTrue(SYLLABUS_CONTRACT_MD.is_file(), f"Missing {SYLLABUS_CONTRACT_MD}")

    def test_frontmatter_is_valid_and_user_invoked(self) -> None:
        text = FRAMING_SKILL_MD.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)

        self.assertEqual(fm.get("name"), "professor-teach-me-something")
        self.assertIs(
            fm.get("disable-model-invocation"),
            True,
            "Framing skill must set disable-model-invocation: true",
        )

        description = fm.get("description")
        self.assertIsInstance(description, str)
        assert isinstance(description, str)
        self.assertTrue(description.strip(), "Description must not be empty")
        self.assertLessEqual(
            len(description),
            200,
            "Human-facing description for disable-model-invocation: true must be concise",
        )
        lowered = description.lower()
        for trigger_phrase in ("activer avec", "use when", "lorsque l'utilisateur"):
            self.assertNotIn(
                trigger_phrase,
                lowered,
                f"User-invoked skill description should strip model trigger phrase {trigger_phrase!r}",
            )

    def test_internal_references_exist_in_skill_directory(self) -> None:
        ref_pattern = re.compile(r"`((?:references|resources|scripts)/[^`\s]+)`")
        md_files = iter_skill_markdown_files(FRAMING_SKILL_DIR)
        self.assertTrue(md_files, "Expected markdown files inside framing skill directory")
        concrete_refs_found = 0
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            for match in ref_pattern.finditer(content):
                rel_path = match.group(1)
                if "..." in rel_path:
                    continue
                concrete_refs_found += 1
                target = FRAMING_SKILL_DIR / rel_path
                self.assertTrue(
                    target.exists(),
                    f"{md_file.relative_to(REPO_ROOT)} references missing path {rel_path}",
                )
        self.assertGreaterEqual(
            concrete_refs_found,
            2,
            "Expected concrete internal references to interview.md and syllabus-contract.md",
        )

    def test_zero_build_plumbing_in_framing_skill(self) -> None:
        forbidden_tokens = [
            "preamble.tex",
            "chapter-standalone.tex",
            "lualatex",
            "xelatex",
            "pdflatex",
            "tectonic",
            "playwright",
            "humanizer",
            "build_course.py",
            ".diagram-design",
            "figures/",
            "solutions/",
            "recaps/",
            "chapters/",
        ]
        md_files = iter_skill_markdown_files(FRAMING_SKILL_DIR)
        self.assertTrue(md_files, "Expected markdown files inside framing skill directory")
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            lowered = content.lower()
            for token in forbidden_tokens:
                self.assertNotIn(
                    token.lower(),
                    lowered,
                    f"Build plumbing token {token!r} must not appear in {md_file.relative_to(REPO_ROOT)}",
                )

    def test_no_hardcoded_model_names_or_tiers(self) -> None:
        forbidden_patterns = [
            r"\bclaude-[a-z0-9.-]+",
            r"\bgpt-[a-z0-9.-]+",
            r"\bgemini-[a-z0-9.-]+",
            r"\b(?:sonnet|opus|haiku)\b",
            r"\bo1-(?:mini|preview)\b",
            r"\bo3-(?:mini|pro)\b",
            r"\bllama-[0-9]",
        ]
        combined = re.compile("|".join(forbidden_patterns), re.IGNORECASE)
        md_files = iter_skill_markdown_files(FRAMING_SKILL_DIR)
        self.assertTrue(md_files, "Expected markdown files inside framing skill directory")
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            match = combined.search(content)
            if match is not None:
                self.fail(
                    f"Hardcoded model name/tier {match.group(0)!r} found in {md_file.relative_to(REPO_ROOT)}"
                )

    def test_syllabus_contract_documents_course_json_schema(self) -> None:
        contract = SYLLABUS_CONTRACT_MD.read_text(encoding="utf-8")
        self.assertIn("course.json", contract)

        # Extract JSON fenced blocks and confirm one matches the canonical course.json schema
        json_blocks = re.findall(r"```json\s*\n(.*?)\n```", contract, re.DOTALL)
        self.assertTrue(json_blocks, "syllabus-contract.md must contain a ```json example for course.json")

        parsed_examples = [json.loads(block) for block in json_blocks]
        expected_keys = {
            "title",
            "goal",
            "language",
            "chapters",
            "style_pass",
            "build_standalone_chapters",
        }
        matching = [ex for ex in parsed_examples if isinstance(ex, dict) and expected_keys.issubset(ex.keys())]
        self.assertTrue(
            matching,
            f"No JSON block in syllabus-contract.md contains all required course.json keys: {sorted(expected_keys)}",
        )
        manifest = matching[0]
        self.assertIn(manifest["language"], ("fr", "en"))
        self.assertIs(manifest["style_pass"], True)
        self.assertIs(manifest["build_standalone_chapters"], True)
        self.assertIsInstance(manifest["chapters"], list)
        self.assertGreaterEqual(len(manifest["chapters"]), 1)
        chapter_entry = manifest["chapters"][0]
        self.assertEqual(set(chapter_entry.keys()), {"number", "slug", "title"})
        self.assertIsInstance(chapter_entry["number"], int)

    def test_syllabus_contract_plans_seven_mechanisms_and_visual_split(self) -> None:
        contract = SYLLABUS_CONTRACT_MD.read_text(encoding="utf-8")
        required_elements = [
            "Notions à réactiver",
            "Pré-test",
            "Échec productif",
            "Exemples résolus",
            "effacement progressif",
            "Cas contrastif",
            "Stop & Explique",
            "Annexe de synthèse entrelacée",
            "Grille de révision espacée",
            "calibration métacognitive",
            "TikZ",
            "PGFPlots",
            "diagram-design",
        ]
        lowered = contract.lower()
        for element in required_elements:
            self.assertIn(
                element.lower(),
                lowered,
                f"syllabus-contract.md must explicitly plan {element!r}",
            )

    def test_handoff_block_and_inline_validation_present(self) -> None:
        skill_text = FRAMING_SKILL_MD.read_text(encoding="utf-8")
        contract_text = SYLLABUS_CONTRACT_MD.read_text(encoding="utf-8")
        combined = f"{skill_text}\n{contract_text}"

        self.assertIn("/professor-write-it", combined)
        self.assertIn("course.json", skill_text)
        self.assertIn("nouveau terminal", combined.lower())
        self.assertIn("modèle plus léger", combined.lower())


class TestProductionSkillPackaging(unittest.TestCase):
    """Contract tests for skills/professor-write-it."""

    def test_production_skill_md_frontmatter_and_contract(self) -> None:
        self.assertTrue(WRITE_SKILL_MD.is_file(), f"Missing {WRITE_SKILL_MD}")
        text = WRITE_SKILL_MD.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)

        self.assertEqual(fm.get("name"), "professor-write-it")
        self.assertIs(
            fm.get("disable-model-invocation"),
            True,
            "Production skill must set disable-model-invocation: true",
        )

        description = fm.get("description")
        self.assertIsInstance(description, str)
        assert isinstance(description, str)
        self.assertTrue(description.strip(), "Description must not be empty")
        self.assertLessEqual(
            len(description),
            200,
            "Human-facing description for disable-model-invocation: true must be concise",
        )
        lowered_desc = description.lower()
        for trigger_phrase in ("activer avec", "use when", "lorsque l'utilisateur"):
            self.assertNotIn(
                trigger_phrase,
                lowered_desc,
                f"User-invoked skill description should strip model trigger phrase {trigger_phrase!r}",
            )

        lowered = text.lower()
        for expected in (
            "course.json",
            "/professor-teach-me-something",
            "style_pass",
            "diagram-design",
            "humanizer",
            "course_cli.py init",
            "run_workflow",
            "build_course.py",
            "invoke_subagent",
            "inherit",
        ):
            self.assertIn(expected.lower(), lowered, f"SKILL.md must document {expected!r}")

        # Must cover sequential fallback, bonus chapter addition, and conditional LaTeX fix
        self.assertTrue(
            "séquentiel" in lowered or "sequential" in lowered,
            "SKILL.md must document sequential single-context fallback",
        )
        self.assertTrue(
            "bonus" in lowered or "ajout" in lowered,
            "SKILL.md must support adding a new/bonus chapter later",
        )
        self.assertTrue(
            "verify" in lowered and "assemble" in lowered and "compile" in lowered,
            "SKILL.md must delegate verify, assemble, and compile to course_cli.py",
        )
        # Progressive disclosure: voice-sample.md must only be disclosed conditionally inside style_pass
        before_stage_4 = text.split("Passe style", 1)[0]
        self.assertNotIn("voice-sample.md", before_stage_4)

    def test_lesson_pedagogy_covers_seven_mechanisms_and_hybrid_diagrams(self) -> None:
        self.assertTrue(LESSON_PEDAGOGY_MD.is_file(), f"Missing {LESSON_PEDAGOGY_MD}")
        text = LESSON_PEDAGOGY_MD.read_text(encoding="utf-8")
        lowered = text.lower()

        required_tokens = [
            "reactivation",
            "n-1",
            "n-2",
            "n-4",
            "pretest",
            r"\writezone",
            "exemple",
            "exempleatrous",
            r"\blankline",
            "cascontrastif",
            r"\contrastpair",
            "stopexplique",
            r"\metacogcheck",
            "grille de révision espacée",
            "j+1",
            "j+3",
            "j+7",
            "j+21",
            "3 à 5",
            "double codage",
            "recaps/ch{nn}-recap.md",
            "10 à 15",
            "solutions/ch{nn}-{slug}-sol.tex",
            "appendix-synthesis.tex",
            "solutions/synthesis-sol.tex",
            "synthese",
            "tikz",
            "pgfplots",
            "diagram-design",
            "export-diagrams",
            "figures/specs/ch{nn}-fig{yy}.md",
        ]
        for token in required_tokens:
            self.assertIn(token, lowered, f"lesson-pedagogy.md must document {token!r}")

        # Must specify 1 batched call per chapter (never 1 agent per diagram)
        self.assertTrue(
            "par chapitre" in lowered and ("groupé" in lowered or "lot" in lowered),
            "lesson-pedagogy.md must mandate one batched diagram-design call per chapter",
        )

    def test_latex_style_documents_preamble_environments_macros_and_layout(self) -> None:
        self.assertTrue(LATEX_STYLE_MD.is_file(), f"Missing {LATEX_STYLE_MD}")
        text = LATEX_STYLE_MD.read_text(encoding="utf-8")
        lowered = text.lower()

        required_symbols = [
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
            r"\contrastpair",
            "stopexplique",
            r"\metacogcheck",
            "booktabs",
            "enumitem",
            "appendix-synthesis.tex",
            "solutions/synthesis-sol.tex",
            "course_cli.py",
            "lualatex",
            "xelatex",
            "pdflatex",
            "tectonic",
            "build.md",
        ]
        for sym in required_symbols:
            self.assertIn(sym.lower(), lowered, f"latex-style.md must document {sym!r}")

        self.assertTrue(
            "`fr`" in lowered and "`en`" in lowered,
            "latex-style.md must document fr/en localization",
        )

    def test_voice_sample_documents_style_pass_and_latex_preservation(self) -> None:
        self.assertTrue(VOICE_SAMPLE_MD.is_file(), f"Missing {VOICE_SAMPLE_MD}")
        text = VOICE_SAMPLE_MD.read_text(encoding="utf-8")
        lowered = text.lower()

        for expected in (
            "humanizer",
            "file mode",
            "glossary.md",
            "appendix-synthesis.tex",
            "solutions/synthesis-sol.tex",
            "style_pass",
            "lstlisting",
            "verbatim",
        ):
            self.assertIn(expected, lowered, f"voice-sample.md must document {expected!r}")

        # 4-step standalone procedure
        for step_num in ("1.", "2.", "3.", "4."):
            self.assertIn(step_num, text, f"voice-sample.md must include step {step_num} of standalone procedure")

    def test_production_skill_preserves_strict_partition(self) -> None:
        md_files = iter_skill_markdown_files(WRITE_SKILL_DIR)
        self.assertTrue(md_files)
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            self.assertNotIn("❓ **Q1**", content, f"Framing interview leaked into {md_file.name}")
            self.assertNotIn(
                "## Savoir (Sources primaires)",
                content,
                f"RESOURCES.md contract template leaked into {md_file.name}",
            )

    def test_production_internal_references_exist_in_skill_directory(self) -> None:
        ref_pattern = re.compile(r"`((?:references|resources|scripts)/[^`\s]+)`")
        md_files = iter_skill_markdown_files(WRITE_SKILL_DIR)
        self.assertTrue(md_files)
        concrete_refs_found = 0
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            for match in ref_pattern.finditer(content):
                rel_path = match.group(1)
                if "..." in rel_path or "{" in rel_path or "*" in rel_path:
                    continue
                concrete_refs_found += 1
                target = WRITE_SKILL_DIR / rel_path
                self.assertTrue(
                    target.exists(),
                    f"{md_file.relative_to(REPO_ROOT)} references missing path {rel_path}",
                )
        self.assertGreaterEqual(
            concrete_refs_found,
            6,
            "Expected concrete internal references to guides, preamble templates, and scripts",
        )

    def test_production_no_hardcoded_model_names_or_tiers(self) -> None:
        forbidden_patterns = [
            r"\bclaude-[a-z0-9.-]+",
            r"\bgpt-[a-z0-9.-]+",
            r"\bgemini-[a-z0-9.-]+",
            r"\b(?:sonnet|opus|haiku)\b",
            r"\bo1-(?:mini|preview)\b",
            r"\bo3-(?:mini|pro)\b",
            r"\bllama-[0-9]",
            r"\bflash_lite\b",
            r"""model\s*=\s*["'](?:flash|pro|lite|mini|fast|heavy)["']""",
        ]
        combined = re.compile("|".join(forbidden_patterns), re.IGNORECASE)
        files = sorted(
            [p for p in WRITE_SKILL_DIR.rglob("*") if p.is_file() and p.suffix in (".md", ".py")]
        )
        self.assertTrue(files)
        for path in files:
            content = path.read_text(encoding="utf-8")
            match = combined.search(content)
            if match is not None:
                self.fail(
                    f"Hardcoded model name/tier {match.group(0)!r} found in {path.relative_to(REPO_ROOT)}"
                )

        # Also inspect AST of build_course.py to ensure every agent(..., model=...) uses "inherit"
        self.assertTrue(BUILD_COURSE_PY.is_file(), f"Missing {BUILD_COURSE_PY}")
        tree = ast.parse(BUILD_COURSE_PY.read_text(encoding="utf-8"), filename=str(BUILD_COURSE_PY))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "agent":
                for kw in node.keywords:
                    if kw.arg == "model":
                        self.assertIsInstance(
                            kw.value,
                            ast.Constant,
                            "agent(model=...) must be literal 'inherit' if specified",
                        )
                        self.assertEqual(
                            kw.value.value,
                            "inherit",
                            f"agent(model=...) must be 'inherit', got {kw.value.value!r}",
                        )

    def test_build_course_ast_and_orchestration_contract(self) -> None:
        self.assertTrue(BUILD_COURSE_PY.is_file(), f"Missing {BUILD_COURSE_PY}")
        source = BUILD_COURSE_PY.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(BUILD_COURSE_PY))

        call_names: set[str] = set()
        parallel_calls: list[ast.Call] = []
        uses_subprocess_run = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    call_names.add(node.func.id)
                    if node.func.id == "parallel":
                        parallel_calls.append(node)
                elif isinstance(node.func, ast.Attribute):
                    call_names.add(node.func.attr)
                    if (
                        isinstance(node.func.value, ast.Name)
                        and node.func.value.id == "subprocess"
                        and node.func.attr == "run"
                    ):
                        uses_subprocess_run = True

        for required_primitive in ("phase", "log", "agent", "parallel", "pipeline"):
            self.assertIn(
                required_primitive,
                call_names,
                f"build_course.py must use run_workflow primitive {required_primitive!r}",
            )
        self.assertTrue(uses_subprocess_run, "build_course.py must invoke course_cli.py via subprocess.run")

        # Must invoke all 5 deterministic course_cli.py subcommands
        for subcmd in ("init", "export-diagrams", "verify", "assemble", "compile"):
            self.assertIn(subcmd, source, f"build_course.py must invoke course_cli.py {subcmd!r}")

        # Must NEVER fan out parallel over individual diagrams (only over chapters)
        self.assertNotIn("all_diagrams", source, "build_course.py must not fan out per-diagram")
        for p_call in parallel_calls:
            if p_call.args:
                arg_src = ast.unparse(p_call.args[0]).lower()
                self.assertNotIn(
                    "diagram",
                    arg_src.replace("chapters_with_diagrams", "chapters"),
                    f"parallel() must batch per chapter, not per diagram: {ast.unparse(p_call)}",
                )

        # Must include synthesis appendix, conditional style_pass, recap/transition-only micro-coherence,
        # and conditional LaTeX fix agent
        for required_token in (
            "appendix-synthesis.tex",
            "solutions/synthesis-sol.tex",
            "style_pass",
            "recaps",
            "verify",
            "compile",
        ):
            self.assertIn(required_token, source, f"build_course.py must handle {required_token!r}")

        # Micro-coherence must read boundary windows (not full chapters)
        self.assertTrue(
            "25" in source and "transition" in source.lower(),
            "build_course.py micro-coherence pass must read only recaps and ~25-line chapter boundaries",
        )

        # Config parity: course.json is the single source of truth for chapters/language,
        # and build_standalone_chapters overrides forward --no-standalone to course_cli.py
        self.assertNotIn('args.get("chapters")', source)
        self.assertNotIn('args.get("language")', source)
        self.assertIn("--no-standalone", source)
        self.assertIn("synthese", source)

    def test_manifest_schema_parity_between_skills(self) -> None:
        contract = SYLLABUS_CONTRACT_MD.read_text(encoding="utf-8")
        json_blocks = re.findall(r"```json\s*\n(.*?)\n```", contract, re.DOTALL)
        manifest_example = next(
            json.loads(b)
            for b in json_blocks
            if isinstance(json.loads(b), dict) and "chapters" in json.loads(b)
        )
        manifest_keys = set(manifest_example.keys())
        chapter_keys = set(manifest_example["chapters"][0].keys())

        cli_source = COURSE_CLI_PY.read_text(encoding="utf-8")
        build_source = BUILD_COURSE_PY.read_text(encoding="utf-8")
        skill_source = WRITE_SKILL_MD.read_text(encoding="utf-8")

        for key in manifest_keys:
            self.assertIn(key, cli_source, f"course_cli.py missing manifest key {key!r}")
            self.assertIn(key, build_source, f"build_course.py missing manifest key {key!r}")
            self.assertIn(key, skill_source, f"professor-write-it SKILL.md missing manifest key {key!r}")

        for ch_key in chapter_keys:
            self.assertIn(ch_key, cli_source, f"course_cli.py missing chapter key {ch_key!r}")
            self.assertIn(ch_key, build_source, f"build_course.py missing chapter key {ch_key!r}")


class TestRepositoryFinalLayoutAndReadme(unittest.TestCase):
    """Final multi-skills repository hygiene, gitignore, and README contract tests."""

    def test_no_legacy_root_skill_or_directories(self) -> None:
        self.assertFalse(
            (REPO_ROOT / "SKILL.md").exists(),
            "Legacy root SKILL.md must be removed so npx skills add discovers skills/* cleanly",
        )
        for legacy_dir in ("references", "resources", "scripts"):
            self.assertFalse(
                (REPO_ROOT / legacy_dir).exists(),
                f"Legacy root directory {legacy_dir}/ must be removed",
            )

    def test_skills_directory_contains_exact_two_skills(self) -> None:
        self.assertTrue(SKILLS_DIR.is_dir(), "skills/ directory must exist")
        skill_dirs = [p.name for p in sorted(SKILLS_DIR.iterdir()) if p.is_dir()]
        self.assertEqual(
            skill_dirs,
            ["professor-teach-me-something", "professor-write-it"],
        )
        stray_files = [p.name for p in SKILLS_DIR.iterdir() if p.is_file()]
        self.assertEqual(stray_files, [], f"Unexpected stray files in skills/: {stray_files}")

    def test_gitignore_protects_local_adrs_and_untracked(self) -> None:
        gitignore = REPO_ROOT / ".gitignore"
        self.assertTrue(gitignore.is_file(), ".gitignore must exist")
        lines = [line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()]
        self.assertIn("docs/adr/", lines, ".gitignore must ignore docs/adr/")

        if (REPO_ROOT / ".git").exists():
            proc = subprocess.run(
                ["git", "ls-files", "docs/adr/"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(
                proc.stdout.strip(),
                "",
                f"docs/adr/ must not be tracked by git, found: {proc.stdout}",
            )

    def test_readme_covers_two_skills_workflow_mechanisms_tokens_and_fallbacks(self) -> None:
        readme_path = REPO_ROOT / "README.md"
        self.assertTrue(readme_path.is_file(), "README.md must exist")
        readme = readme_path.read_text(encoding="utf-8")
        lowered = readme.lower()

        required_tokens = [
            # Two-skill split & Dossier de cours
            "professor-teach-me-something",
            "professor-write-it",
            "skill de cadrage",
            "skill de production",
            "dossier de cours",
            "mission.md",
            "resources.md",
            "syllabus.md",
            "glossary.md",
            "course.json",
            # Two-terminal workflow & CLI examples
            "/professor-teach-me-something",
            "/professor-write-it",
            "style_pass",
            "main.pdf",
            "-standalone.pdf",
            # Multi-skills npx & manual install
            "npx skills add poulettendre/professor-teach-me-something",
            "--skill professor-teach-me-something",
            "--skill professor-write-it",
            "-g",
            ".agents/skills/",
            "antigravity",
            "claude code",
            "codex",
            "cursor",
            # 7 evidence-based mechanisms & paper guide
            "rappel de réactivation",
            "pré-test",
            "échec productif",
            "effacement progressif",
            "cas contrastif",
            "stop & explique",
            "annexe de synthèse entrelacée",
            "grille de révision espacée",
            "j+1",
            "j+3",
            "j+7",
            "j+21",
            "su",
            "hésité",
            "à revoir",
            # Token-saving architecture
            "course_cli.py",
            "0 token",
            "init",
            "export-diagrams",
            "verify",
            "assemble",
            "compile",
            "tikz",
            "pgfplots",
            "diagram-design",
            "recaps/",
            "disable-model-invocation: true",
            "inherit",
            # Optional dependencies & fallbacks
            "lualatex",
            "xelatex",
            "pdflatex",
            "tectonic",
            "build.md",
            "overleaf",
            "playwright",
            "@3x",
            "svg",
            "humanizer",
            "file mode",
            "voice-sample.md",
            "run_workflow",
            # Credits & license
            "crédits",
            "mit",
        ]
        for token in required_tokens:
            self.assertIn(token, lowered, f"README.md must document {token!r}")

        # Must respect GLOSSARY.md canonical term 'Dossier de cours' (never 'projet .tex')
        self.assertNotIn("projet `.tex`", lowered)
        self.assertNotIn("le projet `.tex`", lowered)

    def test_readme_has_no_broken_local_links_or_stale_root_paths(self) -> None:
        readme_path = REPO_ROOT / "README.md"
        readme = readme_path.read_text(encoding="utf-8")

        link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for match in link_pattern.finditer(readme):
            raw_target = match.group(1).strip()
            if raw_target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target_no_anchor = raw_target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = REPO_ROOT / target_no_anchor
            self.assertTrue(
                resolved.exists(),
                f"README.md contains broken local link {raw_target!r}",
            )

        # Ensure README does not point to deleted root paths like `references/voice-sample.md`
        stale_root_ref = re.compile(
            r"(?<![a-z0-9_/-])`(?:references|resources|scripts)/[^`]+`"
        )
        stale_match = stale_root_ref.search(readme)
        self.assertIsNone(
            stale_match,
            f"README.md references removed root path {stale_match.group(0) if stale_match else ''!r}; prefix with skills/<skill>/",
        )


if __name__ == "__main__":
    unittest.main()
