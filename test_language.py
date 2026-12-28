import json
import tempfile
import unittest
from pathlib import Path

from prepare import BASE, check_dict


class LanguageTests(unittest.TestCase):
    def test_general_settings_upgrade(self):
        from plugin import merge_language

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "zh-Hans.json"
            path.write_text('{"Play":"我的译文"}')
            merge_language(path, BASE / path.name)
            data = check_dict(path)
            self.assertEqual(data["Play"], "我的译文")
            for key in ("Shader caches", "Share activity", "Discord presence off",
                        "Start in full screen", "Allow wallpaper snapshots"):
                self.assertIn(key, data)

    def test_navigation(self):
        translations = check_dict(BASE / "zh-Hans.json")
        for key in ("Play", "PLAY", "Mods", "Manage installation", "Settings"):
            self.assertIn(key, translations)

    def test_reject_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "language.json"
            for data in ('{"a":"1","a":"2"}', '{"a":" "}', '[]', '{"a":5}'):
                file.write_text(data)
                with self.assertRaises(ValueError):
                    check_dict(file)

    def test_sites(self):
        files = json.loads((BASE / "sites.json").read_text())
        self.assertEqual(len(files), 56)
        for name, (digest, sites) in files.items():
            self.assertRegex(name, r"^[A-Za-z0-9]+\.swift$")
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
            end = 0
            for start, size in sites:
                self.assertGreaterEqual(start, end)
                self.assertGreater(size, 0)
                end = start + size
