# Contributing

Branch from `dev`, where the work happens; `main` holds the releases. To run Aw-Shell from your clone, use `./install.sh --dev`.

Before you push, run `uv run ruff check .` and the tests below.

## Testing

There are two test suites. They must run in separate processes: `tests/` replaces `gi` with mocks, `tests_gtk/` needs the real one.

| Suite | What it covers | How |
|---|---|---|
| `tests/` | Logic: settings, config generation, monitor mapping, layout, conversions, updater, weather | `gi`, GTK and parts of fabric are mocked in `tests/conftest.py`; PySide6 runs offscreen; runs in a temporary `HOME`, so your own config doesn't affect results |
| `tests_gtk/` | Widgets built against real GTK/fabric: build smoke tests for the bar, notch, dock and most panels, plus notifications, overview, metrics, system tray | Runs inside a sandbox (see below) |

### Running

```bash
uv sync                       # includes the dev group (pytest, pytest-cov, ruff)
uv run pytest                 # unit tests (tests/)
uv run pytest tests_gtk       # GTK tests, needs sway plus the shell's system deps (see below)
scripts/test-gtk.sh --all     # both suites in Docker, exactly like CI, merged coverage
scripts/test-gtk.sh           # GTK tests only, in Docker
scripts/test-aur.sh           # builds and installs the AUR package in Docker, runs the GTK tests on it
uv run ruff check .           # lint
uv audit --preview-features audit-command   # known vulnerabilities in locked dependencies
```

Running `tests_gtk` locally needs `sway` (`pacman -S sway`) and the libraries the shell itself uses (e.g. gtk-layer-shell, DbusmenuGtk3, NetworkManager and playerctl typelibs); with a working Aw-Shell install, only sway is missing. Without them, use the Docker script.

Coverage is on by default (`--cov` in `pyproject.toml`). Use the local runs while working, and the Docker run before pushing: it uses an up-to-date Arch like CI, so an Arch update can also change the results.

### The GTK sandbox

`tests_gtk/conftest.py` sets everything up before anything imports `gi`, so the tests never touch your running session:

- a private **headless sway** as the Wayland compositor (it has the layer-shell protocol fabric needs). Nothing appears on screen, and sway doesn't need seatd/polkit setup for this
- a private **D-Bus** session/system bus with a fake UPower (`fake_upower.py`)
- fake **Hyprland** IPC sockets and a `hyprctl` stub (`fake_hyprland.py`)
- a temporary `HOME`/XDG dirs with an empty `~/.config/aw-shell`, like a fresh package install. The Docker script mounts the code read-only, so a test that writes next to the code fails
- stubs for commands with side effects (`systemctl`, `pkill`, `matugen`, `notify-send`, ...), which log their arguments instead of running (read them with `sandbox.commands()`)

`test_sandbox.py` checks the isolation itself. Everything is cleaned up when the run ends, including after a failed start.

### CI

`.github/workflows/test.yml` runs `scripts/test-gtk.sh --all` on pushes to `main`/`dev` and on pull requests to `main`. On push, the merged coverage is published to the `badges` branch for the coverage badge above.

`.github/workflows/package.yml` runs `scripts/test-aur.sh` on the same pushes and pull requests and weekly on `main`. The two cover both ways to install: `test-gtk.sh` uses the Python packages from `uv.lock`, like a git clone, and `test-aur.sh` the installed package with Arch's own Python packages.

`.github/workflows/audit.yml` runs `uv audit` on the same pushes and weekly on `main`, since advisories appear without any change here. Advisories that don't apply are listed under `[tool.uv.audit]` in `pyproject.toml`, with the reason.

### Limitations

- **Coverage is split by design.** Plain `uv run pytest` reports only what the unit tests reach, so it looks low; the real number is the merged one from `scripts/test-gtk.sh --all`, which is what the badge shows.
- **Smoke tests check that widgets build, not how they look or behave in depth.** Only a few modules have behaviour tests (`test_notification_popup`, `test_overview`, `test_metrics`, `test_systemtray`, `test_wallpapers`, `test_wayland`).
- **Some code is only reached by the smoke tests or not at all,** e.g. the UPower client and Bluetooth service are partly covered, global keybinds and the tooltip helper not at all.
- **Real hardware isn't exercised.** Monitors, audio, Bluetooth, NetworkManager and brightness are faked, stubbed or absent in the sandbox.
- **A few deprecation warnings from fabric and PyGObject are filtered** in `pyproject.toml` because they can't be fixed here.
