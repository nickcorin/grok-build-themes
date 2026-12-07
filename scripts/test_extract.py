"""Observable output of the Grok Build theme extractor."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.extract import flatten, main

VECTORS = (
    ("#1C1C1CAD", "#FCFCFC", "#646464"),
    ("#1C1C1C99", "#FCFCFC", "#767676"),
    ("#1C1C1C24", "#FCFCFC", "#dcdcdc"),
    ("#F5F5F5AD", "#141414", "#adadad"),
    ("#F5F5F524", "#141414", "#343434"),
    ("#F5F5F599", "#141414", "#9b9b9b"),
)

LIGHT_COLORS = {
    "editor.background": "#FFFFFF",
    "terminal.background": "#FCFCFC",
    "terminal.foreground": "#1C1C1C",
    "editorCursor.foreground": "#1C1C1C",
    "terminal.selectionBackground": "#1C1C1C24",
    "terminal.ansiBlack": "#1C1C1C",
    "terminal.ansiRed": "#AD1F2A",
    "terminal.ansiGreen": "#00723E",
    "terminal.ansiYellow": "#905300",
    "terminal.ansiBlue": "#085AB2",
    "terminal.ansiMagenta": "#881551",
    "terminal.ansiCyan": "#007062",
    "terminal.ansiWhite": "#FFFFFF",
    "terminal.ansiBrightBlack": "#1C1C1CAD",
    "terminal.ansiBrightRed": "#CD2834",
    "terminal.ansiBrightGreen": "#00854A",
    "terminal.ansiBrightYellow": "#AA6300",
    "terminal.ansiBrightBlue": "#0B6DD3",
    "terminal.ansiBrightMagenta": "#C62378",
    "terminal.ansiBrightCyan": "#008273",
    "terminal.ansiBrightWhite": "#FFFFFF",
    "editor.lineHighlightBackground": "#EDEDED",
    "editorLineNumber.foreground": "#1C1C1C5C",
    "editorLineNumber.activeForeground": "#1C1C1CBD",
    "editorWarning.foreground": "#C14C00",
    "diffEditor.insertedLineBackground": "#14C16F24",
    "diffEditor.removedLineBackground": "#FB2B3E38",
}

DARK_COLORS = {
    "editor.background": "#191919",
    "terminal.background": "#141414",
    "terminal.foreground": "#F5F5F5",
    "editorCursor.foreground": "#F5F5F5",
    "terminal.selectionBackground": "#F5F5F524",
    "terminal.ansiBlack": "#1F1F1F",
    "terminal.ansiRed": "#FF7F7A",
    "terminal.ansiGreen": "#73D697",
    "terminal.ansiYellow": "#F9B25A",
    "terminal.ansiBlue": "#8FBFFF",
    "terminal.ansiMagenta": "#FFACCB",
    "terminal.ansiCyan": "#80D1C1",
    "terminal.ansiWhite": "#DBDBDB",
    "terminal.ansiBrightBlack": "#F5F5F5AD",
    "terminal.ansiBrightRed": "#FF6161",
    "terminal.ansiBrightGreen": "#41CB7E",
    "terminal.ansiBrightYellow": "#F69F16",
    "terminal.ansiBrightBlue": "#71AEFF",
    "terminal.ansiBrightMagenta": "#FF6CAC",
    "terminal.ansiBrightCyan": "#5BC6B3",
    "terminal.ansiBrightWhite": "#F5F5F5",
    "editor.lineHighlightBackground": "#2A2A2A",
    "editorLineNumber.foreground": "#F5F5F55C",
    "editorLineNumber.activeForeground": "#F5F5F5BD",
    "editorWarning.foreground": "#FF8750",
    "diffEditor.insertedLineBackground": "#14C16F24",
    "diffEditor.removedLineBackground": "#FE324138",
}


def entry(scope: object, foreground: str | None = None) -> dict[str, object]:
    settings: dict[str, str] = {}
    if foreground is not None:
        settings["foreground"] = foreground
    return {"scope": scope, "settings": settings}


def light_tokens() -> list[dict[str, object]]:
    return [
        entry(["keyword.operator"], "#1C1C1C"),
        entry(["mycomment"], "#FF00FF"),
        entry(["entity.name.classifier"], "#FF00FF"),
        entry(["string"]),
        entry(
            ["comment", "punctuation.definition.comment", "string.comment"],
            "#1C1C1C99",
        ),
        entry(["string", "string punctuation.section.embedded source"], "#7547D0"),
        entry(["keyword"], "#8E1921"),
        entry(["entity.name.function"], "#C14C00"),
        entry(
            [
                "entity.name.type",
                "entity.name.class",
                "entity.name.namespace",
                "entity.name.scope-resolution",
                "entity.other.inherited-class",
            ]
        ),
        entry(["entity.name.class"], "#054991"),
        entry(["constant.numeric"], "#881551"),
        entry(
            [
                "constant",
                "entity.name.constant",
                "variable.other.constant",
                "variable.other.enummember",
            ],
            "#054991",
        ),
        entry(["variable.other.readwrite"], "#054991"),
        entry(["variable.parameter"], "#1C1C1C"),
        entry(["entity.name.tag", "support.class.component"], "#00723E"),
        entry(["entity.other.attribute-name"], "#3D2270"),
    ]


def dark_tokens() -> list[dict[str, object]]:
    return [
        entry(["comment", "punctuation.definition.comment"], "#F5F5F599"),
        entry("string", "#AD90FF"),
        entry(["keyword"], "#FF9690"),
        entry("entity.name.function, support.function", "#FF8750"),
        entry(["entity.name.class"], "#ACCFFF"),
        entry(["constant.numeric"], "#FFACCB"),
        entry(["constant"], "#ACCFFF"),
        entry(["variable.other.readwrite"], "#ACCFFF"),
        entry("variable.parameter, identifier", "#F5F5F5"),
        entry(["entity.name.tag"], "#73D697"),
        entry(["entity.other.attribute-name"], "#DED6FF"),
        entry(["keyword.operator"], "#F5F5F5"),
    ]


def write_theme(path: Path, colors: dict[str, str], tokens: list[dict[str, object]]) -> None:
    path.write_text(json.dumps({"colors": colors, "tokenColors": tokens}), encoding="utf-8")


class FlattenTests(unittest.TestCase):
    def test_vectors(self) -> None:
        for foreground, background, expected in VECTORS:
            with self.subTest(foreground=foreground, background=background):
                self.assertEqual(flatten(foreground, background), expected)


class ExtractTests(unittest.TestCase):
    def test_theme_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            light = root / "light.json"
            dark = root / "dark.json"
            out = root / "out"
            write_theme(light, LIGHT_COLORS, light_tokens())
            write_theme(dark, DARK_COLORS, dark_tokens())
            argv = ["--light", str(light), "--dark", str(dark), "--out", str(out)]
            main(argv)
            first = snapshot(out)
            main(argv)
            self.assertEqual(first, snapshot(out))

            ghost_light = (out / "ghostty" / "Grok Build Light").read_text(encoding="utf-8")
            ghost_dark = (out / "ghostty" / "Grok Build Dark").read_text(encoding="utf-8")
            lua = (out / "colors" / "grok-build.lua").read_text(encoding="utf-8")
            cmux = json.loads((out / "cmux" / "workspace-colors.json").read_text(encoding="utf-8"))

            self.assertIn("background = #fcfcfc\n", ghost_light)
            self.assertIn("foreground = #1c1c1c\n", ghost_light)
            self.assertIn("palette = 8=#646464\n", ghost_light)
            self.assertIn("selection-background = #dcdcdc\n", ghost_light)
            self.assertIn("background = #141414\n", ghost_dark)
            self.assertIn("foreground = #f5f5f5\n", ghost_dark)
            self.assertIn("palette = 8=#adadad\n", ghost_dark)
            self.assertIn("selection-background = #343434\n", ghost_dark)
            self.assertNotIn("#191919", ghost_dark)
            for text in (ghost_light, ghost_dark):
                colors = re.findall(r"#[0-9a-fA-F]+", text)
                self.assertEqual(len(colors), 22)
                for color in colors:
                    self.assertRegex(color, r"^#[0-9a-f]{6}$")

            light_lua, dark_lua = lua.split("\tdark = {", 1)
            self.assertIn('string = "#7547d0"', light_lua)
            self.assertNotIn("#7547d0", dark_lua)
            self.assertIn('string = "#ad90ff"', dark_lua)
            self.assertNotIn("#ad90ff", light_lua)
            self.assertIn('comment = "#767676"', light_lua)
            self.assertIn('keyword = "#8e1921"', light_lua)
            self.assertIn('type = "#054991"', light_lua)
            self.assertIn('background = "#fcfcfc"', light_lua)
            self.assertIn('background = "#141414"', dark_lua)
            self.assertNotIn("#191919", lua)
            self.assertNotRegex(lua, r"vim\.o\.background\s*=")
            self.assertRegex(lua, r'Comment = \{ fg = "comment", italic = true \}')
            self.assertIn('["function"] =', lua)
            self.assertRegex(lua, r'Identifier = \{ fg = "variable" \}')
            self.assertRegex(lua, r'Variable = \{ fg = "variable" \}')
            self.assertIn('["@variable"] = "Variable"', lua)
            self.assertNotIn("FFF", lua)
            self.assertNotIn("Snacks", lua)

            self.assertEqual(cmux["Red"], "#ad1f2a")
            self.assertEqual(cmux["Yellow"], "#905300")
            self.assertEqual(cmux["Bright Cyan"], "#008273")
            self.assertEqual(cmux["notificationBadgeColor"], "#905300")
            self.assertFalse((out / "nvim").exists())

    def test_install_links_config_files(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["XDG_CONFIG_HOME"] = directory
            command = ["sh", str(root / "scripts" / "install")]
            subprocess.run(command, check=True, env=env)
            subprocess.run(command, check=True, env=env)
            config = Path(directory)
            pairs = (
                (config / "ghostty" / "themes" / "Grok Build Light", root / "ghostty" / "Grok Build Light"),
                (config / "ghostty" / "themes" / "Grok Build Dark", root / "ghostty" / "Grok Build Dark"),
                (config / "nvim" / "colors" / "grok-build.lua", root / "colors" / "grok-build.lua"),
            )
            for link, target in pairs:
                self.assertTrue(link.is_symlink())
                self.assertEqual(link.resolve(), target.resolve())

    def test_missing_role_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            light = root / "light.json"
            dark = root / "dark.json"
            write_theme(light, LIGHT_COLORS, light_tokens())
            write_theme(dark, DARK_COLORS, [entry(["comment"], "#F5F5F5")])
            with self.assertRaises(ValueError):
                main(["--light", str(light), "--dark", str(dark), "--out", str(root / "out")])


def snapshot(out: Path) -> dict[str, bytes]:
    return {str(path.relative_to(out)): path.read_bytes() for path in sorted(out.rglob("*")) if path.is_file()}


if __name__ == "__main__":
    unittest.main()
