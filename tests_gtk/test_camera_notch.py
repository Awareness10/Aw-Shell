"""The bar and notch around a camera (utils/camera_notch.py)."""

import time
from unittest.mock import MagicMock

import pytest

from config.shell_settings import settings

GAP, HEIGHT, SIDE = 320, 56, 160


def spin(run_pending, seconds=0.5):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        run_pending()
        time.sleep(0.01)


@pytest.fixture
def camera(monkeypatch):
    from utils.monitor_manager import get_monitor_manager

    monkeypatch.setattr(settings, "camera_notch", 'MacBook Air 13"')
    monkeypatch.setattr(settings, "camera_notch_width", GAP)
    monkeypatch.setattr(settings, "camera_notch_height", HEIGHT)
    monkeypatch.setattr(get_monitor_manager(), "get_monitor_by_id",
                        lambda _: {"width": 2560, "height": 1664, "scale": 1.0})


@pytest.fixture
def stylesheet():
    """The shell's CSS: its margins and paddings count towards the sizes."""
    from fabric.utils import compile_css
    from gi.repository import Gdk, Gtk

    from config.paths import APP_DIR
    from utils.stylesheet import build_stylesheet

    provider = Gtk.CssProvider()
    provider.load_from_data(compile_css(build_stylesheet(), base_path=str(APP_DIR)).encode())
    screen = Gdk.Screen.get_default()
    Gtk.StyleContext.add_provider_for_screen(screen, provider, 600)
    yield
    Gtk.StyleContext.remove_provider_for_screen(screen, provider)


@pytest.fixture
def notch(camera, stylesheet, run_pending):
    from modules.notch import Notch

    notch = Notch(monitor_id=0)
    notch.bar = MagicMock(name="bar")
    # With no bar to tuck into it would be off screen and get no frames
    notch.start_margin = list(notch.margin)
    notch.set_margin("0px 0px 0px 0px")
    spin(run_pending)
    yield notch
    notch.destroy()
    run_pending()


@pytest.mark.parametrize("name", ["active_window_box", "player_small", "volume_box",
                                  "mic_box", "user_label"])
@pytest.mark.parametrize("long", [False, True])
def test_nothing_behind_the_camera(notch, run_pending, name, long):
    if long:
        text = "A very long title " * 20
        notch.active_window.get_children()[0].set_label(text)
        notch.player_small.mpris_label.set_label(text)
        notch.player_small.center_stack.set_visible_child(notch.player_small.mpris_label)
    view = getattr(notch, name)
    notch.compact_stack.set_visible_child(view)
    spin(run_pending)
    split = view.mpris_small if name == "player_small" else view
    assert notch.compact.get_allocated_height() == HEIGHT
    assert notch.compact.get_allocated_width() == 2 * SIDE + GAP
    assert split.left.get_allocated_width() == split.right.get_allocated_width() == SIDE
    x, _ = split.gap.translate_coordinates(notch.compact, 0, 0)
    assert (x, split.gap.get_allocated_width()) == (SIDE, GAP)


def test_closed_margin(notch):
    assert notch.start_margin[0] == -HEIGHT


@pytest.mark.parametrize("name", ["dashboard", "launcher", "power", "overview", "tools",
                                  "emoji", "tmux", "cliphist"])
def test_views_open_below_the_camera(notch, run_pending, name):
    notch._open_notch_internal(name)
    spin(run_pending)
    view = notch.stack.get_visible_child()
    _, y = view.translate_coordinates(notch.stack, 0, 0)
    assert y >= HEIGHT
    x, _ = notch.stack.translate_coordinates(notch, 0, 0)
    center = x + notch.stack.get_allocated_width() / 2
    assert abs(center - notch.get_allocated_width() / 2) <= 1
    assert notch.stack.get_allocated_width() >= GAP
    notch.close_notch()
    spin(run_pending)
    assert notch.compact.get_allocated_height() == HEIGHT


@pytest.mark.parametrize("theme", ["Pills", "Dense", "Edge"])
def test_bar_fills_the_strip(monkeypatch, run_pending, theme, request):
    from modules.bar import Bar

    monkeypatch.setattr(settings, "bar_theme", theme)

    def height():
        bar = Bar(monitor_id=0)
        # Without the stylesheet only the difference means something
        spin(run_pending, 0.2)
        result = bar.get_preferred_height()[0]
        bar.destroy()
        run_pending()
        return result

    plain = height()
    request.getfixturevalue("camera")
    assert height() - plain == (16 if theme == "Pills" else 10)


@pytest.mark.parametrize("with_camera,size", [(False, 20), (True, 28)])
def test_window_icon_keeps_its_share_of_the_height(run_pending, request, with_camera, size):
    from gi.repository import GdkPixbuf

    if with_camera:
        request.getfixturevalue("camera")
    from modules.notch import Notch

    notch = Notch(monitor_id=0)
    notch.bar = MagicMock(name="bar")
    try:
        assert notch.window_icon.get_pixel_size() in (-1, size)
        asked = []

        def icon(app_id, wanted):
            asked.append(wanted)
            return GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, True, 8, wanted, wanted)

        notch._app_icon_pixbuf = icon
        notch._get_current_window_class = lambda: "kitty"
        notch.active_window.get_children()[0].set_label("a window")
        notch.update_window_icon()
        assert asked and set(asked) == {size}
        assert notch.window_icon.get_pixbuf().get_height() == size
    finally:
        notch.destroy()
        run_pending()
