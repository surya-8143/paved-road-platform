import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from new_service import scaffold


class Scaffold(unittest.TestCase):
    def test_excludes_secrets_builds_and_refuses_overwrite_or_path_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "template"
            source.mkdir()
            (source / "app").mkdir()
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            (source / "app/main.py").write_text("# source")
            (source / ".gitignore").write_text(".env\nbuild/\n")
            (source / ".env").write_text("SECRET=never-copy")
            (source / "build").mkdir()
            (source / "build/private.json").write_text("private")
            subprocess.run(
                ["git", "-C", str(source), "add", ".gitignore", "app/main.py"],
                check=True,
            )
            (source / "app/private-notes.txt").write_text("private working copy notes")
            destination = root / "consumer"
            result = scaffold(source, destination, "consumer", "surya-8143")
            self.assertFalse(result["cloud_access_granted"])
            self.assertTrue((destination / "app/main.py").is_file())
            self.assertFalse((destination / ".env").exists())
            self.assertFalse((destination / "build").exists())
            self.assertFalse((destination / "app/private-notes.txt").exists())
            for dest, name in [
                (destination, "consumer"),
                (source / "nested", "nested"),
                (root / "invalid", "../escape"),
            ]:
                with self.assertRaises(ValueError):
                    scaffold(source, dest, name, "surya-8143")
