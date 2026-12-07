"""Build Ghostty, Neovim, and cmux themes from Grok Build color theme JSON."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple


class ScopeSpec(NamedTuple):
    name: str
    scope: str
    italic: bool


class Role(NamedTuple):
    name: str
    foreground: str
    italic: bool


@dataclass(frozen=True)
class Palette:
    background: str
    foreground: str
    cursor: str
    cursor_text: str
    selection_background: str
    selection_foreground: str
    ansi: tuple[str, ...]
    roles: tuple[Role, ...]
    line_highlight: str
    line_nr: str
    cursor_line_nr: str
    warning: str
    diff_add: str
    diff_delete: str


ROLE_SCOPES = (
    ScopeSpec("comment", "comment", True),
    ScopeSpec("string", "string", False),
    ScopeSpec("keyword", "keyword", False),
    ScopeSpec("function", "entity.name.function", False),
    ScopeSpec("type", "entity.name.class", False),
    ScopeSpec("number", "constant.numeric", False),
    ScopeSpec("constant", "constant", False),
    ScopeSpec("variable", "variable.other.readwrite", False),
    ScopeSpec("parameter", "variable.parameter", True),
    ScopeSpec("tag", "entity.name.tag", False),
    ScopeSpec("attribute", "entity.other.attribute-name", False),
    ScopeSpec("operator", "keyword.operator", False),
)

ANSI_KEYS = (
    "terminal.ansiBlack",
    "terminal.ansiRed",
    "terminal.ansiGreen",
    "terminal.ansiYellow",
    "terminal.ansiBlue",
    "terminal.ansiMagenta",
    "terminal.ansiCyan",
    "terminal.ansiWhite",
    "terminal.ansiBrightBlack",
    "terminal.ansiBrightRed",
    "terminal.ansiBrightGreen",
    "terminal.ansiBrightYellow",
    "terminal.ansiBrightBlue",
    "terminal.ansiBrightMagenta",
    "terminal.ansiBrightCyan",
    "terminal.ansiBrightWhite",
)

CMUX_ACCENTS = (
    ("Red", 1),
    ("Green", 2),
    ("Yellow", 3),
    ("Blue", 4),
    ("Magenta", 5),
    ("Cyan", 6),
    ("Bright Red", 9),
    ("Bright Green", 10),
    ("Bright Yellow", 11),
    ("Bright Blue", 12),
    ("Bright Magenta", 13),
    ("Bright Cyan", 14),
)

LUA_UI = (
    ("background", "background"),
    ("foreground", "foreground"),
    ("cursor", "cursor"),
    ("selection", "selection_background"),
    ("line", "line_highlight"),
    ("line_nr", "line_nr"),
    ("cursor_line_nr", "cursor_line_nr"),
    ("warning", "warning"),
    ("diff_add", "diff_add"),
    ("diff_delete", "diff_delete"),
)

LUA_ANSI_ALIASES = (
    ("error", 1),
    ("ok", 2),
    ("search", 3),
    ("info", 4),
    ("hint", 6),
    ("muted", 8),
    ("deleted", 9),
    ("added", 10),
    ("changed", 11),
)

LUA_KEYWORDS = frozenset(
    {
        "and",
        "break",
        "do",
        "else",
        "elseif",
        "end",
        "false",
        "for",
        "function",
        "goto",
        "if",
        "in",
        "local",
        "nil",
        "not",
        "or",
        "repeat",
        "return",
        "then",
        "true",
        "until",
        "while",
    }
)

SPEC_ORDER = (
    "fg",
    "bg",
    "sp",
    "bold",
    "italic",
    "underline",
    "undercurl",
    "nocombine",
    "blend",
)

HIGHLIGHTS: tuple[tuple[str, dict[str, object]], ...] = (
    ("Added", {"fg": "added"}),
    ("Bold", {"bold": True}),
    ("Changed", {"fg": "changed"}),
    ("ColorColumn", {"bg": "line"}),
    ("ComplMatchIns", {"fg": "search", "bold": True}),
    ("Conceal", {"fg": "muted"}),
    ("CurSearch", {"fg": "background", "bg": "search", "bold": True}),
    ("Cursor", {"fg": "background", "bg": "cursor"}),
    ("CursorColumn", {"bg": "line"}),
    ("CursorLine", {"bg": "line"}),
    ("CursorLineNr", {"fg": "cursor_line_nr", "bg": "line", "bold": True}),
    ("Debug", {"fg": "function"}),
    ("Directory", {"fg": "variable", "bold": True}),
    ("EndOfBuffer", {"fg": "background", "bg": "background"}),
    ("Error", {"fg": "foreground", "bg": "error"}),
    ("ErrorMsg", {"fg": "error"}),
    ("Exception", {"fg": "keyword", "bold": True}),
    ("FloatBorder", {"fg": "muted", "bg": "background"}),
    ("FloatTitle", {"fg": "search", "bg": "background", "bold": True}),
    ("FoldColumn", {"fg": "hint", "bg": "line"}),
    ("Folded", {"fg": "muted", "bg": "line", "italic": True}),
    ("IncSearch", {"fg": "background", "bg": "search"}),
    ("Italic", {"italic": True}),
    ("LineNr", {"fg": "line_nr", "bg": "background"}),
    ("Macro", {"fg": "function"}),
    ("MatchParen", {"fg": "variable", "underline": True}),
    ("ModeMsg", {"fg": "ok"}),
    ("MoreMsg", {"fg": "ok"}),
    ("NonText", {"fg": "muted"}),
    ("Normal", {"fg": "foreground", "bg": "background"}),
    ("NormalFloat", {"fg": "foreground", "bg": "background"}),
    ("NormalNC", {"fg": "foreground", "bg": "background"}),
    ("Pmenu", {"fg": "foreground", "bg": "line"}),
    ("PmenuBorder", {"fg": "muted", "bg": "line"}),
    ("PmenuExtra", {"fg": "muted", "bg": "line"}),
    ("PmenuExtraSel", {"fg": "muted", "bg": "selection"}),
    ("PmenuKind", {"fg": "hint", "bg": "line"}),
    ("PmenuKindSel", {"fg": "hint", "bg": "selection"}),
    ("PmenuMatch", {"fg": "search", "bold": True}),
    ("PmenuMatchSel", {"fg": "changed", "bold": True}),
    ("PmenuSbar", {"bg": "line"}),
    ("PmenuSel", {"fg": "foreground", "bg": "selection", "bold": True}),
    ("PmenuShadow", {"bg": "background", "blend": 50}),
    ("PmenuShadowThrough", {"bg": "background", "blend": 70}),
    ("PmenuThumb", {"bg": "muted"}),
    ("Question", {"fg": "info"}),
    ("QuickFixLine", {"bg": "line", "bold": True}),
    ("Removed", {"fg": "deleted"}),
    ("Search", {"fg": "background", "bg": "error"}),
    ("SignColumn", {"fg": "muted", "bg": "background"}),
    ("SpecialKey", {"fg": "muted"}),
    ("StatusLine", {"fg": "foreground", "bg": "line", "bold": True}),
    ("StatusLineNC", {"fg": "muted", "bg": "line"}),
    ("StatusLineTerm", {"fg": "foreground", "bg": "line", "bold": True}),
    ("StatusLineTermNC", {"fg": "muted", "bg": "line"}),
    ("Substitute", {"fg": "background", "bg": "search"}),
    ("TabLine", {"fg": "muted", "bg": "line"}),
    ("TabLineFill", {"fg": "muted", "bg": "line"}),
    ("TabLineSel", {"fg": "ok", "bg": "line", "bold": True}),
    ("Title", {"fg": "type", "bold": True}),
    ("Underlined", {"fg": "hint", "underline": True}),
    ("Visual", {"bg": "selection"}),
    ("VisualNOS", {"bg": "selection", "underline": True}),
    ("WarningMsg", {"fg": "warning"}),
    ("Whitespace", {"fg": "selection", "nocombine": True}),
    ("WildMenu", {"fg": "background", "bg": "search"}),
    ("WinBar", {"fg": "foreground", "bg": "line", "bold": True}),
    ("WinBarNC", {"fg": "muted", "bg": "line"}),
    ("WinSeparator", {"fg": "line", "bg": "background"}),
    ("Attribute", {"fg": "attribute"}),
    ("Boolean", {"fg": "constant"}),
    ("Character", {"fg": "constant"}),
    ("Comment", {"fg": "comment"}),
    ("Conditional", {"fg": "keyword"}),
    ("Constant", {"fg": "constant"}),
    ("Define", {"fg": "keyword"}),
    ("Delimiter", {"fg": "foreground"}),
    ("Float", {"fg": "number"}),
    ("Function", {"fg": "function"}),
    ("Identifier", {"fg": "variable"}),
    ("Include", {"fg": "keyword"}),
    ("Keyword", {"fg": "keyword"}),
    ("Label", {"fg": "keyword"}),
    ("Number", {"fg": "number"}),
    ("Operator", {"fg": "operator"}),
    ("Parameter", {"fg": "parameter"}),
    ("PreProc", {"fg": "keyword"}),
    ("Punctuation", {"fg": "foreground"}),
    ("Repeat", {"fg": "keyword"}),
    ("Special", {"fg": "attribute"}),
    ("SpecialChar", {"fg": "constant"}),
    ("Statement", {"fg": "keyword", "bold": True}),
    ("StorageClass", {"fg": "keyword"}),
    ("String", {"fg": "string"}),
    ("Structure", {"fg": "type"}),
    ("Tag", {"fg": "tag"}),
    ("Todo", {"fg": "keyword", "bold": True}),
    ("Type", {"fg": "type"}),
    ("Typedef", {"fg": "type"}),
    ("Variable", {"fg": "variable"}),
    ("DiffAdd", {"bg": "diff_add"}),
    ("DiffChange", {"bg": "line"}),
    ("DiffDelete", {"bg": "diff_delete"}),
    ("DiffText", {"bg": "selection"}),
    ("DiagnosticError", {"fg": "error"}),
    ("DiagnosticHint", {"fg": "hint"}),
    ("DiagnosticInfo", {"fg": "info"}),
    ("DiagnosticOk", {"fg": "ok"}),
    ("DiagnosticWarn", {"fg": "warning"}),
    ("DiagnosticSignError", {"fg": "error", "bg": "background"}),
    ("DiagnosticSignHint", {"fg": "hint", "bg": "background"}),
    ("DiagnosticSignInfo", {"fg": "info", "bg": "background"}),
    ("DiagnosticSignOk", {"fg": "ok", "bg": "background"}),
    ("DiagnosticSignWarn", {"fg": "warning", "bg": "background"}),
    ("DiagnosticUnnecessary", {"fg": "muted"}),
    ("DiagnosticUnderlineError", {"sp": "error", "undercurl": True}),
    ("DiagnosticUnderlineHint", {"sp": "hint", "undercurl": True}),
    ("DiagnosticUnderlineInfo", {"sp": "info", "undercurl": True}),
    ("DiagnosticUnderlineOk", {"sp": "ok", "undercurl": True}),
    ("DiagnosticUnderlineWarn", {"sp": "warning", "undercurl": True}),
    ("GitSignsAdd", {"fg": "added", "bg": "background"}),
    ("GitSignsChange", {"fg": "changed", "bg": "background"}),
    ("GitSignsDelete", {"fg": "deleted", "bg": "background"}),
    ("GitSignsStagedAdd", {"fg": "muted", "bg": "background"}),
    ("GitSignsStagedChange", {"fg": "muted", "bg": "background"}),
    ("GitSignsStagedDelete", {"fg": "muted", "bg": "background"}),
    ("LspSignatureActiveParameter", {"fg": "warning", "bg": "line", "bold": True}),
)

LINKS = (
    ("@attribute", "Attribute"),
    ("@boolean", "Boolean"),
    ("@character", "Character"),
    ("@comment", "Comment"),
    ("@comment.documentation", "Comment"),
    ("@constant", "Constant"),
    ("@constant.builtin", "Constant"),
    ("@constructor", "Type"),
    ("@function", "Function"),
    ("@function.builtin", "Function"),
    ("@function.call", "Function"),
    ("@function.macro", "Macro"),
    ("@keyword", "Keyword"),
    ("@keyword.conditional", "Conditional"),
    ("@keyword.function", "Keyword"),
    ("@keyword.import", "Include"),
    ("@keyword.repeat", "Repeat"),
    ("@keyword.return", "Keyword"),
    ("@label", "Label"),
    ("@markup.heading", "Title"),
    ("@markup.link", "Underlined"),
    ("@markup.link.url", "Underlined"),
    ("@markup.list", "Special"),
    ("@markup.raw", "String"),
    ("@method", "Function"),
    ("@module", "Include"),
    ("@number", "Number"),
    ("@number.float", "Float"),
    ("@operator", "Operator"),
    ("@property", "Identifier"),
    ("@punctuation", "Punctuation"),
    ("@punctuation.bracket", "Punctuation"),
    ("@punctuation.delimiter", "Delimiter"),
    ("@string", "String"),
    ("@string.escape", "SpecialChar"),
    ("@string.regexp", "String"),
    ("@tag", "Tag"),
    ("@tag.attribute", "Attribute"),
    ("@tag.delimiter", "Delimiter"),
    ("@type", "Type"),
    ("@type.builtin", "Type"),
    ("@variable", "Variable"),
    ("@variable.builtin", "Keyword"),
    ("@variable.member", "Identifier"),
    ("@variable.parameter", "Parameter"),
    ("@lsp.mod.constant", "Number"),
    ("@lsp.type.boolean", "Boolean"),
    ("@lsp.type.builtinType", "Type"),
    ("@lsp.type.character", "Character"),
    ("@lsp.type.class", "Type"),
    ("@lsp.type.comment", "Comment"),
    ("@lsp.type.decorator", "Attribute"),
    ("@lsp.type.enum", "Type"),
    ("@lsp.type.enumMember", "Function"),
    ("@lsp.type.event", "Special"),
    ("@lsp.type.function", "Function"),
    ("@lsp.type.interface", "Type"),
    ("@lsp.type.keyword", "Keyword"),
    ("@lsp.type.macro", "Macro"),
    ("@lsp.type.method", "Function"),
    ("@lsp.type.modifier", "StorageClass"),
    ("@lsp.type.namespace", "Include"),
    ("@lsp.type.number", "Number"),
    ("@lsp.type.operator", "Operator"),
    ("@lsp.type.parameter", "Parameter"),
    ("@lsp.type.property", "Identifier"),
    ("@lsp.type.regexp", "String"),
    ("@lsp.type.selfKeyword", "Keyword"),
    ("@lsp.type.selfTypeKeyword", "Type"),
    ("@lsp.type.string", "String"),
    ("@lsp.type.struct", "Type"),
    ("@lsp.type.type", "Type"),
    ("@lsp.type.typeParameter", "Typedef"),
    ("@lsp.type.variable", "Variable"),
    ("@lsp.typemod.comment.documentation", "Comment"),
    ("@lsp.mod.callable.rust", "Function"),
    ("@lsp.mod.unsafe.rust", "Exception"),
    ("@lsp.type.decorator.rust", "Attribute"),
    ("@lsp.type.macro.rust", "Macro"),
    ("@lsp.type.union.rust", "Exception"),
    ("@lsp.typemod.function.constant.rust", "Function"),
    ("GitSignsCurrentLineBlame", "NonText"),
    ("diffAdded", "Added"),
    ("diffRemoved", "Removed"),
    ("luaFunc", "Function"),
    ("luaOperator", "Conditional"),
    ("markdownCodeDelimiter", "Delimiter"),
    ("markdownH1Delimiter", "Title"),
    ("markdownH2Delimiter", "Title"),
    ("markdownH3Delimiter", "Title"),
    ("markdownH4Delimiter", "Title"),
    ("pythonOperator", "Statement"),
    ("rustCommentLineDoc", "Comment"),
    ("rustEnumVariant", "Function"),
    ("rustLifetime", "Macro"),
    ("rustOperator", "Function"),
    ("rustSelf", "Keyword"),
    ("rustStorage", "Keyword"),
    ("tomlKey", "Identifier"),
    ("vimOper", "Normal"),
)


def parse_color(value: str) -> tuple[int, int, int, int]:
    if not isinstance(value, str) or not value.startswith("#"):
        raise ValueError(f"expected #RRGGBB or #RRGGBBAA, got {value!r}")
    digits = value[1:]
    if len(digits) not in (6, 8) or any(char not in "0123456789abcdefABCDEF" for char in digits):
        raise ValueError(f"expected #RRGGBB or #RRGGBBAA, got {value!r}")
    channels = [int(digits[index : index + 2], 16) for index in range(0, len(digits), 2)]
    if len(channels) == 3:
        channels.append(255)
    red, green, blue, alpha = channels
    return red, green, blue, alpha


def format_hex(red: int, green: int, blue: int) -> str:
    return f"#{red:02x}{green:02x}{blue:02x}"


def flatten(foreground: str, background: str) -> str:
    red, green, blue, alpha = parse_color(foreground)
    base_red, base_green, base_blue, _base_alpha = parse_color(background)

    def channel(src: int, base: int) -> int:
        return (src * alpha + base * (255 - alpha) + 127) // 255

    return format_hex(channel(red, base_red), channel(green, base_green), channel(blue, base_blue))


def scope_tokens(scope: object) -> tuple[str, ...]:
    if isinstance(scope, str):
        items = [scope]
    elif isinstance(scope, list):
        items = scope
    else:
        return ()
    tokens: list[str] = []
    for item in items:
        if not isinstance(item, str):
            continue
        for part in item.split(","):
            token = part.strip()
            if token:
                tokens.append(token)
    return tuple(tokens)


def role_foreground(token_colors: list[object], exact_scope: str) -> str:
    best_length: int | None = None
    best_color: str | None = None
    for entry in token_colors:
        if not isinstance(entry, dict):
            continue
        tokens = scope_tokens(entry.get("scope"))
        if exact_scope not in tokens:
            continue
        settings = entry.get("settings")
        if not isinstance(settings, dict):
            continue
        foreground = settings.get("foreground")
        if not isinstance(foreground, str) or foreground == "":
            continue
        length = len(tokens)
        if best_length is None or length < best_length:
            best_length = length
            best_color = foreground
    if best_color is None:
        raise ValueError(f"no foreground for scope {exact_scope}")
    return best_color


def require_color(colors: dict[str, object], key: str) -> str:
    value = colors.get(key)
    if not isinstance(value, str):
        raise ValueError(f"missing color {key}")
    return value


def palette_from_theme(theme: dict[str, object]) -> Palette:
    colors = theme.get("colors")
    token_colors = theme.get("tokenColors")
    if not isinstance(colors, dict) or not isinstance(token_colors, list):
        raise ValueError("theme is missing colors or tokenColors")
    background_raw = require_color(colors, "terminal.background")
    _red, _green, _blue, alpha = parse_color(background_raw)
    if alpha != 255:
        raise ValueError("terminal.background must be opaque")
    background = flatten(background_raw, background_raw)

    def flat(key: str) -> str:
        return flatten(require_color(colors, key), background_raw)

    foreground = flat("terminal.foreground")
    roles = tuple(
        Role(
            spec.name,
            flatten(role_foreground(token_colors, spec.scope), background_raw),
            spec.italic,
        )
        for spec in ROLE_SCOPES
    )
    return Palette(
        background=background,
        foreground=foreground,
        cursor=flat("editorCursor.foreground"),
        cursor_text=background,
        selection_background=flat("terminal.selectionBackground"),
        selection_foreground=foreground,
        ansi=tuple(flat(key) for key in ANSI_KEYS),
        roles=roles,
        line_highlight=flat("editor.lineHighlightBackground"),
        line_nr=flat("editorLineNumber.foreground"),
        cursor_line_nr=flat("editorLineNumber.activeForeground"),
        warning=flat("editorWarning.foreground"),
        diff_add=flat("diffEditor.insertedLineBackground"),
        diff_delete=flat("diffEditor.removedLineBackground"),
    )


def palette_from_path(path: Path) -> Palette:
    with path.open(encoding="utf-8") as handle:
        theme = json.load(handle)
    if not isinstance(theme, dict):
        raise ValueError(f"{path} is not a theme object")
    return palette_from_theme(theme)


def ghostty_theme(palette: Palette) -> str:
    lines = [f"palette = {index}={color}" for index, color in enumerate(palette.ansi)]
    lines.extend(
        (
            f"background = {palette.background}",
            f"foreground = {palette.foreground}",
            f"cursor-color = {palette.cursor}",
            f"cursor-text = {palette.cursor_text}",
            f"selection-background = {palette.selection_background}",
            f"selection-foreground = {palette.selection_foreground}",
        )
    )
    return "\n".join(lines) + "\n"


def cmux_colors(palette: Palette) -> str:
    accents = {name: palette.ansi[slot] for name, slot in CMUX_ACCENTS}
    accents["notificationBadgeColor"] = accents["Yellow"]
    return json.dumps(accents, indent=2) + "\n"


def lua_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def lua_ident(name: str) -> str:
    if name.isidentifier() and name not in LUA_KEYWORDS:
        return name
    return f"[{lua_quote(name)}]"


def lua_literal(value: object) -> str:
    if isinstance(value, str):
        return lua_quote(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    raise TypeError(f"cannot emit {value!r}")


def lua_spec(spec: dict[str, object]) -> str:
    unknown = set(spec) - set(SPEC_ORDER)
    if unknown:
        raise ValueError(f"unknown highlight fields: {sorted(unknown)}")
    parts = [f"{key} = {lua_literal(spec[key])}" for key in SPEC_ORDER if key in spec]
    return "{ " + ", ".join(parts) + " }"


def with_role_italic(spec: dict[str, object], italic_roles: set[str]) -> dict[str, object]:
    if spec.get("fg") not in italic_roles:
        return spec
    updated = dict(spec)
    updated["italic"] = True
    return updated


def emit_palette(name: str, palette: Palette) -> list[str]:
    lines = [f"\t{name} = {{"]
    for key, attr in LUA_UI:
        lines.append(f"\t\t{key} = {lua_quote(getattr(palette, attr))},")
    for role in palette.roles:
        lines.append(f"\t\t{lua_ident(role.name)} = {lua_quote(role.foreground)},")
    for key, index in LUA_ANSI_ALIASES:
        lines.append(f"\t\t{key} = {lua_quote(palette.ansi[index])},")
    lines.append("\t\tansi = {")
    for color in palette.ansi:
        lines.append(f"\t\t\t{lua_quote(color)},")
    lines.append("\t\t},")
    lines.append("\t},")
    return lines


def italic_role_names(palette: Palette) -> tuple[str, ...]:
    return tuple(role.name for role in palette.roles if role.italic)


def neovim_colors(light: Palette, dark: Palette) -> str:
    if italic_role_names(light) != italic_role_names(dark):
        raise ValueError("light and dark role italics differ")
    italics = set(italic_role_names(light))
    lines = [
        'vim.cmd.highlight("clear")',
        'if vim.fn.exists("syntax_on") == 1 then',
        '\tvim.cmd.syntax("reset")',
        "end",
        'vim.g.colors_name = "grok-build"',
        "",
        "local palettes = {",
    ]
    lines.extend(emit_palette("light", light))
    lines.extend(emit_palette("dark", dark))
    lines.extend(
        (
            "}",
            "",
            "local palette = palettes[vim.o.background]",
            "if palette == nil then",
            "\tpalette = palettes.dark",
            "end",
            "",
            "for index, hex in ipairs(palette.ansi) do",
            '\tvim.g["terminal_color_" .. (index - 1)] = hex',
            "end",
            "",
            "local highlights = {",
        )
    )
    for group, spec in HIGHLIGHTS:
        lines.append(f"\t{lua_ident(group)} = {lua_spec(with_role_italic(spec, italics))},")
    lines.extend(("}", "", "local links = {"))
    for group, target in LINKS:
        lines.append(f"\t{lua_ident(group)} = {lua_quote(target)},")
    lines.extend(
        (
            "}",
            "",
            "local function resolve(spec)",
            "\tlocal resolved = {}",
            "\tfor key, value in pairs(spec) do",
            "\t\tresolved[key] = value",
            "\tend",
            '\tfor _, attribute in ipairs({ "fg", "bg", "sp" }) do',
            "\t\tlocal name = resolved[attribute]",
            "\t\tif name ~= nil then",
            "\t\t\tlocal color = palette[name]",
            "\t\t\tif color == nil then",
            '\t\t\t\terror("unknown color: " .. name)',
            "\t\t\tend",
            "\t\t\tresolved[attribute] = color",
            "\t\tend",
            "\tend",
            "\treturn resolved",
            "end",
            "",
            "for group, spec in pairs(highlights) do",
            "\tvim.api.nvim_set_hl(0, group, resolve(spec))",
            "end",
            "for group, target in pairs(links) do",
            "\tvim.api.nvim_set_hl(0, group, { link = target })",
            "end",
            "",
        )
    )
    return "\n".join(lines)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.parent / f".{path.name}.tmp"
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)


def write_themes(light: Palette, dark: Palette, out: Path) -> None:
    write_text(out / "ghostty" / "Grok Build Light", ghostty_theme(light))
    write_text(out / "ghostty" / "Grok Build Dark", ghostty_theme(dark))
    write_text(out / "nvim" / "colors" / "grok-build.lua", neovim_colors(light, dark))
    write_text(out / "cmux" / "workspace-colors.json", cmux_colors(light))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--light", required=True, type=Path)
    parser.add_argument("--dark", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    write_themes(palette_from_path(args.light), palette_from_path(args.dark), args.out)


if __name__ == "__main__":
    main()
