# Install the Grok Build themes

The colors come from Cursor Light and Cursor Dark by Ryo Lu at Anysphere. Grok Build ships those themes as Grok Build Light and Grok Build Dark. This repository converts them for Ghostty, Neovim, and cmux. It is not affiliated with Anysphere or xAI, and it does not license the colors.

Ghostty and Neovim both use terminal.background. Light is #fcfcfc and dark is #141414. The desktop editor background is #ffffff in the light theme and #191919 in the dark theme.

Install one target. Each command leaves the other two alone. Set `XDG_CONFIG_HOME` when the config directory is not `~/.config`.

## Ghostty

From a clone of this repo, run this command.

	scripts/install ghostty

The command links `ghostty/Grok Build Light` and `ghostty/Grok Build Dark` into `~/.config/ghostty/themes/`. Add this line to `~/.config/ghostty/config`.

	theme = light:Grok Build Light,dark:Grok Build Dark

## Neovim

From a clone of this repo, run this command when Neovim loads colorschemes from `~/.config/nvim/colors`.

	scripts/install neovim

The command links `colors/grok-build.lua` into that directory. Leave `background` at the value the terminal sets.

A plugin manager can load the same file from the repo root. With lazy.nvim:

	{
		"nickcorin/grok-build-themes",
		lazy = false,
		priority = 1000,
		config = function()
			vim.cmd.colorscheme("grok-build")
		end,
	}

## cmux

cmux uses the Ghostty theme for the pane color. This command updates the workspace chips in `~/.config/cmux/cmux.json`.

	scripts/install cmux

The command sets `workspaceColors.colors` and `notificationBadgeColor` from `cmux/workspace-colors.json`. It keeps every other key in that file. When the file is missing, it creates one with `schemaVersion` 1 and those color keys.

## Rebuild the theme files

From the repo root, run this command. `--out` defaults to the repo root.

	python3 scripts/extract.py --light /path/to/cursor-light-color-theme.json --dark /path/to/cursor-dark-color-theme.json
