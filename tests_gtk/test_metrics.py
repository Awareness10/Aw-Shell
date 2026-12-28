"""Metrics must keep working on systems without UPower (no battery)."""

import os
import subprocess
import sys

import pytest


def test_import_without_upower(no_upower):
    # modules.metrics builds its provider at import time, which the bar
    # triggers at startup; run it in a fresh process like the real shell
    result = subprocess.run(
        [sys.executable, "-c", "import modules.metrics"],
        capture_output=True, text=True, env=os.environ, timeout=30,
    )
    assert result.returncode == 0, result.stderr[-2000:]


def test_provider_without_upower(no_upower):
    from modules.metrics import MetricsProvider

    provider = MetricsProvider()
    assert provider._update() is True
    assert provider.get_battery() == (0.0, None, 0)


def test_update_survives_upower_stopping(sandbox):
    from modules.metrics import MetricsProvider

    provider = MetricsProvider()
    provider._update()
    assert provider.get_battery()[0] == 80.0

    sandbox.stop_upower()
    try:
        # Returning anything but True would end the GLib timer and freeze
        # the CPU/memory/disk readings too
        assert provider._update() is True
        assert provider.get_battery() == (0.0, None, 0)
    finally:
        sandbox.start_upower()


def test_battery_read_with_upower():
    from modules.metrics import MetricsProvider

    provider = MetricsProvider()
    provider._update()
    assert provider.get_battery() == (80.0, False, 5400)


def test_destroyed_widgets_stop_updating(run_pending):
    """Bars are destroyed when their monitor goes away; their periodic updates
    must stop, or they hit dead widgets (Gtk-CRITICALs, caught by conftest)."""
    import time

    from modules.metrics import Battery, Metrics, MetricsSmall, NetworkApplet

    widgets = [Metrics(), MetricsSmall(), Battery(), NetworkApplet()]
    run_pending()
    for widget in widgets:
        widget.destroy()
    deadline = time.monotonic() + 2.5  # every update interval elapses at least once
    while time.monotonic() < deadline:
        run_pending()
        time.sleep(0.05)


def test_gpu_info_asked_once_in_the_background(sandbox, monkeypatch):
    """nvtop takes ~0.2 s with an NVIDIA card; every metrics widget (bar and
    dashboard, on each monitor) used to ask it again while the shell started,
    and then waited for it."""
    import threading
    import time

    from conftest import pump_until

    import modules.metrics as metrics

    calls = []
    gpus = [{"device_name": "RTX", "gpu_util": "5%"}]

    real = subprocess.check_output

    def check_output(cmd, **kwargs):
        if cmd[0] != "nvtop":  # check_output is shared by every module
            return real(cmd, **kwargs)
        # Only the one-time lookup: providers left from earlier tests poll
        # nvtop every 10 s on other threads
        if threading.current_thread().name == "nvtop-info":
            calls.append(cmd)
        time.sleep(0.3)
        return '[{"device_name": "RTX", "gpu_util": "5%"}]'

    monkeypatch.setattr(metrics.subprocess, "check_output", check_output)
    start = time.monotonic()
    provider = metrics.MetricsProvider()
    answers = []
    provider.when_gpu_info(answers.append)
    provider.when_gpu_info(answers.append)
    assert time.monotonic() - start < 0.1  # doesn't wait for nvtop
    assert answers == []
    assert pump_until(lambda: len(answers) == 2)
    assert answers == [gpus, gpus]
    provider.when_gpu_info(answers.append)  # known by now: answered at once
    assert answers[-1] == gpus
    assert calls == [["nvtop", "-s"]]


def test_widgets_add_gpu_gauges_when_nvtop_answers(sandbox, monkeypatch):
    import time

    from conftest import pump_until

    import modules.metrics as metrics

    real = subprocess.check_output

    def check_output(cmd, **kwargs):
        if cmd[0] != "nvtop":  # check_output is shared by every module
            return real(cmd, **kwargs)
        time.sleep(0.3)
        return '[{"device_name": "RTX", "gpu_util": "5%"}]'

    monkeypatch.setattr(metrics.subprocess, "check_output", check_output)
    monkeypatch.setattr(metrics, "shared_provider", metrics.MetricsProvider())
    start = time.monotonic()
    small, big = metrics.MetricsSmall(), metrics.Metrics()
    assert time.monotonic() - start < 0.1
    assert small.gpu == [] and big.gpu == []
    assert pump_until(lambda: small.gpu and big.gpu)
    assert len(small.gpu) == len(big.gpu) == 1
    assert small.gpu[0].box.get_parent() is not None
    assert big.gpu[0].box.get_parent() is big
    small.destroy()
    big.destroy()


# `nvtop -s` before and since 4.0, which wraps the GPUs in an object and
# reports numbers; the second GPU gives no utilization
NVTOP_OUTPUT = {
    "3.x": '''[{"device_name": "RTX", "gpu_util": "38%"},
               {"device_name": "Radeon", "gpu_util": null}]''',
    "4.0": '''{"nvtop_snapshot_format_version": 1, "time": 17093142, "host": "pc",
               "devices": [{"device_name": "RTX", "gpu_util": 38, "mem_util": 8},
                           {"device_name": "Radeon"}]}''',
}


@pytest.mark.parametrize("output", NVTOP_OUTPUT.values(), ids=NVTOP_OUTPUT)
def test_gpu_usage_from_every_nvtop_format(sandbox, monkeypatch, output):
    from conftest import pump_until

    import modules.metrics as metrics

    real = subprocess.check_output
    monkeypatch.setattr(metrics.subprocess, "check_output",
                        lambda cmd, **kwargs: output if cmd[0] == "nvtop" else real(cmd, **kwargs))
    provider = metrics.MetricsProvider()
    monkeypatch.setattr(metrics, "shared_provider", provider)
    small = metrics.MetricsSmall()
    try:
        assert pump_until(lambda: small.gpu)
        assert len(small.gpu) == 2
        provider._process_gpu_output(output, None)
        assert provider.gpu == [38, 0]
    finally:
        small.destroy()


@pytest.mark.parametrize("output", ['{"devices": null}', '"no GPU"', "[1]", "null"])
def test_unknown_nvtop_output_means_no_gpus(sandbox, monkeypatch, output):
    import modules.metrics as metrics

    real = subprocess.check_output
    monkeypatch.setattr(metrics.subprocess, "check_output",
                        lambda cmd, **kwargs: output if cmd[0] == "nvtop" else real(cmd, **kwargs))
    provider = metrics.MetricsProvider()
    assert provider._query_gpu_info() == []
    provider.gpu = [38]
    provider._process_gpu_output(output, None)
    assert provider.gpu == []


def test_failed_gpu_update_does_not_stop_later_ones(sandbox, monkeypatch):
    """check_output doesn't capture stderr: reading it raised in the thread,
    which never cleared _gpu_update_running, so GPU readings stopped for good."""
    import subprocess

    import modules.metrics as metrics

    provider = metrics.MetricsProvider()

    real = subprocess.check_output

    def check_output(cmd, **kwargs):
        if cmd[0] != "nvtop":  # check_output is shared by every module
            return real(cmd, **kwargs)
        raise subprocess.CalledProcessError(1, cmd)  # stderr is None

    monkeypatch.setattr(metrics.subprocess, "check_output", check_output)
    provider._gpu_update_running = True
    provider._run_nvtop_in_thread()
    assert provider._gpu_update_running is False


def _hover(widget, kind):
    from gi.repository import Gdk

    event = Gdk.Event.new(Gdk.EventType.ENTER_NOTIFY if kind == "enter" else Gdk.EventType.LEAVE_NOTIFY)
    widget.emit(f"{kind}-notify-event", event)


@pytest.mark.parametrize("make, revealers", [
    ("MetricsSmall", lambda w: [m.revealer for m in (w.cpu, w.ram, *w.disk)]),
    ("Battery", lambda w: [w.bat_revealer]),
])
def test_hover_reveals_levels_and_hides_them_after_leaving(make, revealers, run_pending):
    import time

    import modules.metrics as metrics

    widget = getattr(metrics, make)()
    shown = lambda: [r.get_reveal_child() for r in revealers(widget)]  # noqa: E731
    try:
        assert not any(shown())
        _hover(widget, "enter")
        _hover(widget, "enter")  # nested (a child's crossing event)
        assert all(shown())
        _hover(widget, "leave")
        run_pending()
        assert all(shown())  # one hover still active
        _hover(widget, "leave")
        time.sleep(0.3)
        run_pending()
        assert all(shown())  # hides 500 ms after leaving
        _hover(widget, "enter")  # back in time: no hide
        time.sleep(0.4)
        run_pending()
        assert all(shown())
        _hover(widget, "leave")
        time.sleep(0.6)
        run_pending()
        assert not any(shown())
        assert widget.hide_timer is None and widget.hover_counter == 0
    finally:
        widget.destroy()
        run_pending()
