import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cheatsheet
from linux_cheatsheet import cli


class CommandDataTests(unittest.TestCase):
    def test_rejects_malformed_custom_json(self):
        with tempfile.TemporaryDirectory() as directory:
            custom_file = Path(directory) / "custom.json"
            custom_file.write_text("{invalid", encoding="utf-8")
            with patch.object(cli, "CUSTOM_FILE", custom_file):
                with self.assertRaisesRegex(cli.CheatsheetDataError, "invalid JSON"):
                    cli.load_custom()

    def test_rejects_entries_missing_required_fields(self):
        with self.assertRaisesRegex(cli.CheatsheetDataError, "string 'desc'"):
            cli.read_commands(
                json.dumps({"Custom": [{"cmd": "echo hello"}]}),
                "test data",
            )

    def test_rejects_invalid_optional_fields(self):
        with self.assertRaisesRegex(cli.CheatsheetDataError, "list of string 'tags'"):
            cli.read_commands(
                json.dumps({"Custom": [{"cmd": "echo hello", "desc": "hello", "tags": "shell"}]}),
                "test data",
            )

    def test_reports_custom_save_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            custom_dir = Path(directory) / "not-a-directory"
            custom_dir.write_text("file", encoding="utf-8")
            with patch.object(cli, "CUSTOM_DIR", custom_dir):
                with patch.object(cli, "CUSTOM_FILE", custom_dir / "custom.json"):
                    with self.assertRaisesRegex(cli.CheatsheetDataError, "Unable to save"):
                        cli.save_custom({})

    def test_legacy_loader_uses_packaged_commands(self):
        self.assertEqual(cheatsheet.load_commands(), cli.load_builtin())

    def test_cli_reports_custom_json_error(self):
        with tempfile.TemporaryDirectory() as directory:
            custom_file = Path(directory) / "custom.json"
            custom_file.write_text("{invalid", encoding="utf-8")
            stderr = io.StringIO()
            with patch.object(cli, "CUSTOM_FILE", custom_file):
                with patch("sys.argv", ["lcs", "list"]):
                    with contextlib.redirect_stderr(stderr):
                        with self.assertRaises(SystemExit) as error:
                            cli.main()

        self.assertEqual(error.exception.code, 2)
        self.assertIn("invalid JSON", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
