import tempfile
import tomllib
import unittest
from pathlib import Path

from codex_self_team.cli import main


class InitDoctorTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_init_creates_full_scaffold(self):
        self.assertEqual(main(["init", str(self.root)]), 0)
        for role in ("planner", "worker", "tester", "reviewer"):
            path = self.root / ".codex" / "agents" / f"{role}.toml"
            self.assertTrue(path.exists(), role)
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["name"], role)
        reviewer = tomllib.loads(
            (self.root / ".codex/agents/reviewer.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(reviewer["sandbox_mode"], "read-only")
        self.assertTrue((self.root / ".ai-team/tasks/_template.md").exists())
        self.assertIn("Codex self-team", (self.root / "AGENTS.md").read_text(encoding="utf-8"))

    def test_init_refuses_overwrite_without_force(self):
        self.assertEqual(main(["init", str(self.root)]), 0)
        self.assertEqual(main(["init", str(self.root)]), 1)
        self.assertEqual(main(["init", str(self.root), "--force"]), 0)

    def test_init_appends_to_existing_agents_md_once(self):
        (self.root / "AGENTS.md").write_text("# My rules\n", encoding="utf-8")
        self.assertEqual(main(["init", str(self.root)]), 0)
        self.assertEqual(main(["init", str(self.root), "--force"]), 0)
        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("## Codex self-team"), 1)
        self.assertIn("# My rules", text)

    def test_per_role_models(self):
        self.assertEqual(
            main(["init", str(self.root), "--model-reviewer", "other-family-model"]), 0
        )
        data = tomllib.loads(
            (self.root / ".codex/agents/reviewer.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(data["model"], "other-family-model")

    def test_doctor_passes_after_init_and_fails_before(self):
        self.assertEqual(main(["doctor", str(self.root)]), 1)
        self.assertEqual(main(["init", str(self.root)]), 0)
        self.assertEqual(main(["doctor", str(self.root)]), 0)

    def test_doctor_flags_writable_reviewer(self):
        self.assertEqual(main(["init", str(self.root)]), 0)
        path = self.root / ".codex/agents/reviewer.toml"
        path.write_text(
            path.read_text(encoding="utf-8").replace("read-only", "workspace-write"),
            encoding="utf-8",
        )
        self.assertEqual(main(["doctor", str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
