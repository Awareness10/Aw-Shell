"""Minimal fake MPRIS music player for the sandbox's private bus.

Runs as its own process, so it appears and vanishes like a real player.
Usage: python fake_mpris.py [name]  (prints "ready" once the name is owned)
"""

import sys

from gi.repository import Gio, GLib

NAME = "org.mpris.MediaPlayer2." + (sys.argv[1] if len(sys.argv) > 1 else "fakeplayer")
PATH = "/org/mpris/MediaPlayer2"

PROPS = {
    "Identity": GLib.Variant("s", "Fake Player"),
    "PlaybackStatus": GLib.Variant("s", "Playing"),
    "LoopStatus": GLib.Variant("s", "None"),
    "Shuffle": GLib.Variant("b", False),
    "Volume": GLib.Variant("d", 1.0),
    "Position": GLib.Variant("x", 0),
    "Metadata": GLib.Variant("a{sv}", {
        "mpris:trackid": GLib.Variant("o", "/track/1"),
        "mpris:length": GLib.Variant("x", 180_000_000),
        "xesam:title": GLib.Variant("s", "Test Title"),
        "xesam:artist": GLib.Variant("as", ["Test Artist"]),
    }),
    **{f"Can{name}": GLib.Variant("b", True)
       for name in ("Control", "Play", "Pause", "Seek", "GoNext", "GoPrevious")},
}


def _interface(name, props):
    properties = "".join(
        f'<property name="{prop}" type="{PROPS[prop].get_type_string()}" access="read"/>'
        for prop in props)
    return f'<interface name="{name}">{properties}</interface>'


INTROSPECTION = Gio.DBusNodeInfo.new_for_xml(
    "<node>"
    + _interface("org.mpris.MediaPlayer2", ["Identity"])
    + _interface("org.mpris.MediaPlayer2.Player", [p for p in PROPS if p != "Identity"])
    + "</node>"
)


def main():
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    for interface in INTROSPECTION.interfaces:
        bus.register_object(
            PATH, interface, None, lambda _bus, _sender, _path, _iface, prop: PROPS[prop], None)
    loop = GLib.MainLoop()
    Gio.bus_own_name_on_connection(
        bus, NAME, Gio.BusNameOwnerFlags.NONE,
        lambda *_: print("ready", flush=True),  # owns the name while alive
        lambda *_: loop.quit(),
    )
    loop.run()


if __name__ == "__main__":
    main()
