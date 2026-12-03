#!/usr/bin/env python3
"""跨平台插件清单、Antigravity 规则同步与 simplify 引用完整性校验。"""
import json
import os
import shutil
import subprocess
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED_MULTI_TOOL_AGY_WARNING_FILES = {"AGENTS.md", "hooks/hooks.json"}


def _read_json(rel_path):
    full_path = os.path.join(REPO_ROOT, rel_path)
    with open(full_path, encoding="utf-8") as handle:
        return json.load(handle)


class TestPluginManifests(unittest.TestCase):
    def test_all_declared_versions_are_in_sync(self):
        bump_cfg = _read_json(".version-bump.json")
        declared = bump_cfg["files"]
        declared_paths = {item["path"] for item in declared}
        self.assertEqual(
            declared_paths,
            {
                ".claude-plugin/plugin.json",
                ".codex-plugin/plugin.json",
                ".antigravity-plugin/plugin.json",
                "package.json",
            },
        )
        versions = {
            item["path"]: _read_json(item["path"])[item["field"]]
            for item in declared
        }
        self.assertEqual(len(set(versions.values())), 1, f"Version drift: {versions}")

    def test_antigravity_manifest_fields_and_assets(self):
        manifest = _read_json(".antigravity-plugin/plugin.json")
        self.assertEqual(
            manifest.get("$schema"),
            "https://antigravity.google/schemas/v1/plugin.json",
        )
        self.assertRegex(manifest.get("name", ""), r"^[a-z0-9]+(-[a-z0-9]+)*$")
        logo = manifest.get("logo")
        self.assertTrue(logo, "logo must be set for Antigravity plugin")
        self.assertTrue(
            os.path.isfile(os.path.join(REPO_ROOT, logo)),
            f"logo file missing: {logo}",
        )
        prompts = manifest.get("suggestedPrompts", [])
        self.assertTrue(1 <= len(prompts) <= 3, "suggestedPrompts must have 1-3 items")

    def test_claude_manifest_points_to_skills_without_legacy_agents(self):
        manifest = _read_json(".claude-plugin/plugin.json")
        self.assertNotIn("agents", manifest)
        skills_path = os.path.join(REPO_ROOT, manifest["skills"])
        self.assertTrue(os.path.isdir(skills_path), f"skills dir missing: {skills_path}")

    def test_pi_manifest_paths_exist(self):
        pkg = _read_json("package.json")
        pi_cfg = pkg["pi"]
        self.assertEqual(pi_cfg["skills"], ["./skills"])
        self.assertEqual(pi_cfg["extensions"], ["./extensions/pi/project-context.ts"])
        for rel_dir in pi_cfg["skills"]:
            self.assertTrue(os.path.isdir(os.path.join(REPO_ROOT, rel_dir)))
        for rel_file in pi_cfg["extensions"]:
            self.assertTrue(os.path.isfile(os.path.join(REPO_ROOT, rel_file)))

    def test_antigravity_rules_match_project_context_source(self):
        source_path = os.path.join(REPO_ROOT, "hooks", "project-context.md")
        target_path = os.path.join(REPO_ROOT, "rules", "AGENTS.md")
        self.assertTrue(os.path.isfile(target_path), "rules/AGENTS.md must exist")
        with open(source_path, "rb") as src, open(target_path, "rb") as dst:
            self.assertEqual(
                src.read(),
                dst.read(),
                "rules/AGENTS.md drifted from hooks/project-context.md",
            )

    def test_simplify_inline_reviewer_checklists_exist(self):
        self.assertFalse(
            os.path.exists(os.path.join(REPO_ROOT, "agents")),
            "root agents/ should stay removed to avoid cross-platform schema conflicts",
        )
        skill_path = os.path.join(REPO_ROOT, "skills", "simplify", "SKILL.md")
        with open(skill_path, encoding="utf-8") as handle:
            skill_text = handle.read()
        for name in (
            "code-reuse-reviewer.md",
            "code-quality-reviewer.md",
            "code-efficiency-reviewer.md",
            "code-altitude-reviewer.md",
        ):
            ref_path = os.path.join(REPO_ROOT, "skills", "simplify", "references", name)
            self.assertTrue(os.path.isfile(ref_path), f"missing checklist: {ref_path}")
            self.assertIn(f"references/{name}", skill_text)
            with open(ref_path, encoding="utf-8") as handle:
                content = handle.read()
            self.assertFalse(
                content.startswith("---"),
                f"{name} should be a plain prompt checklist without platform frontmatter",
            )

    def test_agy_plugin_validate_when_cli_available(self):
        agy = shutil.which("agy")
        if not agy:
            self.skipTest("agy CLI not installed in this environment")
        proc = subprocess.run(
            [agy, "plugin", "validate", REPO_ROOT, "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"agy plugin validate failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}",
        )
        report = json.loads(proc.stdout)
        self.assertEqual(report.get("manifest"), ".antigravity-plugin/plugin.json")
        components = report.get("components", {})
        self.assertGreaterEqual(components.get("skills", 0), 10)
        self.assertEqual(components.get("rules"), 1)
        self.assertEqual(components.get("agents"), 0)

        findings = report.get("findings", [])
        errors = [f for f in findings if f.get("severity") == "error"]
        self.assertEqual(errors, [], f"unexpected validation errors: {errors}")

        unexpected_warnings = [
            f
            for f in findings
            if f.get("severity") == "warning"
            and f.get("file") not in EXPECTED_MULTI_TOOL_AGY_WARNING_FILES
        ]
        self.assertEqual(
            unexpected_warnings,
            [],
            f"unexpected validation warnings on Antigravity files: {unexpected_warnings}",
        )


if __name__ == "__main__":
    unittest.main()
