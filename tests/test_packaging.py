"""Black-box packaging and contract tests for the multi-skills repository."""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
FRAMING_SKILL_DIR = REPO_ROOT / "skills" / "professor-teach-me-something"
FRAMING_SKILL_MD = FRAMING_SKILL_DIR / "SKILL.md"
INTERVIEW_MD = FRAMING_SKILL_DIR / "references" / "interview.md"
SYLLABUS_CONTRACT_MD = FRAMING_SKILL_DIR / "references" / "syllabus-contract.md"

# Note: Assertions for `skills/professor-write-it/` and removal of root `SKILL.md`
# belong to Tickets #5 and #6 respectively.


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


if __name__ == "__main__":
    unittest.main()
