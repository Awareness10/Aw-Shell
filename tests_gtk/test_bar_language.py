"""The bar's keyboard layout button."""

import json

import pytest
from conftest import pump_until

from config.shell_settings import settings as shell_settings


@pytest.mark.parametrize("position", ["Top", "Left"])
def test_bar_starts_without_a_keyboard(sandbox, monkeypatch, position):
    """Hyprland lists no keyboards when none is connected (e.g. a Bluetooth
    one that is still asleep), and the bar crashed on the missing layout,
    taking the shell down with it."""
    from modules.bar import Bar

    state = sandbox.hyprland.read_state()
    state["devices"]["keyboards"] = []
    sandbox.hyprland.state_file.write_text(json.dumps(state))
    monkeypatch.setattr(shell_settings, "bar_position", position)

    bar = Bar(monitor_id=0)
    try:
        assert bar.language.get_tooltip_text() == "UNK"
        # Hyprland announces the layout once a keyboard is connected
        sandbox.hyprland.emit("activelayout", "bt-keyboard,Norwegian")
        assert pump_until(lambda: bar.language.get_tooltip_text() == "Norwegian")
        if position == "Top":
            assert bar.lang_label.get_label() == "NOR"
    finally:
        bar.destroy()
