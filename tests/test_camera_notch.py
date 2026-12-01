from types import SimpleNamespace

import pytest

from config.settings_constants import DEFAULTS
from utils.camera_notch import MODELS, camera_notch
from utils.notch_layout import notch_layout
from utils.occlusion import _top_edge_size

AIR = 'MacBook Air 13"'
SCREEN = {"width": 2560, "height": 1664, "scale": 1.0}


def make(**changes):
    values = dict(panel_theme="Notch", bar_position="Top", camera_notch=AIR,
                  camera_notch_width=320, camera_notch_height=56)
    return SimpleNamespace(**(values | changes))


def test_off_by_default():
    assert DEFAULTS["camera_notch"] == "Off"
    assert AIR in MODELS


def test_size():
    camera = camera_notch(SCREEN, make())
    assert (camera.gap, camera.height, camera.width) == (320, 56, 640)


def test_scaled():
    camera = camera_notch(SCREEN | {"scale": 2.0}, make())
    assert (camera.gap, camera.height) == (160, 28)
    assert camera.strip_height("Pills") == 40  # never shorter than the bar
    assert camera.bar_growth("Pills") == 0


@pytest.mark.parametrize("changes", [
    {"camera_notch": "Off"}, {"camera_notch": "unknown"},
    {"panel_theme": "Panel"}, {"bar_position": "Bottom"}, {"bar_position": "Left"},
])
def test_settings_without_camera(changes):
    assert camera_notch(SCREEN, make(**changes)) is None


@pytest.mark.parametrize("monitor", [
    None, {}, SCREEN | {"height": 1600}, {"width": 3440, "height": 1440}])
def test_monitors_without_camera(monitor):
    assert camera_notch(monitor, make()) is None


@pytest.mark.parametrize("theme,growth", [("Pills", 16), ("Dense", 10), ("Edge", 10)])
def test_bar_and_notch_fill_the_strip(theme, growth):
    camera = camera_notch(SCREEN, make())
    assert camera.bar_growth(theme) == growth
    layout = notch_layout("Notch", "Top", "Center", False, theme, camera)
    assert layout.margin == layout.hidden_bar_margin == "-56px 0px 0px 0px"


def test_occlusion_edge(monkeypatch):
    monkeypatch.setattr("utils.occlusion.settings", make())
    assert _top_edge_size(SCREEN) == 56
    assert _top_edge_size(SCREEN | {"height": 1600}) == 40
