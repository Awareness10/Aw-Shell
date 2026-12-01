"""Space for a camera housing that cuts into the top of the screen.

Toolkit-free, so it can be tested without GTK (tests/test_camera_notch.py).
"""

from dataclasses import dataclass

# Setting value -> the mode (physical pixels) of the screen with that camera.
# Matching the mode, not a connector name, also covers streaming to it; a
# mode without the rows beside the camera (2560x1600) gets no camera space.
MODELS = {'MacBook Air 13"': (2560, 1664)}
OFF = "Off"
CHOICES = [OFF, *MODELS]

# Width of the closed notch on each side of the camera
SIDE_WIDTH = 160
# Height the bar takes without a camera, per theme
_BAR_HEIGHTS = {"Dense": 46, "Edge": 46}
_DEFAULT_BAR_HEIGHT = 40


@dataclass(frozen=True)
class CameraNotch:
    """A camera's size on one monitor, in logical pixels."""

    gap: int
    height: int
    side: int = SIDE_WIDTH

    @property
    def width(self) -> int:
        return self.gap + 2 * self.side

    def strip_height(self, bar_theme: str) -> int:
        """Height of the bar and the closed notch: at least the bar's own."""
        return max(self.height, _BAR_HEIGHTS.get(bar_theme, _DEFAULT_BAR_HEIGHT))

    def bar_growth(self, bar_theme: str) -> int:
        """How much taller the bar must be to fill the strip."""
        return self.strip_height(bar_theme) - _BAR_HEIGHTS.get(bar_theme, _DEFAULT_BAR_HEIGHT)


def camera_notch(monitor: dict | None, settings) -> CameraNotch | None:
    """The camera on `monitor` (width and height in physical pixels, scale), or
    None. Only a top bar with the Notch panel theme makes room for one."""
    if not monitor or settings.panel_theme != "Notch" or settings.bar_position != "Top":
        return None
    mode = MODELS.get(settings.camera_notch)
    if mode is None or (monitor.get("width"), monitor.get("height")) != mode:
        return None
    scale = monitor.get("scale") or 1.0
    return CameraNotch(
        gap=round(settings.camera_notch_width / scale),
        height=round(settings.camera_notch_height / scale),
    )
