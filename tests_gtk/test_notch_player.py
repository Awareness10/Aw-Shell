"""When the closed notch shows the small player (with the visualizer): when a
player opens, or is already open when the shell starts, and after a volume display."""

import gc
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from conftest import pump, pump_until
from test_controls import FakeAudio, FakeStream

from services.mpris import MprisPlayerManager


def _start_player(name="fakeplayer"):
    proc = subprocess.Popen(
        [sys.executable, str(Path(__file__).parent / "fake_mpris.py"), name],
        stdout=subprocess.PIPE, text=True,
    )
    assert proc.stdout.readline().strip() == "ready"
    return proc


def _stop_player(proc):
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture(scope="module")
def built_notch():
    """One Notch for the module (a destroyed one still follows players), built
    on a fake audio service with a player already open."""
    audio = FakeAudio()
    audio.speaker = FakeStream(volume=40)
    audio.microphone = FakeStream(volume=60)
    player = _start_player()
    try:
        with patch("modules.level_sources.Audio", return_value=audio):
            from modules.notch import Notch
            notch = Notch(monitor_id=0)
            assert pump_until(lambda: not notch._suppress_first_audio_display)
        notch.audio_fake = audio
        notch.first_view = notch.compact_stack.get_visible_child()
    finally:
        _stop_player(player)
    assert pump_until(lambda: not notch.player_small.mpris_player)
    yield notch
    notch.destroy()
    pump()


@pytest.fixture
def notch(built_notch):
    """No player open, the window title showing."""
    built_notch.VOLUME_DISPLAY_DURATION = 50
    built_notch.compact_stack.set_visible_child(built_notch.active_window_box)
    return built_notch


@pytest.fixture
def player(notch):
    """A player started after the shell; stopped at the end if still open."""
    proc = _start_player()
    assert _shows(notch, notch.player_small)
    yield proc
    _stop_player(proc)
    assert pump_until(lambda: not notch.player_small.mpris_player)


def _shows(notch, view):
    return pump_until(lambda: notch.compact_stack.get_visible_child() is view)


def test_player_open_before_the_shell(built_notch):
    assert built_notch.first_view is built_notch.player_small


def test_player_stays_after_a_volume_change(notch, player):
    notch.audio_fake.speaker.change(volume=30)
    assert notch.compact_stack.get_visible_child() is notch.volume_box
    assert _shows(notch, notch.player_small)
    _stop_player(player)
    assert _shows(notch, notch.active_window_box)


def test_player_closed_during_the_volume_display(notch, player):
    notch.VOLUME_DISPLAY_DURATION = 1000
    notch.audio_fake.speaker.change(volume=35)
    _stop_player(player)
    assert pump_until(lambda: notch._current_display_timeout_id is None)
    assert notch.compact_stack.get_visible_child() is notch.active_window_box


@pytest.mark.parametrize("closed", ["shown", "other"])
def test_stays_while_another_player_is_open(notch, player, closed):
    small = notch.player_small
    assert small.mpris_player.player_name == "fakeplayer"
    manager = small.mpris_manager
    vanished = []
    handler = manager.connect("player-vanished", lambda _manager, name: vanished.append(name))
    other = _start_player("otherplayer")
    try:
        assert pump_until(
            lambda: "otherplayer" in [p.get_property("player-name") for p in manager.players])
        closing, left = (player, "otherplayer") if closed == "shown" else (other, "fakeplayer")
        _stop_player(closing)
        assert pump_until(lambda: vanished)
        pump_until(lambda: False, timeout=0.3)  # anything the vanished player still triggers
        assert small.mpris_player.player_name == left
        assert notch.compact_stack.get_visible_child() is small
    finally:
        manager.disconnect(handler)
        _stop_player(other)


def test_dashboard_drops_a_player_that_exits_before_it_vanishes(notch, player):
    """playerctl reports the exit and the vanished name in either order."""
    stack = notch.dashboard.widgets.player.player_stack
    # Two: playerctl looks on both buses, which are the same one in the sandbox
    for box in stack.get_children():
        assert box.mpris_player.player_name == "fakeplayer"
        box.mpris_player.on_player_exit(None)
    _stop_player(player)
    assert pump_until(lambda: not notch.player_small.mpris_player)
    assert [child.mpris_player for child in stack.get_children()] == [None]


def test_closed_player_is_kept_until_late_replies_are_over(notch, monkeypatch):
    """playerctl segfaults on a reply that arrives after its Player is freed."""
    monkeypatch.setattr(MprisPlayerManager, "VANISHED_PLAYER_SECONDS", 1, raising=False)
    manager = MprisPlayerManager()
    vanished, freed = [], []
    manager.connect("player-vanished", lambda _manager, name: vanished.append(name))
    proc = _start_player()
    try:
        assert pump_until(lambda: manager.players)
        manager.players[0].weak_ref(lambda: freed.append(True))
    finally:
        _stop_player(proc)
    assert pump_until(lambda: vanished)
    gc.collect()
    pump_until(lambda: freed, timeout=0.3)
    assert not freed
    assert pump_until(lambda: gc.collect() is not None and freed, timeout=3)
