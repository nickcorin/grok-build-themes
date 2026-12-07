# Install the Grok Build themes

The colors are flattened from the Grok Build app themes labeled Grok Build Light and Grok Build Dark.

Neovim runs inside the terminal, so Ghostty and Neovim both use terminal.background. Light is #fcfcfc and dark is #141414. The desktop editor background is #ffffff in the light theme and #191919 in the dark theme.

Install the themes with these steps.

1. Copy or symlink `ghostty/*` into `~/.config/ghostty/themes/`.
2. Add this line to `~/.config/ghostty/config`:

	theme = light:Grok Build Light,dark:Grok Build Dark

3. Copy or symlink `nvim/colors/grok-build.lua` into a `colors` directory on the Neovim runtime path, such as `~/.config/nvim/colors/`.
4. Leave `background` at the value the terminal sets. Add this line to the Neovim config:

	vim.cmd.colorscheme("grok-build")

cmux follows the Ghostty theme for the pane color.

5. Copy every key except `notificationBadgeColor` from `cmux/workspace-colors.json` into `workspaceColors.colors` in `~/.config/cmux/cmux.json`.
6. Set `notificationBadgeColor` in `~/.config/cmux/cmux.json` to the `notificationBadgeColor` value from `cmux/workspace-colors.json`.

## Rebuild the theme files

From the repo root, run this command. `--out` defaults to the repo root.

	python3 scripts/extract.py --light /path/to/cursor-light-color-theme.json --dark /path/to/cursor-dark-color-theme.json
