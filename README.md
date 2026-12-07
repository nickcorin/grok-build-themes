# Install the Grok Build themes

The colors are flattened from the Grok Build app themes labeled Grok Build Light and Grok Build Dark.

Ghostty and Neovim both use terminal.background. Light is #fcfcfc and dark is #141414. The desktop editor background is #ffffff in the light theme and #191919 in the dark theme.

## Ghostty and cmux

From a clone of this repo, run this command.

	scripts/install

The command links `ghostty/Grok Build Light` and `ghostty/Grok Build Dark` into `~/.config/ghostty/themes/`. It also links `colors/grok-build.lua` into `~/.config/nvim/colors/`. Set `XDG_CONFIG_HOME` when that config directory is not `~/.config`.

Add this line to `~/.config/ghostty/config`.

	theme = light:Grok Build Light,dark:Grok Build Dark

cmux uses that Ghostty theme for the pane color. To recolor the workspace chips, copy every key except `notificationBadgeColor` from `cmux/workspace-colors.json` into `workspaceColors.colors` in `~/.config/cmux/cmux.json`. Set `notificationBadgeColor` from that same value.

## Neovim

`colors/grok-build.lua` sits at the root of this repo, so a plugin manager can load the colorscheme. With lazy.nvim, use the GitHub owner and repo name in place of the example below.

	{
		"owner/grok-build-themes",
		lazy = false,
		priority = 1000,
		config = function()
			vim.cmd.colorscheme("grok-build")
		end,
	}

Leave `background` at the value the terminal sets. `scripts/install` is the path for a config that loads `~/.config/nvim/colors` before plugins start.

## Rebuild the theme files

From the repo root, run this command. `--out` defaults to the repo root.

	python3 scripts/extract.py --light /path/to/cursor-light-color-theme.json --dark /path/to/cursor-dark-color-theme.json
