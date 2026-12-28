# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from jsonschema import Draft202012Validator

UI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(UI))
import build  # noqa: E402
import check_ui  # noqa: E402


def load(path: str):
    return json.loads((UI / path).read_text(encoding="utf-8"))


def contrast(first: str, second: str) -> float:
    def luminance(color: str) -> float:
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    dark, light = sorted((luminance(first), luminance(second)))
    return (light + 0.05) / (dark + 0.05)


class Styles(unittest.TestCase):
    def test_the_stylesheet_is_what_the_sources_give(self):
        self.assertEqual(build.render(), (UI / "dist/argos.css").read_text(encoding="utf-8"))

    def test_contrast_in_both_themes(self):
        colors = load("tokens.json")["color"]
        states = ("ok", "warn", "err", "info", "pending", "unknown")
        pairs = [("ar-ink", b, 4.5) for b in ("ar-bg", "ar-surface", "ar-raised")]
        pairs += [("ar-ink-2", b, 4.5) for b in ("ar-bg", "ar-surface", "ar-raised")]
        pairs += [("ar-on-accent", "ar-accent", 4.5), ("ar-accent", "ar-surface", 4.5), ("ar-accent", "ar-accent-soft", 4.5)]
        pairs += [("ar-surface", "ar-err", 4.5)]
        pairs += [(f"ar-{s}", f"ar-{s}-soft", 4.5) for s in states]
        pairs += [("ar-surface", name, 4.5) for name in colors if name.startswith("ar-id-")]
        pairs += [("ar-control", b, 3) for b in ("ar-bg", "ar-surface")]
        for theme in ("light", "dark"):
            for first, second, minimum in pairs:
                with self.subTest(theme=theme, pair=(first, second)):
                    self.assertGreaterEqual(contrast(colors[first][theme], colors[second][theme]), minimum)

    def test_every_variable_used_is_a_token(self):
        tokens = {name for group in load("tokens.json").values() for name in group}
        for source in ("src/components.css", "templates/shell.html"):
            used = set(re.findall(r"var\(--([a-z0-9-]+)\)", (UI / source).read_text(encoding="utf-8")))
            self.assertLessEqual(used, tokens, source)

    def test_identity_colours_stay_on_the_badge(self):
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", (UI / "src/components.css").read_text(encoding="utf-8")):
            if "--ar-id-" in body:
                self.assertIn(".ar-mark", selector)

    def test_loading_the_stylesheet_does_not_touch_an_existing_page(self):
        css = re.sub(r"/\*.*?\*/", "", (UI / "src/components.css").read_text(encoding="utf-8"), flags=re.S)
        for selectors in re.findall(r"([^{}@]+)\{", re.sub(r"@keyframes [^{]+\{(?:[^{}]*\{[^{}]*\})*\}", "", css)):
            if selectors.strip().startswith(("media", "supports", "starting-style", "(")):
                continue
            for selector in selectors.split(","):
                self.assertIn(".ar", selector, f"{selector!r} is not scoped to ar-* classes")

    def test_the_shell_only_uses_what_exists(self):
        html = (UI / "templates/shell.html").read_text(encoding="utf-8")
        css = (UI / "dist/argos.css").read_text(encoding="utf-8")
        for name in {c for group in re.findall(r'class="([^"]+)"', html) for c in group.split() if c.startswith("ar")}:
            self.assertRegex(css, rf"\.{name}(?![\w-])")
        for path in re.findall(r'(?:src|href)="(\.\./[^"]+)"', html):
            self.assertTrue((UI / "templates" / path).resolve().is_file(), path)

    def test_icons_and_logos_are_plain_drawings(self):
        for folder in ("icons", "brand"):
            drawings = list((UI / "dist" / folder).glob("*.svg"))
            self.assertTrue(drawings)
            for drawing in drawings:
                tags = {element.tag.split("}")[1] for element in ET.parse(drawing).iter()}
                shapes = {"svg", "g", "path", "rect", "circle", "line", "polyline", "polygon", "ellipse"}
                self.assertLessEqual(tags, shapes, drawing.name)


class Names(unittest.TestCase):
    def test_each_application_has_a_badge_a_colour_and_a_consistent_code(self):
        css = (UI / "dist/argos.css").read_text(encoding="utf-8")
        colors = load("tokens.json")["color"]
        apps = load("apps.json")
        self.assertEqual({a["token"] for a in apps}, {name for name in colors if name.startswith("ar-id-")})
        for app in apps:
            self.assertRegex(app["code"], r"^AS-[A-Z]{3}$")
            self.assertRegex(app["name"], r"^Argos ([A-Z][a-z]+|[A-Z]{2,})$")
            self.assertIn(f".{app['badge']}{{background:var(--{app['token']})}}", css)

    def test_each_application_has_its_icon_in_every_format(self):
        css = (UI / "dist/argos.css").read_text(encoding="utf-8")
        for app in load("apps.json"):
            icon = UI / "dist" / app["icon"]
            for suffix in (".svg", "-dark.svg", "-32.png", "-180.png"):
                self.assertTrue(icon.with_name(icon.name + suffix).is_file(), icon.name + suffix)
            shown = app["badge"].replace("ar-mark", "ar-appicon")
            self.assertIn(f'.{shown}{{background-image:url("{app["icon"]}.svg")}}', css)
            self.assertEqual(css.count(f'.{shown}{{background-image:url("{app["icon"]}-dark.svg")}}'), 2)

    def test_the_site_shows_the_same_drawings(self):
        # Only site/ is published on GitHub Pages: it carries its own copies.
        for copied in (UI.parent / "site/brand").iterdir():
            self.assertEqual(check_ui.digest(copied), check_ui.digest(UI / "dist/brand" / copied.name), copied.name)

    def test_no_former_name_is_displayed(self):
        former = [name for app in load("apps.json") for name in app["formerNames"]]
        shown = (UI / "templates/shell.html").read_text(encoding="utf-8")
        shown += json.dumps([load("messages/en.json"), load("messages/fr.json")], ensure_ascii=False)
        for name in former:
            self.assertNotIn(name, shown)


class Messages(unittest.TestCase):
    def setUp(self):
        self.en, self.fr = load("messages/en.json"), load("messages/fr.json")

    def test_both_languages_carry_the_same_keys_and_placeholders(self):
        self.assertEqual(list(self.en), list(self.fr))
        for key in self.en:
            holes = [sorted(re.findall(r"\{\w+\}", texts[key])) for texts in (self.en, self.fr)]
            self.assertEqual(*holes, key)
            self.assertTrue(self.en[key].strip() and self.fr[key].strip(), key)

    def test_no_technical_detail_and_no_empty_verb(self):
        technical = re.compile(r"\bHTTP\b|\b[45]\d\d\b|localhost|Exception|\w+\.\w+\.\w+|[A-Z]+_[A-Z]+|localStorage", re.I)
        for texts in (self.en, self.fr):
            for key, text in texts.items():
                self.assertNotRegex(text, technical, key)
                self.assertNotIn(text, {"OK", "Submit", "Confirm", "Confirmer", "Valider"}, key)


class Contracts(unittest.TestCase):
    def validator(self, name: str) -> Draft202012Validator:
        schema = load(f"contracts/{name}.schema.json")
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema)

    def test_examples(self):
        names = {path.name.removesuffix(".schema.json") for path in (UI / "contracts").glob("*.schema.json")}
        self.assertEqual(names, {path.stem for path in (UI / "contracts/examples").glob("*.json")})
        for name in names:
            self.validator(name).validate(load(f"contracts/examples/{name}.json"))

    def test_what_a_contract_refuses(self):
        signed_in = {"mode": "sso", "displayName": "Ada", "roles": ["viewer"], "features": []}
        self.assertFalse(self.validator("whoami").is_valid(signed_in), "a session without an end date")
        self.assertTrue(self.validator("whoami").is_valid({**signed_in, "sessionExpiresAt": "2026-12-26T18:00:00Z", "added": 1}))
        self.assertFalse(self.validator("error").is_valid({**load("contracts/examples/error.json"), "reference": "EXP-7F3K9Q"}))
        self.assertFalse(self.validator("preferences").is_valid({"argos_theme": "blue"}))
        self.assertFalse(self.validator("preferences").is_valid({"argos_theme": "system", "argos_lang": "de"}))
        self.assertTrue(self.validator("preferences").is_valid({"argos_theme": "system", "argos_lang": "fr"}))


class Copy(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.copy = Path(folder.name) / "app" / "argos-ui"
        self.run_quietly("--write", str(self.copy))

    def run_quietly(self, *args: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return check_ui.main(list(args))

    def check_copy(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.copy / "check_ui.py")], capture_output=True, text=True)

    def test_a_fresh_copy_passes_offline_and_against_the_source(self):
        self.assertEqual(self.check_copy().returncode, 0)
        self.assertEqual(self.run_quietly("--against", str(self.copy)), 0)

    def test_an_edited_added_or_removed_file_fails(self):
        css = self.copy / "dist/argos.css"
        original = css.read_bytes()
        css.write_bytes(original.replace(b"#0f6f68", b"#ff0000"))
        result = self.check_copy()
        self.assertEqual(result.returncode, 1)
        self.assertIn("edited: dist/argos.css", result.stdout)
        css.write_bytes(original)
        (self.copy / "dist/extra.css").touch()
        self.assertIn("not part of the base: dist/extra.css", self.check_copy().stdout)
        (self.copy / "dist/extra.css").unlink()
        (self.copy / "messages/fr.json").unlink()
        self.assertIn("missing: messages/fr.json", self.check_copy().stdout)

    def test_a_windows_checkout_is_not_an_edit(self):
        css = self.copy / "dist/argos.css"
        css.write_bytes(css.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.check_copy().returncode, 0)

    def test_against_sees_a_rewritten_lock(self):
        css = self.copy / "dist/argos.css"
        css.write_bytes(css.read_bytes() + b"/* local */")
        lock_path = self.copy / check_ui.LOCK
        lock = json.loads(lock_path.read_text())
        lock["files"]["dist/argos.css"] = check_ui.digest(css)
        lock_path.write_text(json.dumps(lock))
        self.assertEqual(self.check_copy().returncode, 0)
        self.assertEqual(self.run_quietly("--against", str(self.copy)), 1)

    def test_write_never_overwrites_local_work(self):
        note = self.copy / "dist/argos.css"
        note.write_text("mine")
        with self.assertRaises(SystemExit):
            self.run_quietly("--write", str(self.copy))
        self.assertEqual(note.read_text(), "mine")
        other = self.copy.parent / "unrelated"
        other.mkdir()
        (other / "file.txt").touch()
        with self.assertRaises(SystemExit):
            self.run_quietly("--write", str(other))

    def test_an_upgrade_removes_what_left_the_base(self):
        old = self.copy / "dist/old.css"
        old.write_text("old")
        lock_path = self.copy / check_ui.LOCK
        lock = json.loads(lock_path.read_text())
        lock["files"]["dist/old.css"] = check_ui.digest(old)
        lock_path.write_text(json.dumps(lock))
        self.run_quietly("--write", str(self.copy))
        self.assertFalse(old.exists())
        self.assertEqual(self.check_copy().returncode, 0)

    def test_a_copy_cannot_install_itself_elsewhere(self):
        result = subprocess.run(
            [sys.executable, str(self.copy / "check_ui.py"), "--write", str(self.copy.parent / "again")], capture_output=True, text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.copy.parent / "again").exists())


if __name__ == "__main__":
    unittest.main()
