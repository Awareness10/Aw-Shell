# Environment for tests_gtk: Arch, the distribution Aw-Shell supports, with
# headless sway. Python and its packages come from uv.lock, as in a git clone
# set up by install.sh; packaging/aur/test covers the AUR package.
# Built and run by scripts/test-gtk.sh; the repo is mounted at /src.
FROM archlinux:base-devel

# sway: its cap_sys_nice doesn't work in a rootless container, and headless
# sway doesn't need it
RUN pacman -Syu --noconfirm --needed \
        git jq sway dbus procps-ng \
        gtk3 gtk-layer-shell gobject-introspection glib2-devel cairo wayland \
        libnm playerctl cinnamon-desktop libdbusmenu-gtk3 \
        adwaita-icon-theme ttf-dejavu \
    && setcap -r /usr/bin/sway \
    && pacman -Scc --noconfirm

# hyprshot for tests/test_screenshot_script.py (just the script, as
# the package pulls in Hyprland; run with fake slurp/grim/hyprctl)
ARG HYPRSHOT_COMMIT=054b8967c4adcb56f0f71e3e3f54ba5febdbcca2
ARG HYPRSHOT_SHA256=6f7c7633b6f611eee03626c17d3d5863ae0cf2ee2da581a2dc166fd23e47dd49
RUN curl -fsSL "https://raw.githubusercontent.com/Gustash/Hyprshot/$HYPRSHOT_COMMIT/hyprshot" \
        -o /usr/local/bin/hyprshot \
    && echo "$HYPRSHOT_SHA256  /usr/local/bin/hyprshot" | sha256sum -c - \
    && chmod +x /usr/local/bin/hyprshot

# scripts/test-gtk.sh runs as the caller's UID (so files in the mounted repo
# aren't root-owned) and adds that UID here; dbus-daemon won't start for a UID
# without a passwd entry
RUN chmod 666 /etc/passwd

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Keep the container's venv out of the mounted repo's .venv
ENV UV_PROJECT_ENVIRONMENT=/venv UV_LINK_MODE=copy UV_PYTHON_INSTALL_DIR=/python
WORKDIR /src
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --group dev --no-install-project
