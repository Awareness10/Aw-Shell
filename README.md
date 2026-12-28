<p align="center">
<a href="https://github.com/awareness10/Aw-Shell">
  <img src="assets/banner.png">
  </a>
</p>

<p align="center">
  <sub><sup><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Telegram-Animated-Emojis/main/Activity/Sparkles.webp" alt="Sparkles" width="25" height="25"/></sup></sub>
  <a href="https://github.com/hyprwm/Hyprland"><img src="https://img.shields.io/badge/A%20hackable%20shell%20for-Hyprland-0092CD?style=for-the-badge&logo=linux&color=0092CD&logoColor=D9E0EE&labelColor=000000" alt="A hackable shell for Hyprland"></a>
  <a href="https://github.com/Fabric-Development/fabric/"><img src="https://img.shields.io/badge/Powered%20by-Fabric-FAFAFA?style=for-the-badge&logo=python&color=FAFAFA&logoColor=D9E0EE&labelColor=000000" alt="Powered by Fabric"></a>
  <sub><sup><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Telegram-Animated-Emojis/main/Activity/Sparkles.webp" alt="Sparkles" width="25" height="25"/></sup></sub>
</p>

<p align="center">
  <a href="https://github.com/awareness10/Aw-Shell/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/awareness10/Aw-Shell/test.yml?style=for-the-badge&logo=github-actions&logoColor=D9E0EE&labelColor=000000&label=tests" alt="Tests"></a>
  <a href="https://github.com/awareness10/Aw-Shell/actions/workflows/test.yml"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/Awareness10/Aw-Shell/badges/coverage.json&style=for-the-badge&logo=pytest&logoColor=D9E0EE&labelColor=000000" alt="Coverage"></a>
</p>

Aw-Shell is a desktop shell for Hyprland: a bar, a dock, notifications, and a notch that opens into an app launcher, a dashboard, a wallpaper picker and more. Pick a wallpaper and the whole shell takes on its colors.

<p align="center">
  <img src="assets/screenshots/demo.webp" alt="Demo: app launcher, dashboard, workspace overview, wallpapers that recolor the shell, notifications, volume, toolbox, emoji picker and power menu">
</p>

**Install it** on Arch Linux or CachyOS, from a terminal in Hyprland:

```bash
curl -fsSL https://raw.githubusercontent.com/Awareness10/Aw-Shell/main/install.sh | bash
```

<sub>See [Installation](#installation) for the requirements and other ways to install. Forked from [Axenide/Ax-Shell](https://github.com/Axenide/Ax-Shell).</sub>

---

## Table of Contents

- [Screenshots](#screenshots)
- [Features](#features)
- [Installation](#installation)
  - [Supported systems](#supported-systems)
  - [Install script](#install-script)
  - [Arch package (makepkg)](#arch-package-makepkg)
  - [Manual Installation](#manual-installation)
  - [Where Aw-Shell keeps its files](#where-aw-shell-keeps-its-files)
  - [Updating from an older version](#updating-from-an-older-version)
  - [Uninstalling](#uninstalling)
- [Keybinds](#keybinds)
- [Troubleshooting](#troubleshooting)
- [Changes from Ax-Shell](#changes-from-ax-shell)
- [Contributing](#contributing)
- [License](#license)

---

<h2 id="screenshots"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Camera%20with%20Flash.png" alt="Camera with Flash" width="25" height="25" /></sub> Screenshots</h2>
<table align="center">
  <tr>
    <td width="50%"><img src="assets/screenshots/1.png" alt="Dashboard"></td>
    <td width="50%"><img src="assets/screenshots/2.png" alt="App launcher"></td>
  </tr>
  <tr>
    <td width="50%"><img src="assets/screenshots/3.png" alt="Wallpaper picker with Material You colors"></td>
    <td width="50%"><img src="assets/screenshots/4.png" alt="Aw-Shell settings"></td>
  </tr>
</table>

<h2 id="features"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Travel%20and%20places/Rocket.png" alt="Rocket" width="25" height="25" /></sub> Features</h2>

- **Notch:** app launcher with a calculator and unit conversion, dashboard, workspace overview, clipboard history, emoji picker, tmux sessions, power menu. At rest it shows the active window, or the music player with a visualizer.
- **Dashboard:** Wi-Fi, Bluetooth, night mode and caffeine; music, calendar, notifications and system usage; kanban board, pinned files, wallpapers and audio mixer.
- **Bar and dock:** workspaces, weather, system tray, power profiles, battery (headset and mouse too), CPU, memory, disk and GPU. The bar goes on any side of the screen.
- **Toolbox:** screenshots, screen recording, text recognition (OCR), color picker, game mode and a pomodoro timer.
- **Theming:** colors from your wallpaper with [Matugen](https://github.com/InioX/matugen), for GTK apps too if you want, plus your own CSS.
- **Multi-monitor:** a bar, notch and dock on each monitor; panels open on the focused one.
- **Settings window:** keybinds, layout and components, without editing files.

<h2 id="installation"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Package.png" alt="Package" width="25" height="25" /></sub> Installation</h2>

| | Best for | Updates |
|---|---|---|
| [Install script](#install-script) | Most people | In-app updater |
| [Arch package](#arch-package-makepkg) | Having pacman track the files | `git pull` and `makepkg` |
| [Manual](#manual-installation) | Choosing every package yourself | `git pull` and `uv sync` |

### Supported systems

| System | Status |
|---|---|
| Arch Linux | Supported |
| CachyOS | Supported (used daily) |
| Other distros on Arch's own repositories (e.g. EndeavourOS) | Expected to work, not tested |
| Manjaro | Untested: its delayed repositories can clash with the AUR packages |
| Non-Arch distros (Debian, Ubuntu, Fedora, NixOS, ...) | Not supported |

Requirements:
- Hyprland 0.56.2 or newer
- [uwsm](https://github.com/Vladimir-csp/uwsm): the installer and the generated Hyprland config launch the shell with `uwsm app`
- `pacman` with access to the AUR; the installer installs `base-devel` and `git` if missing, uses `paru` or `yay`, and installs `yay-bin` if neither is present. fabric-cli only exists in the AUR
- systemd
- About 4 GB of free RAM (or swap) while the installer builds the AUR packages; building `awww-git` alone peaks near 4 GB

> [!NOTE]
> The installer enables NetworkManager if it is not already enabled, and disables `iwd` if it is running.

### Install script

> [!TIP]
> This command also works for updating an existing installation!

**Run the following command in your terminal once logged into Hyprland:**
```bash
curl -fsSL https://raw.githubusercontent.com/Awareness10/Aw-Shell/main/install.sh | bash
```

It installs the code into `~/.local/src/aw-shell` (set `AW_SHELL_DIR` to choose another folder) and starts the shell, which opens its settings the first time. Its packages are installed as part of a full system upgrade (`-Syu`), so it asks for your sudo password; if a package fails to install or upgrade, it warns at the end and installs Aw-Shell anyway. The in-app updater runs this same script in your terminal. From a clone of the repository, `./install.sh --dev` runs Aw-Shell from that clone instead.

<details>
<summary><b>Optional: your bash prompt and fastfetch in the same colors</b></summary>

[matuwrap](https://github.com/Awareness10/matuwrap) can color your bash prompt and [fastfetch](https://github.com/fastfetch-cli/fastfetch) with Aw-Shell's palette, following the wallpaper. The installer sets it up only if you ask: run from a terminal, it asks once (the default is no), or pass `--shell-colors`:

```bash
curl -fsSL https://raw.githubusercontent.com/Awareness10/Aw-Shell/main/install.sh | bash -s -- --shell-colors
```

It installs `fastfetch`, plus `rust` unless you already have `cargo` (matuwrap has a Rust module), installs matuwrap with `uv tool install` unless `wrp` is already there, and runs `wrp install bash`. That **edits `~/.bashrc`** (after backing it up) to source `~/.config/matuwrap/scripts/matuwrap`. Run `source ~/.bashrc` to see it. For your own fastfetch logo instead of Arch's, export `MW_FF_LOGO` (a text file) or `MW_FF_IMAGE` (an image, in kitty, ghostty or WezTerm) in `~/.bashrc`, before matuwrap's line; `ff-toggle` switches between them. See [matuwrap's README](https://github.com/Awareness10/matuwrap#shell-integration) for the details. If a step fails, the installer warns and installs Aw-Shell anyway. Once it is set up the installer stops asking, and the in-app updater never asks.

To undo it, remove the `source ~/.config/matuwrap/scripts/matuwrap` line from `~/.bashrc` and run `uv tool uninstall matuwrap`.

</details>

### Arch package (makepkg)

Builds Aw-Shell as a pacman package from the [`PKGBUILD`](packaging/aur/PKGBUILD) in this repository. It isn't on the AUR yet, because the AUR isn't accepting new accounts. Use this or the install script, not both.

1. Update the system and install the build tools:
    ```bash
    sudo pacman -Syu --needed base-devel git
    ```

2. Install `fabric-cli`, the only dependency that isn't in Arch's own repositories (or `paru -S fabric-cli-git` / `yay -S fabric-cli-git`):
    ```bash
    git clone https://aur.archlinux.org/fabric-cli-git.git
    (cd fabric-cli-git && makepkg -si)
    ```

3. Build and install Aw-Shell; pacman installs the other dependencies:
    ```bash
    git clone https://github.com/Awareness10/Aw-Shell.git
    (cd Aw-Shell/packaging/aur && makepkg -si)
    ```

4. Start it once, logged into Hyprland:
    ```bash
    uwsm app -- aw-shell > /dev/null 2>&1 & disown
    ```

Its settings window opens the first time; applying it adds Aw-Shell to your `hyprland.lua`, so it starts with Hyprland from then on. pacman lists the optional programs (screenshots, OCR, night light, ...) after installing.

The in-app updater doesn't update this package. To update, run `git pull` in the `Aw-Shell` folder and repeat step 3's `makepkg -si`. `sudo pacman -R aw-shell` removes it and keeps your settings.

### Manual Installation

1. Install [uv](https://docs.astral.sh/uv/):
    ```bash
    sudo pacman -S uv
    ```

2. Install system dependencies (Arch Linux):
    - [fabric-cli](https://github.com/Fabric-Development/fabric-cli)
    - `libdbusmenu-gtk3`: tray menus
    - [Matugen](https://github.com/InioX/matugen)
    - `cinnamon-desktop`: its Cvc typelib is what fabric's audio service uses; the shell won't start without it
    - `adobe-source-han-sans-jp-fonts` `awww` `brightnessctl` `cava` `cliphist` `ddcutil`
    - `bluez-utils` `gobject-introspection` `gpu-screen-recorder` `headsetcontrol`
    - `hypridle` `hyprlock` `hyprpicker` `hyprshot` `hyprsunset`
    - `imagemagick` `jq` `libnotify` `networkmanager` `network-manager-applet`
    - `nm-connection-editor` `noto-fonts-emoji` `nvtop` `playerctl`
    - `power-profiles-daemon` `python-gobject` `swappy` `tesseract` `tesseract-data-eng`
    - `tesseract-data-spa` `tmux` `ttf-nerd-fonts-symbols-mono` `upower` `uwsm`
    - `webp-pixbuf-loader` `wl-clipboard` `xdg-desktop-portal-gtk`
    - A terminal; the installer adds `kitty` if you have none. Aw-Shell uses `$TERMINAL`, `xdg-terminal-exec` or the first one it knows of: kitty, foot, alacritty, ghostty, wezterm, konsole, gnome-terminal, ptyxis, xfce4-terminal. Settings > Terminal changes it

3. Clone, install Python deps, and run (any folder works; `~/.config/aw-shell` is for your settings):
    ```bash
    git clone https://github.com/Awareness10/Aw-Shell.git ~/.local/src/aw-shell
    cd ~/.local/src/aw-shell
    uv sync
    uwsm app -- .venv/bin/python main.py > /dev/null 2>&1 & disown
    ```

### Where Aw-Shell keeps its files

The code never changes while the shell runs, so it can live in a read-only folder. Everything the shell writes follows the [XDG Base Directory](https://specifications.freedesktop.org/basedir-spec/latest/) folders:

| Folder | What's in it |
|---|---|
| `~/.local/src/aw-shell` | The code (the install script's clone) |
| `~/.config/aw-shell` | Your settings (`config/config.json`), the dock's pinned apps, the generated Hyprland config and the wallpaper's colors |
| `~/.local/share/aw-shell` | Kanban board and pins |
| `~/.local/state/aw-shell` | Calculator and unit-conversion history |
| `~/.cache/aw-shell` | Icon cache and wallpaper thumbnails; safe to delete |
| `$XDG_RUNTIME_DIR/aw-shell` | Notification history and other files for the current session |

To change the look without editing the code, create `~/.config/aw-shell/styles/user.css`. It loads after the built-in styles, so its rules win, and `SUPER SHIFT + B` reloads it.

### Updating from an older version

Older versions kept the code and your settings together in `~/.config/aw-shell`. The install script moves such an install to `~/.local/src/aw-shell` and keeps your settings; the in-app updater runs it for you. Your kanban board, pins and history move to their new folders on the next start.

To move it by hand, run `.venv/bin/python main.py --migrate` from the new location. It never deletes or overwrites anything: an old install it can't move is kept as `~/.config/aw-shell.bak-<date>`.

### Uninstalling

```bash
~/.local/src/aw-shell/uninstall.sh
```

It removes the code, the cache and the line in your Hyprland config, then asks before deleting your settings, kanban board, pins and history.

<h2 id="keybinds"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Keyboard.png" alt="Keyboard" width="25" height="25" /></sub> Keybinds</h2>

These are the defaults. Change them in the settings window: open the launcher and click the gear, or type `:settings`.

| Keys | Opens | Keys | Does |
|---|---|---|---|
| `SUPER + R` | App launcher | `SUPER + ESCAPE` | Power menu |
| `SUPER + D` | Dashboard | `SUPER + SHIFT + ,` | Random wallpaper |
| `SUPER + TAB` | Workspace overview | `SUPER + SHIFT + M` | Toggle caffeine (keep awake) |
| `SUPER + ,` | Wallpapers | `SUPER + CTRL + B` | Show or hide the bar |
| `SUPER + V` | Clipboard history | `SUPER + ALT + B` | Restart Aw-Shell |
| `SUPER + .` | Emoji picker | `SUPER + SHIFT + B` | Reload the CSS |
| `SUPER + S` | Toolbox | `Print` | Screenshot of a screen |
| `SUPER + N` | Kanban board | `SHIFT + Print` | Screenshot of an area |
| `SUPER + X` | Audio mixer | | |
| `SUPER + B` | Bluetooth | | |
| `SUPER + Q` | Pins | | |
| `SUPER + T` | Tmux sessions | | |

In the launcher, start with `=` to calculate or `;` to convert units.

<h2 id="troubleshooting"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Toolbox.png" alt="Toolbox" width="25" height="25" /></sub> Troubleshooting</h2>

- **The shell doesn't start after installing.** The install script saves the first start's output in `~/.local/state/aw-shell/shell.log`.
- **Something looks wrong or stuck.** Restart the shell with `SUPER + ALT + B`.
- **You need the error message.** Stop the shell with `killall aw-shell`, then start it from a terminal: `cd ~/.local/src/aw-shell && .venv/bin/python main.py`, or `aw-shell` if you installed the package.

Still stuck? [Open an issue](https://github.com/Awareness10/Aw-Shell/issues) with that output and your Hyprland version (`hyprctl version`).

<h2 id="changes-from-ax-shell"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Wrench.png" alt="Wrench" width="25" height="25" /></sub> Changes from Ax-Shell</h2>

Ax-Shell is now deprecated upstream. Aw-Shell started from it and has since grown into its own project. The biggest differences:

- **Current Hyprland:** generates a native Lua config, for Hyprland 0.56.2 and newer.
- **Lighter:** follows Hyprland events and shares its pollers, instead of starting scripts every few seconds on every monitor.
- **Proper multi-monitor support:** no monitor names to configure, and a tray on every bar.
- **New settings window and updater**, rewritten Bluetooth, and headset and mouse battery levels.
- **Files in the standard folders:** the code can be read-only, so it also works as a system package.
- **Tested:** unit tests and real GTK tests on every push.

<h2 id="contributing"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Hand%20gestures/Handshake.png" alt="Handshake" width="25" height="25" /></sub> Contributing</h2>

Bug reports and pull requests are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) explains the branches, the tests and CI.

<h2 id="license"><sub><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Page%20Facing%20Up.png" alt="Page" width="25" height="25" /></sub> License</h2>

[AGPL-3.0](LICENSE), like Ax-Shell.

---

> Originally based on [Ax-Shell](https://github.com/Axenide/Ax-Shell) by [Axenide](https://github.com/Axenide). Consider supporting the original author on [Ko-fi](https://ko-fi.com/Axenide).
